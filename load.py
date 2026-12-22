"""Read the saved downloads, join them, and refuse to go on if anything doesn't add up."""
import csv
import gzip
import io
from pathlib import Path

from fetch import OLD_CODES, OTHER_AREAS, RAW, STATE, TARGETS

STATE_TOTAL = 2_239_700  # the state's published 2.24 million homes, to the nearest hundred
KINDS = {"100": "homes", "110": "houses"}  # ABS building types: total residential, houses


class DataProblem(Exception):
    """The data isn't what we expect. Nothing is published until someone has looked."""


def need(ok, message):
    if not ok:
        raise DataProblem(message)


def read_targets(path=TARGETS):
    with open(path, encoding="utf-8") as f:
        rows = [{**r, **{k: int(r[k]) if r[k] else None for k in ("target", "greenfield", "established")}} for r in csv.DictReader(f)]
    return {r["code"]: r for r in rows}


def check_targets(targets):
    need(len(targets) == 79, f"{len(targets)} councils have a target, expected 79")
    total = sum(r["target"] for r in targets.values())
    need(total == STATE_TOTAL, f"targets add up to {total:,}, expected {STATE_TOTAL:,}")
    for r in targets.values():
        if r["greenfield"] or r["established"]:
            need((r["greenfield"] or 0) + (r["established"] or 0) == r["target"], f"{r['council']}: greenfield and established area don't add up to the target")


def month_range(first, last):
    """Every month from '2018-07' to '2026-10', both included."""
    (y, m), end, out = map(int, first.split("-")), last, []
    while (month := f"{y}-{m:02d}") <= end:
        out.append(month)
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out


def releases():
    return sorted(p for p in RAW.glob("*/") if any(p.glob("BA_LGA*.csv.gz")))


def read_release(folder):
    """{(area code, month): {"homes": n, "houses": n}} for one dated download, with old council codes brought up to date."""
    out = {}
    for path in sorted(folder.glob("BA_LGA*.csv.gz")):
        rows = list(csv.DictReader(io.StringIO(gzip.decompress(path.read_bytes()).decode("utf-8-sig"))))
        need(rows, f"{path.name} is empty")
        for r in rows:
            cell = out.setdefault((OLD_CODES.get(r["REGION"], r["REGION"]), r["TIME_PERIOD"]), {})
            kind = KINDS[r["BUILDING_TYPE"]]
            need(kind not in cell, f"{path.name}: {r['REGION']} {r['TIME_PERIOD']} appears twice")
            need(r["OBS_VALUE"].isdigit(), f"{path.name}: {r['REGION']} {r['TIME_PERIOD']} has the value '{r['OBS_VALUE']}'")
            cell[kind] = int(r["OBS_VALUE"])
    return out


def check_approvals(approvals, targets, previous=None):
    """Return the list of months, or stop. `previous` is the release before this one."""
    areas, months = {a for a, _ in approvals}, sorted({m for _, m in approvals})
    need(areas - {STATE, *OTHER_AREAS} == targets.keys(),
         f"council codes differ between approvals and targets: {sorted((areas - {STATE, *OTHER_AREAS}) ^ targets.keys())}")
    need(months == month_range(months[0], months[-1]), "there is a gap in the months")
    for month in months:
        for code in [*targets, STATE]:
            cell = approvals.get((code, month), {})
            need(cell.keys() == {"homes", "houses"}, f"{code} {month}: missing figures")
            need(0 <= cell["houses"] <= cell["homes"], f"{code} {month}: more houses than homes")
        for kind in KINDS.values():
            parts = sum(approvals.get((a, month), {}).get(kind, 0) for a in areas - {STATE})
            need(parts == approvals[STATE, month][kind], f"{month}: areas add up to {parts} {kind}, but the ABS state total is {approvals[STATE, month][kind]}")
    if previous:
        lost = {m for _, m in previous} - set(months)
        need(not lost, f"months in the last release are missing from this one: {sorted(lost)}")
    return months
