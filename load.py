"""Read the saved downloads, join them, and refuse to go on if anything doesn't add up."""
import csv
import gzip
import io
import zipfile

from fetch import DEMOLITIONS, OLD_CODES, OTHER_AREAS, RAW, STATE, TARGETS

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
    """Folders of saved approvals, oldest first."""
    return sorted(RAW.glob("2*/"))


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


def read_demolitions(folder=DEMOLITIONS):
    """{(area code, quarter): {"homes": n, "houses": n}}. Quarters look like '2026-3'. A newer file replaces an older one."""
    out = {}
    for path in sorted(folder.glob("demolitions_lga_at_*.zip")):
        this = {}
        with zipfile.ZipFile(path) as z:
            for name in (n for n in z.namelist() if n.endswith(".csv")):
                for r in csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig"))):
                    if r["LGA_code"] != STATE and not (len(r["LGA_code"]) == 5 and r["LGA_code"].startswith(STATE)):
                        continue  # another state
                    cell = this.setdefault((r["LGA_code"], r["app_quarter"]), {})
                    need(r["type_bld"] not in cell, f"{path.name}: {r['LGA_code']} {r['app_quarter']} appears twice")
                    cell[r["type_bld"]] = int(r["demo"])
        for (area, quarter), cell in [x for x in this.items() if x[0][0] in OLD_CODES]:  # listed beside the new code, with zeros under the one not in use
            new = this[OLD_CODES[area], quarter]
            need(not (any(cell.values()) and any(new.values())), f"{path.name}: {quarter} has figures under both the old and new code for {area}")
            this[OLD_CODES[area], quarter] = {k: new[k] + cell[k] for k in new}
            del this[area, quarter]
        out |= {k: {"homes": v["110"] + v["850"], "houses": v["110"]} for k, v in this.items()}  # 110 is houses, 850 is every other home
    return out


def check_demolitions(demolitions, targets, first="2023-3"):
    """Return the quarters from `first` on, or stop."""
    quarters = sorted({q for _, q in demolitions if q >= first})
    y, q = map(int, quarters[0].split("-"))
    for i, quarter in enumerate(quarters):
        need(quarter == f"{y + (q - 1 + i) // 4}-{(q - 1 + i) % 4 + 1}", f"demolitions: a quarter is missing before {quarter}")
        areas = {a for a, x in demolitions if x == quarter} - {STATE}
        need(targets.keys() <= areas, f"demolitions {quarter}: no figure for {sorted(targets.keys() - areas)}")
        parts, whole = sum(demolitions[a, quarter]["homes"] for a in areas), demolitions[STATE, quarter]["homes"]
        need(parts == whole, f"demolitions {quarter}: areas add up to {parts}, but the ABS state total is {whole}")
    need(quarters[0] == first, f"demolitions start at {quarters[0]}, expected {first}")
    return quarters
