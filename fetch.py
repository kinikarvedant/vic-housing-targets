"""Download the three sources and keep a dated copy.

1. Monthly dwelling approvals for every Victorian council, from the ABS Data API.
2. Quarterly demolition approvals for every council, from the files the ABS publishes with each monthly issue.
3. The 2051 housing targets, from clause 16.01-1S of the Victoria Planning Provisions.

    python fetch.py

A new folder in data/raw/ is written only when the approvals have changed since the last one, so old releases are
never overwritten. Demolition files are kept side by side, because each one covers only this financial year and the last.
data/targets.csv is written once. After that the clause is read again on every run, and the script stops if any target
has changed, because a changed target needs a person to look at it.
"""
import csv
import datetime
import gzip
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

import pypdf

ROOT = Path(__file__).parent
RAW, TARGETS = ROOT / "data/raw", ROOT / "data/targets.csv"
DEMOLITIONS = RAW / "demolitions"
API = "https://data.api.abs.gov.au/rest"
CLAUSE = "https://api.app.planning.vic.gov.au/planning/v2/generate/vpp/ordinanceNumber/16.01"
ISSUES = "https://www.abs.gov.au/statistics/industry/building-and-construction/building-approvals-australia"
OLDER_ISSUES = ["2026-01", "2026-06"]  # together these reach back to July 2022
FIRST_YEAR = 2018  # the ABS has one dataset per financial year: BA_LGA2018 is July 2018 to June 2019
STATE = "2"
# Not councils, but part of the state total: unincorporated Victoria, no usual address, offshore and shipping.
OTHER_AREAS = ["29399", "29499", "29799"]
OLD_CODES = {"25250": "24700"}  # Moreland was renamed Merri-bek and got a new code from 2023-24
AREAS = ["Growth Municipalities", "Inner Melbourne", "Middle Melbourne", "Outer Melbourne", "Barwon", "Central Highlands",
         "Gippsland", "Goulburn", "Great South Coast", "Loddon Campaspe", "Mallee", "Ovens Murray", "Wimmera Southern Mallee"]


def get(url, accept="*/*", tries=4):
    """Fetch a URL. Tries again on a dropped connection or a busy server, but not when the server says no."""
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": accept}), timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429 or n == tries - 1:
                raise
        except OSError:
            if n == tries - 1:
                raise
        time.sleep(5 * 2 ** n)


def plain(name):
    """'Colac-Otway (S)' and 'Kingston (C) (Vic.)' become 'Colac Otway' and 'Kingston'."""
    return re.sub(r"\s*\([^)]*\)", "", name).replace("Colac-Otway", "Colac Otway").strip()


def read_clause(pdf):
    """The target tables in clause 16.01-1S: {council: (area, total, greenfield, established)} and the clause's version."""
    text = "\n".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(pdf)).pages)
    date, version = re.search(r"16\.01-1S\s+(\d\d/\d\d/\d{4})\s+(VC\d+)", text).groups()
    tables = re.sub(r"Wimmera Southern\s+Mallee", "Wimmera Southern Mallee", text[text.index("Table 1"):])
    number = r"([\d,]{3,}|-)"
    rows, area = {}, None
    for line in tables.splitlines():
        if line.strip(" -") in AREAS:  # some headings are followed by a stray dash
            area = line.strip(" -")
        elif m := re.fullmatch(rf"\s*([A-Z][A-Za-z]+(?:[ -][A-Za-z]+)*)\s+([\d,]{{3,}})\s+{number}\s+{number}\s*", line):
            values = tuple(None if x == "-" else int(x.replace(",", "")) for x in m.groups()[1:])
            if m[1] in rows:  # Mitchell is printed twice, as a growth area and under Goulburn
                assert rows[m[1]][1:] == values, f"two different targets for {m[1]}"
            else:
                rows[m[1]] = (area, *values)
    return rows, version, datetime.datetime.strptime(date, "%d/%m/%Y").date().isoformat()


def check_targets(today):
    """Write data/targets.csv the first time. After that, stop if the clause no longer matches it."""
    rows, version, dated = read_clause(get(CLAUSE))
    if len(rows) != 79:
        sys.exit(f"clause 16.01-1S: read {len(rows)} councils, expected 79. Has the table's layout changed?")
    if not TARGETS.exists():
        year = max(financial_years(today))
        codelist = json.loads(get(f"{API}/codelist/ABS/CL_LGA_{year}", "application/vnd.sdmx.structure+json"))
        codes = {plain(c["name"]): c["id"] for c in codelist["data"]["codelists"][0]["codes"] if re.fullmatch(r"2\d{4}", c["id"])}
        with open(TARGETS, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["code", "council", "area", "target", "greenfield", "established", "clause_version", "clause_date", "date_read", "source"])
            for name, (area, *values) in sorted(rows.items()):
                w.writerow([codes[name], name, area, *("" if v is None else v for v in values), version, dated, today, CLAUSE])
        print(f"targets: wrote {len(rows)} councils from {version}")
        return
    with open(TARGETS, encoding="utf-8") as f:
        ours = {r["council"]: tuple(int(r[k]) if r[k] else None for k in ("target", "greenfield", "established")) for r in csv.DictReader(f)}
    theirs = {k: v[1:] for k, v in rows.items()}
    if ours != theirs:
        changed = {k: (ours.get(k), theirs.get(k)) for k in ours.keys() | theirs.keys() if ours.get(k) != theirs.get(k)}
        sys.exit(f"the targets in clause 16.01-1S ({version}, {dated}) have changed (ours, theirs): {changed}")
    print(f"targets: unchanged in {version} ({dated})")


def financial_years(today):
    return range(FIRST_YEAR, int(today[:4]) + (int(today[5:7]) >= 7))


def fetch_approvals(today):
    """One CSV per financial year, exactly as the ABS sends it: dwelling units approved, all sectors, all work, monthly."""
    with open(TARGETS, encoding="utf-8") as f:
        regions = "+".join([STATE, *(r["code"] for r in csv.DictReader(f)), *OLD_CODES, *OTHER_AREAS])
    years = financial_years(today)

    def one(y):
        try:
            return get(f"{API}/data/ABS,BA_LGA{y}/1.9.TOT.100+110..{regions}.M?dimensionAtObservation=AllDimensions", "application/vnd.sdmx.data+csv")
        except urllib.error.HTTPError as e:
            if e.code == 404 and y == years[-1]:  # the new financial year's first figures come out in September
                return None
            raise

    with ThreadPoolExecutor(3) as pool:
        return {y: d for y, d in zip(years, pool.map(one, years)) if d}


def fetch_demolitions(issue):
    """The council demolition file from one monthly issue of Building Approvals, such as '2026-10'."""
    path = DEMOLITIONS / f"demolitions_lga_at_{issue.replace('-', '')}.zip"
    if path.exists():
        return
    month = datetime.date.fromisoformat(f"{issue}-01")
    try:
        data = get(f"{ISSUES}/{month:%b}-{month:%Y}/{path.name}".lower())
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        print(f"demolitions: no council file in the {issue} issue")  # results stay at the last quarter we have
        return
    if not zipfile.is_zipfile(io.BytesIO(data)):
        sys.exit(f"demolitions: the ABS sent something that isn't a zip file for {issue}")
    DEMOLITIONS.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print(f"demolitions: saved {path.name}")


def rows_of(data):
    return sorted(data.decode("utf-8-sig").split("\n"))


def main():
    today = datetime.datetime.now(ZoneInfo("Australia/Melbourne")).date().isoformat()
    check_targets(today)
    files = fetch_approvals(today)
    latest = max(m for d in files.values() for m in re.findall(r",(\d{4}-\d\d),", d.decode("utf-8")))
    for issue in [*OLDER_ISSUES, latest]:
        fetch_demolitions(issue)
    last = max(RAW.glob("2*/"), default=None)
    if last and all((p := last / f"BA_LGA{y}.csv.gz").exists() and rows_of(gzip.decompress(p.read_bytes())) == rows_of(d) for y, d in files.items()):
        print(f"approvals: nothing new since {last.name}")
        return
    folder = RAW / today
    folder.mkdir(parents=True, exist_ok=False)  # an existing folder is an old release: never write over it
    for y, d in files.items():
        (folder / f"BA_LGA{y}.csv.gz").write_bytes(gzip.compress(d, mtime=0))
    print(f"approvals: saved {len(files)} files to data/raw/{today}")


if __name__ == "__main__":
    main()
