"""Checks on the arithmetic, on the safety checks, and on the published files. Run: python test_build.py"""
import copy
import csv
import json
import unittest
from fractions import Fraction
from pathlib import Path

import build
import load

ROOT = Path(__file__).parent


def table(name):
    with open(ROOT / "results" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Arithmetic(unittest.TestCase):
    """A made-up council, worked out by hand. Target 2,800, so an even pace is 100 homes a year over 28 years."""

    months = load.month_range("2018-07", "2026-09")  # 39 months after June 2023

    def council(self, before, after, lost_per_quarter):
        homes = [before if m < "2023-07" else after for m in self.months]
        lost = [lost_per_quarter if m >= "2023-07" and int(m[5:]) % 3 == 0 else 0 for m in self.months]
        return homes, lost

    def way(self, homes, lost, *way):
        return build.measure(2800, homes, lost, self.months, way)

    def test_by_hand(self):
        homes, lost = self.council(before=50, after=9, lost_per_quarter=3)  # 108 approved and 12 demolished a year
        r = self.way(homes, lost, "2023", "since start", "even", "net")
        self.assertEqual((r["achieved"], r["needed"], r["ahead"]), (96, 100, False))
        r = self.way(homes, lost, "2023", "12 months", "even", "gross")
        self.assertEqual((r["achieved"], r["needed"], r["ahead"]), (108, 100, True))
        r = self.way(homes, lost, "2024", "3 years", "even", "gross")
        self.assertEqual((r["achieved"], r["needed"]), (108, Fraction(2800, 27)))
        # 39 months x 9 = 351 approved, 13 quarters x 3 = 39 demolished, so 2,488 left over 24.75 years
        r = self.way(homes, lost, "2023", "12 months", "catch-up", "net")
        self.assertEqual(r["needed"], Fraction(2800 - 312) / Fraction(99, 4))

    def test_older_months_are_ignored(self):
        lost = self.council(0, 0, 3)[1]
        a, b = (self.way(self.council(before, 9, 3)[0], lost, *w) for w in [build.MAIN] for before in (0, 500))
        self.assertEqual(a, b)

    def test_exactly_on_pace_is_ahead_and_a_met_target_needs_nothing(self):
        homes = [25 if m >= "2023-07" and int(m[5:]) % 3 == 0 else 0 for m in self.months]  # exactly 100 a year
        self.assertTrue(self.way(homes, [0] * len(homes), *build.MAIN)["ahead"])
        done = self.way([1000] * len(self.months), [0] * len(self.months), "2023", "12 months", "catch-up", "gross")
        self.assertEqual((done["needed"], done["ahead"]), (0, True))

    def test_just_short_of_the_pace_is_never_shown_as_100(self):
        self.assertEqual([build.percent(Fraction(n), Fraction(10000)) for n in (9999, 10000, 10001)], [99.9, 100.0, 100.0])

    def test_labels(self):
        self.assertEqual([build.label(n) for n in (24, 23, 1, 0)], ["Ahead every way", "Depends how you measure", "Depends how you measure", "Behind every way"])
        self.assertEqual(len(set(build.WAYS)), 24)


class SafetyChecks(unittest.TestCase):
    """Break the real data one way at a time. Each break has to stop the build."""

    @classmethod
    def setUpClass(cls):
        cls.targets = load.read_targets()
        cls.approvals = load.read_release(load.releases()[-1])
        cls.demolitions = load.read_demolitions()

    def test_real_data_passes(self):
        load.check_targets(self.targets)
        load.check_approvals(self.approvals, self.targets)
        load.check_demolitions(self.demolitions, self.targets)

    def stops(self, check, *args):
        with self.assertRaises(load.DataProblem):
            check(*args)

    def test_broken_targets(self):
        wrong = copy.deepcopy(self.targets)
        wrong["24600"]["target"] += 100
        self.stops(load.check_targets, wrong)
        self.stops(load.check_targets, {k: v for k, v in self.targets.items() if k != "20110"})

    def test_broken_approvals(self):
        month = max(m for _, m in self.approvals)
        self.stops(load.check_approvals, {k: v for k, v in self.approvals.items() if k != ("20110", month)}, self.targets)  # a council's month is missing
        self.stops(load.check_approvals, {k: v for k, v in self.approvals.items() if k[1] != "2024-02"}, self.targets)  # a whole month is missing
        self.stops(load.check_approvals, self.approvals | {("20110", month): {"homes": 999, "houses": 1}}, self.targets)  # doesn't add up to the state
        self.stops(load.check_approvals, {k: v for k, v in self.approvals.items() if k[0] != "20110"}, self.targets)  # a council is missing
        self.stops(load.check_approvals, {k: v for k, v in self.approvals.items() if k[1] != month}, self.targets, self.approvals)  # shorter than last time

    def test_broken_demolitions(self):
        self.stops(load.check_demolitions, {k: v for k, v in self.demolitions.items() if k[1] != "2024-3"}, self.targets)
        self.stops(load.check_demolitions, self.demolitions | {("20110", "2024-3"): {"homes": 999, "houses": 0}}, self.targets)


class PublishedFiles(unittest.TestCase):
    """The results files agree with each other and with the site's data."""

    @classmethod
    def setUpClass(cls):
        cls.card, cls.measures = table("scorecard.csv"), table("measures.csv")
        cls.summary = json.loads((ROOT / "results/summary.json").read_text(encoding="utf-8"))
        cls.site = json.loads((ROOT / "demo/data.json").read_text(encoding="utf-8"))

    def test_counts(self):
        self.assertEqual(len(self.card), 79)
        self.assertEqual(len(self.measures), 80 * 24)
        self.assertEqual(sum(self.summary["labels"].values()), 79)

    def test_labels_match_the_24_results(self):
        for r in self.card:
            ahead = [int(m["ahead"]) for m in self.measures if m["code"] == r["code"]]
            self.assertEqual((len(ahead), sum(ahead)), (24, int(r["ways_ahead"])))
            self.assertEqual(r["label"], build.label(sum(ahead)))

    def test_scorecard_from_the_monthly_files(self):
        """Work out the main measure again from the published CSV files alone."""
        homes, lost, end = {}, {}, self.summary["measured_to"]
        for r in table("approvals_monthly.csv"):
            if "2023-07" <= r["month"] <= end:
                homes[r["code"]] = homes.get(r["code"], 0) + int(r["homes"])
        for r in table("demolitions_quarterly.csv"):
            lost[r["code"]] = lost.get(r["code"], 0) + int(r["homes"])
        years = len(load.month_range("2023-07", end)) / 12
        for r in self.card:
            self.assertEqual((int(r["approved"]), int(r["demolition_approvals"])), (homes[r["code"]], lost[r["code"]]))
            share = (homes[r["code"]] - lost[r["code"]]) / years / (int(r["target"]) / 28) * 100
            self.assertAlmostEqual(share, float(r["share_of_pace_pct"]), delta=0.051)

    def test_site_data_is_the_same_as_the_results(self):
        for a, b in zip(self.card, self.site["councils"], strict=True):
            self.assertEqual((a["code"], a["label"], int(a["net"]), float(a["share_of_pace_pct"])), (b["code"], b["label"], b["net"], b["share_of_pace_pct"]))
        for name in ("scorecard.csv", "measures.csv", "approvals_monthly.csv", "demolitions_quarterly.csv", "choices.csv"):
            self.assertEqual((ROOT / "results" / name).read_bytes(), (ROOT / "demo/downloads" / name).read_bytes())

    def test_map_has_every_council(self):
        self.assertEqual({r["code"] for r in self.card}, json.loads((ROOT / "demo/map.json").read_text(encoding="utf-8"))["paths"].keys())


if __name__ == "__main__":
    unittest.main()
