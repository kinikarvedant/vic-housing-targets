"""Measure every council 24 ways and write the results. The method is explained in docs/method.md.

    python build.py        reads data/, writes results/ and the site's data in demo/
"""
import csv
import itertools
import json
import shutil
import statistics
from fractions import Fraction
from pathlib import Path

from load import STATE, check_approvals, check_demolitions, check_targets, month_range, need, read_demolitions, read_release, read_targets, releases

ROOT = Path(__file__).parent
END_YEAR = 2051  # targets run to the end of June 2051
SMALL = 50  # homes needed a year: below this, one building can change a council's result
CHOICES = {
    "start": {"2023": "July 2023 (28 years)", "2024": "July 2024 (27 years)"},
    "window": {"since start": "Everything since the start", "3 years": "Last 3 years", "12 months": "Last 12 months"},
    "pace": {"even": "Even pace", "catch-up": "Catch-up pace"},
    "count": {"net": "Approvals minus demolition approvals", "gross": "All approvals"},
}
WAYS = list(itertools.product(*CHOICES.values()))
MAIN = WAYS[0]  # the first option of every choice
# In the clause's second table. Mitchell is in both tables and is counted with the growth areas, as in the first.
REGIONAL = {"Barwon", "Central Highlands", "Gippsland", "Goulburn", "Great South Coast", "Loddon Campaspe", "Mallee", "Ovens Murray", "Wimmera Southern Mallee"}
LABELS = ("Ahead every way", "Depends how you measure", "Behind every way")


def measure(target, homes, lost, months, way):
    """One council, one way. `homes` and `lost` are monthly approvals and demolition approvals, matching `months`.

    Demolitions come by quarter, so a quarter's figure sits in its last month. Every window here covers whole quarters.
    """
    start, window, pace, count = way
    counted = [h - d for h, d in zip(homes, lost)] if count == "net" else homes
    first = months.index(f"{start}-07")
    since_start = sum(counted[first:])
    recent = counted[first:] if window == "since start" else counted[-36:] if window == "3 years" else counted[-12:]
    achieved = Fraction(sum(recent) * 12, len(recent))
    period, gone = END_YEAR - int(start), Fraction(len(months) - first, 12)
    needed = Fraction(target, period) if pace == "even" else max(Fraction(0), (target - since_start) / (period - gone))
    return {"needed": needed, "achieved": achieved, "ahead": achieved >= needed}


def label(ways_ahead):
    return LABELS[0] if ways_ahead == len(WAYS) else LABELS[2] if ways_ahead == 0 else LABELS[1]


def percent(part, whole):
    """One decimal place, but never rounded up to 100 when it is short of it."""
    if not whole:
        return None
    share = round(float(part / whole * 100), 1)
    return 99.9 if share == 100 and part < whole else share


def score(code, name, target, homes, lost, months):
    """Everything we say about one council (or the state): the 24 results, and the main measure in plain counts."""
    results = {way: measure(target, homes, lost, months, way) for way in WAYS}
    ahead = sum(r["ahead"] for r in results.values())
    first, main = months.index("2023-07"), results[MAIN]
    approved, demolished = sum(homes[first:]), sum(lost[first:])
    return results, {
        "code": code, "council": name, "target": target,
        "needed_per_year": round(float(main["needed"]), 1), "small_target": int(main["needed"] < SMALL),
        "approved": approved, "demolition_approvals": demolished, "net": approved - demolished,
        "needed_by_now": round(float(main["needed"] * (len(months) - first) / 12)),
        "share_of_pace_pct": percent(main["achieved"], main["needed"]),
        "approved_last_12_months": sum(homes[-12:]), "demolition_approvals_last_12_months": sum(lost[-12:]),
        "catch_up_per_year": round(float(results["2023", "since start", "catch-up", "net"]["needed"]), 1),
        "ways_ahead": ahead, "label": label(ahead),
    }


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    targets = read_targets()
    check_targets(targets)
    folders = releases()
    approvals = read_release(folders[-1])
    all_months = check_approvals(approvals, targets, read_release(folders[-2]) if len(folders) > 1 else None)
    demolitions = read_demolitions()
    quarters = check_demolitions(demolitions, targets)
    year, quarter = quarters[-1].split("-")
    measured_to = f"{year}-{int(quarter) * 3:02d}"
    need(measured_to <= all_months[-1], f"demolitions run to {measured_to} but approvals stop at {all_months[-1]}")
    months = month_range(all_months[0], measured_to)

    def monthly(code):
        homes = [approvals[code, m]["homes"] for m in months]
        lost = [demolitions.get((code, f"{m[:4]}-{int(m[5:]) // 3}"), {"homes": 0})["homes"] if int(m[5:]) % 3 == 0 and m >= "2023-07" else 0 for m in months]
        return homes, lost

    series = {code: monthly(code) for code in targets}
    scores = {code: score(code, t["council"], t["target"], *series[code], months) for code, t in targets.items()}
    whole = [[sum(month) for month in zip(*(s[i] for s in series.values()))] for i in (0, 1)]
    vic_results, vic = score("VIC", "All 79 councils", sum(t["target"] for t in targets.values()), *whole, months)

    card = []
    for code, t in targets.items():
        row = scores[code][1]
        card.append({"code": code, "council": t["council"], "area": t["area"], "region": "Regional Victoria" if t["area"] in REGIONAL else "Metropolitan Melbourne",
                     "target": t["target"], "greenfield_target": t["greenfield"] or "", "established_target": t["established"] or "", **{k: v for k, v in row.items() if k not in ("code", "council", "target")}})
    card.sort(key=lambda r: r["council"])

    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    write_csv(results / "scorecard.csv", card)
    names = {c: t["council"] for c, t in targets.items()} | {"VIC": "All 79 councils"}
    write_csv(results / "measures.csv", [
        {"code": code, "council": names[code], "start": w[0], "window": w[1], "pace": w[2], "count": w[3], "main_measure": int(w == MAIN),
         "needed_per_year": round(float(r["needed"]), 1), "approved_per_year": round(float(r["achieved"]), 1), "share_of_pace_pct": "" if (p := percent(r["achieved"], r["needed"])) is None else p, "ahead": int(r["ahead"])}
        for code in [*sorted(targets, key=names.get), "VIC"] for w, r in (vic_results if code == "VIC" else scores[code][0]).items()])
    write_csv(results / "approvals_monthly.csv", [
        {"code": c, "council": names[c], "month": m, "homes": approvals[c, m]["homes"], "houses": approvals[c, m]["houses"], "other_dwellings": approvals[c, m]["homes"] - approvals[c, m]["houses"]}
        for c in sorted(targets, key=names.get) for m in all_months])
    write_csv(results / "demolitions_quarterly.csv", [
        {"code": c, "council": names[c], "quarter": q, "homes": demolitions[c, q]["homes"], "houses": demolitions[c, q]["houses"], "other_dwellings": demolitions[c, q]["homes"] - demolitions[c, q]["houses"]}
        for c in sorted(targets, key=names.get) for q in quarters])

    # Change one choice at a time from the main measure, and count the councils that switch sides.
    main_ahead = {c: s[0][MAIN]["ahead"] for c, s in scores.items()}
    choices = []
    for i, (choice, options) in enumerate(CHOICES.items()):
        for option, words in options.items():
            way = (*MAIN[:i], option, *MAIN[i + 1:])
            now = {c: s[0][way]["ahead"] for c, s in scores.items()}
            choices.append({"choice": choice, "option": option, "description": words, "main_measure": int(way == MAIN), "councils_ahead": sum(now.values()),
                            "switch_to_ahead": sum(now[c] and not main_ahead[c] for c in now), "switch_to_behind": sum(main_ahead[c] and not now[c] for c in now)})
    write_csv(results / "choices.csv", choices)

    # An extra check, added after the results were known, so it changes no label: what if July 2025 (26 years) were a third start?
    late = [("2025", *w) for w in itertools.product(*list(CHOICES.values())[1:])]
    changed = []
    for r in card:
        t = targets[r["code"]]["target"]
        ahead = sum(measure(t, *series[r["code"]], months, w)["ahead"] for w in late)
        if (r["ways_ahead"] == len(WAYS) and ahead < len(late)) or (r["ways_ahead"] == 0 and ahead > 0):
            changed.append(r["council"])

    first = next(iter(targets.values()))
    summary = {
        "councils": len(targets), "target_total": vic["target"], "ways": len(WAYS), "release": folders[-1].name,
        "first_month": all_months[0], "latest_month": all_months[-1], "measured_to": measured_to,
        "labels": {x: sum(r["label"] == x for r in card) for x in LABELS}, "small_targets": sum(r["small_target"] for r in card),
        "ahead_on_main_measure": sum(main_ahead.values()), "median_share_of_pace_pct": statistics.median(r["share_of_pace_pct"] for r in card),
        "would_change_with_2025_start": changed, "victoria": vic,
        "clause_version": first["clause_version"], "clause_date": first["clause_date"],
        "approval_figures": len(targets) * len(all_months),
    }
    (results / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")

    # The site reads one file. Monthly figures are lists in month order, to keep it small.
    demo = ROOT / "demo"
    site = {"summary": summary, "choices": choices, "ways": [list(w) for w in WAYS], "months": all_months, "quarters": quarters, "councils": [
        {**r, "homes": [approvals[r["code"], m]["homes"] for m in all_months], "houses": [approvals[r["code"], m]["houses"] for m in all_months],
         "demolitions": [demolitions[r["code"], q]["homes"] for q in quarters],
         "results": [[round(float(x["needed"]), 1), round(float(x["achieved"]), 1), int(x["ahead"]), percent(x["achieved"], x["needed"])] for x in scores[r["code"]][0].values()]} for r in card]}
    (demo / "data.json").write_text(json.dumps(site, separators=(",", ":")), encoding="utf-8", newline="\n")
    downloads = demo / "downloads"
    downloads.mkdir(exist_ok=True)
    for name in ("scorecard.csv", "measures.csv", "approvals_monthly.csv", "demolitions_quarterly.csv", "choices.csv"):
        shutil.copyfile(results / name, downloads / name)
    return summary


if __name__ == "__main__":
    s = main()
    print(f"measured {s['councils']} councils {s['ways']} ways to {s['measured_to']}: {s['labels']}")
