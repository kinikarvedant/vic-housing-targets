"""Write the Excel workbook from the files in results/. Every figure that can be a formula is one.

    python workbook.py        writes demo/downloads/vic-housing-targets.xlsx

Each formula is saved with its answer, because Excel doesn't calculate a downloaded file until the reader clicks
Enable Editing.
"""
import csv
import datetime
import json
from pathlib import Path

import xlsxwriter

from build import CHOICES, END_YEAR, LABELS, SMALL, WAYS

ROOT = Path(__file__).parent
OUT = ROOT / "demo/downloads/vic-housing-targets.xlsx"
SITE = "https://kinikarvedant.github.io/vic-housing-targets/"
CODE = "https://github.com/kinikarvedant/vic-housing-targets"
SHOWN = "Melbourne"  # the council the lookup opens on


def table(name):
    with open(ROOT / "results" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def day(month):
    return datetime.date(int(month[:4]), int(month[5:]), 1)


def main():
    s = json.loads((ROOT / "results/summary.json").read_text(encoding="utf-8"))
    card, approvals, demolitions, measures = map(table, ("scorecard.csv", "approvals_monthly.csv", "demolitions_quarterly.csv", "measures.csv"))
    end = day(s["measured_to"])
    book = xlsxwriter.Workbook(OUT)
    book.set_properties({"title": "Victorian Housing Target Tracker", "author": "Vedant Kinikar", "subject": f"Approvals to {s['latest_month']}",
                         "comments": SITE, "created": datetime.datetime.fromisoformat(s["release"])})
    book.set_calc_mode("auto")
    font = {"font_name": "Arial", "font_size": 10}
    book.formats[0].set_font_name("Arial")
    book.formats[0].set_font_size(10)
    fmt = lambda **k: book.add_format({**font, **k})
    title, head, wrap, bold = fmt(bold=True, font_size=16), fmt(bold=True, text_wrap=True, valign="bottom", bottom=1, bg_color="#F2F2F2"), fmt(text_wrap=True, valign="top"), fmt(bold=True)
    whole, one, pct, when, text, note = fmt(num_format="#,##0"), fmt(num_format="#,##0.0"), fmt(num_format="0.0%"), fmt(num_format="mmm yyyy", align="left"), fmt(), fmt(font_color="#5A5A5A", text_wrap=True, valign="top")
    pick = fmt(bg_color="#FFF2B3", font_color="#0000FF", border=1, bold=True)
    when_right, head_right = fmt(num_format="mmm yyyy", align="right"), fmt(bold=True, align="right", bottom=1, bg_color="#F2F2F2")
    big, link = fmt(bold=True, num_format="#,##0"), fmt(font_color="#0000FF", underline=1)

    front, look, all_, ways, monthly, quarterly, about = (book.add_worksheet(n) for n in ("Summary", "Council lookup", "All councils", "24 ways", "Approvals", "Demolitions", "Method and sources"))
    for sheet in (front, look, about):
        sheet.hide_gridlines(2)

    # ---- the data sheets, and names for their columns so formulas can be read
    def data(sheet, headers, rows, widths, formats):
        sheet.write_row(0, 0, headers, head)
        for i, row in enumerate(rows, 1):
            for j, value in enumerate(row):
                sheet.write_datetime(i, j, value, formats[j]) if isinstance(value, datetime.date) else sheet.write(i, j, value, formats[j])
        for j, w in enumerate(widths):
            sheet.set_column(j, j, w)
        sheet.freeze_panes(1, 1)
        sheet.autofilter(0, 0, len(rows), len(headers) - 1)

    def name(label, sheet, column, rows):
        book.define_name(label, f"='{sheet}'!${column}$2:${column}${rows + 1}")

    data(monthly, ["Council", "Month", "Homes approved", "Houses", "Other homes"], [(r["council"], day(r["month"]), int(r["homes"]), int(r["houses"]), int(r["other_dwellings"])) for r in approvals], [24, 12, 12, 12, 12], [text, when, whole, whole, whole])
    data(quarterly, ["Council", "Last month of quarter", "Homes approved for demolition", "Houses", "Other homes"],
         [(r["council"], datetime.date(int(r["quarter"][:4]), int(r["quarter"][5]) * 3, 1), int(r["homes"]), int(r["houses"]), int(r["other_dwellings"])) for r in demolitions], [24, 14, 16, 12, 12], [text, when, whole, whole, whole])
    for label, column in {"approvals_council": "A", "approvals_month": "B", "approvals_homes": "C", "approvals_houses": "D"}.items():
        name(label, "Approvals", column, len(approvals))
    for label, column in {"demolitions_council": "A", "demolitions_quarter": "B", "demolitions_homes": "C"}.items():
        name(label, "Demolitions", column, len(demolitions))

    words = {(c, o): w for c, options in CHOICES.items() for o, w in options.items()}
    data(ways, ["Council", *("Clock starts", "Approvals used", "Pace", "Demolitions"), "Needed a year", "Approved a year", "Share of pace", "Result"],
         [(r["council"], words["start", r["start"]], words["window", r["window"]], words["pace", r["pace"]], words["count", r["count"]], float(r["needed_per_year"]), float(r["approved_per_year"]),
           "met" if r["share_of_pace_pct"] == "" else float(r["share_of_pace_pct"]) / 100, "Ahead" if r["ahead"] == "1" else "Behind") for r in measures], [24, 24, 28, 16, 36, 12, 12, 12, 10], [text] * 5 + [one, one, pct, text])

    # ---- all councils: counts are data, everything else is worked out here
    n = len(card)
    all_.write_row(0, 0, ["Council", "Region", "Target by 2051", "Homes approved since July 2023", "Demolition approvals since July 2023", "Net approvals", "Needed a year, even pace", "Needed by now", "Share of even pace",
                          "Ways ahead, out of 24", "Result", "Small target?"], head)
    for i, r in enumerate(card, 1):
        x, target, net = i + 1, int(r["target"]), int(r["net"])
        all_.write_row(i, 0, [r["council"], r["region"]], text)
        all_.write_number(i, 2, target, whole)
        for column, source, data_date, value in ((3, "approvals", "approvals_month", r["approved"]), (4, "demolitions", "demolitions_quarter", r["demolition_approvals"])):
            all_.write_formula(i, column, f'=SUMIFS({source}_homes,{source}_council,A{x},{data_date},">="&first_month,{data_date},"<="&last_month)', whole, int(value))
        all_.write_formula(i, 5, f"=D{x}-E{x}", whole, net)
        all_.write_formula(i, 6, f"=C{x}/({END_YEAR}-YEAR(first_month))", one, target / 28)
        all_.write_formula(i, 7, f"=G{x}*years_measured", whole, target / 28 * s_years(s))
        all_.write_formula(i, 8, f"=F{x}/H{x}", pct, net / (target / 28 * s_years(s)))
        all_.write_formula(i, 9, f'=COUNTIFS(ways_council,A{x},ways_result,"Ahead")', whole, int(r["ways_ahead"]))
        all_.write_formula(i, 10, f'=IF(J{x}={len(WAYS)},"{LABELS[0]}",IF(J{x}=0,"{LABELS[2]}","{LABELS[1]}"))', text, r["label"])
        all_.write_formula(i, 11, f'=IF(G{x}<{SMALL},"Yes","")', text, "Yes" if r["small_target"] == "1" else "")
    for j, w in enumerate([24, 24, 11, 13, 13, 10, 12, 11, 11, 11, 25, 9]):
        all_.set_column(j, j, w)
    all_.freeze_panes(1, 1)
    all_.autofilter(0, 0, n, 11)
    for label, sheet, column, rows in (("councils", "All councils", "A", n), ("targets", "All councils", "C", n), ("results", "All councils", "K", n), ("ways_council", "24 ways", "A", len(measures)), ("ways_result", "24 ways", "I", len(measures))):
        name(label, sheet, column, rows)

    # ---- summary
    front.set_column(0, 0, 46)
    front.set_column(1, 1, 16)
    front.set_column(2, 2, 60)
    front.write(0, 0, "Victorian Housing Target Tracker", title)
    front.merge_range(1, 0, 1, 2, "Are enough homes being approved in each council area to be on pace for its 2051 housing target?", text)
    front.write_url(2, 0, SITE, link, "Open the live tracker")
    front.write(4, 0, "Measured from", bold)
    front.write_datetime(4, 1, day("2023-07"), when)
    front.write(5, 0, "Measured to", bold)
    front.write_datetime(5, 1, end, when)
    front.write(5, 2, "The last quarter with demolition figures", text)
    front.write(6, 0, "Years measured", bold)
    front.write_formula(6, 1, "=((YEAR(last_month)-YEAR(first_month))*12+MONTH(last_month)-MONTH(first_month)+1)/12", fmt(num_format="0.00", align="left"), s_years(s))
    front.write(4, 2, "The clock starts in July 2023. See the method sheet.", text)
    for label, cell in (("first_month", "$B$5"), ("last_month", "$B$6"), ("years_measured", "$B$7")):
        book.define_name(label, f"=Summary!{cell}")
    front.write_row(8, 0, ["Result", "Council areas", "What it means"], head)
    front.write(8, 1, "Council areas", head_right)
    for i, (label, meaning) in enumerate(zip(LABELS, ("Enough homes approved to keep the pace, under all 24 methods", "Ahead under some methods and behind under others", "Fewer homes approved than the pace needs, under all 24 methods")), 9):
        front.write(i, 0, label, text)
        front.write_formula(i, 1, f"=COUNTIF(results,A{i + 1})", big, s["labels"][label])
        front.write(i, 2, meaning, fmt(indent=1))
    front.write(12, 0, "All councils", bold)
    front.write_formula(12, 1, "=SUM(B10:B12)", big, n)
    v = s["victoria"]
    front.write_row(14, 0, ["All 79 council areas together", "", ""], head)
    for i, (label, formula, f, value) in enumerate((("Target by 2051", "=SUM(targets)", big, v["target"]), ("Homes approved", f"=SUM('All councils'!D2:D{n + 1})", big, v["approved"]), ("Demolition approvals", f"=SUM('All councils'!E2:E{n + 1})", big, v["demolition_approvals"]),
                                                    ("Net approvals", "=B17-B18", big, v["net"]), ("Needed by now, at an even pace", f"=B16/({END_YEAR}-YEAR(first_month))*years_measured", big, v["target"] / 28 * s_years(s)), ("Share of even pace", "=B19/B20", fmt(bold=True, num_format="0.0%"), v["net"] / (v["target"] / 28 * s_years(s)))), 15):
        front.write(i, 0, label, text)
        front.write_formula(i, 1, formula, f, value)

    # ---- the lookup
    rows = [r for r in approvals if r["council"] == SHOWN]
    mine = next(r for r in card if r["council"] == SHOWN)
    look.set_column(0, 0, 44)
    look.set_column(1, 1, 40)
    look.set_column(2, 5, 14)
    look.write(0, 0, "Look up a council, and change the method", title)
    look.merge_range(1, 0, 1, 1, "Change the yellow cells. Everything else on this sheet works itself out.", note)
    look.write(3, 0, "Council", bold)
    look.write(3, 1, SHOWN, pick)
    look.data_validation(3, 1, 3, 1, {"validate": "list", "source": "=councils", "error_title": "Not on the list", "error_message": "Choose one of the 79 councils."})
    for i, (label, choice) in enumerate((("When the clock starts", "start"), ("Which approvals show the pace", "window"), ("How the target is spread", "pace"), ("What counts", "count")), 4):
        options = list(CHOICES[choice].values())
        look.write(i, 0, label, bold)
        look.write(i, 1, options[0], pick)
        look.data_validation(i, 1, i, 1, {"validate": "list", "source": options})
    years, target, net = s_years(s), int(mine["target"]), int(mine["net"])
    start_words, window_words, pace_words, count_words = ([*o.values()] for o in CHOICES.values())
    steps = [
        ("Target by 2051", "=INDEX(targets,MATCH(B4,councils,0))", whole, target),
        ("Clock starts", f'=DATE(IF(B5="{start_words[0]}",2023,2024),7,1)', when_right, 45108),
        ("First month counted", f'=IF(B6="{window_words[0]}",B12,EDATE(last_month,IF(B6="{window_words[1]}",-35,-11)))', when_right, 45108),
        ("Years counted", "=((YEAR(last_month)-YEAR(B13))*12+MONTH(last_month)-MONTH(B13)+1)/12", fmt(num_format="0.00", align="right"), years),
        ("Homes approved in those months", '=SUMIFS(approvals_homes,approvals_council,B4,approvals_month,">="&B13,approvals_month,"<="&last_month)', whole, int(mine["approved"])),
        ("Demolition approvals in those months", '=SUMIFS(demolitions_homes,demolitions_council,B4,demolitions_quarter,">="&B13,demolitions_quarter,"<="&last_month)', whole, int(mine["demolition_approvals"])),
        ("Homes that count", f'=B15-IF(B8="{count_words[0]}",B16,0)', whole, net),
        ("Homes a year", "=B17/B14", one, net / years),
        ("Homes counted since the clock started", f'=SUMIFS(approvals_homes,approvals_council,B4,approvals_month,">="&B12,approvals_month,"<="&last_month)-IF(B8="{count_words[0]}",SUMIFS(demolitions_homes,demolitions_council,B4,demolitions_quarter,">="&B12,demolitions_quarter,"<="&last_month),0)', whole, net),
        ("Years left", f"={END_YEAR}-YEAR(B12)-((YEAR(last_month)-YEAR(B12))*12+MONTH(last_month)-MONTH(B12)+1)/12", fmt(num_format="0.00", align="right"), 28 - years),
        ("Needed a year", f'=IF(B7="{pace_words[0]}",B11/({END_YEAR}-YEAR(B12)),MAX(0,(B11-B19)/B20))', one, target / 28),
        ("Share of pace", '=IF(B21=0,"met",B18/B21)', pct, net / years / (target / 28)),
    ]
    look.write_row(9, 0, ["Working", ""], head)
    for i, (label, formula, f, value) in enumerate(steps, 10):
        look.write(i, 0, label, text)
        look.write_formula(i, 1, formula, f, value)
    look.write(22, 0, "Result for this method", bold)
    look.write_formula(22, 1, '=IF(B18>=B21,"Ahead","Behind")', fmt(bold=True, align="right"), "Ahead" if float(mine["share_of_pace_pct"]) >= 100 else "Behind")
    look.write(23, 0, "Across all 24 methods", bold)
    look.write_formula(23, 1, '=INDEX(results,MATCH(B4,councils,0))&", ahead in "&COUNTIFS(ways_council,B4,ways_result,"Ahead")&" of 24"', fmt(bold=True, align="right"), f"{mine['label']}, ahead in {mine['ways_ahead']} of 24")

    first_year, last_year = int(s["first_month"][:4]), int(s["latest_month"][:4]) - (int(s["latest_month"][5:]) < 7)
    look.write_row(25, 0, ["Homes approved, year to June", ""], head)
    look.write_row(25, 2, ["Houses", "Other homes", "All homes"], head_right)
    for i, y in enumerate(range(first_year, last_year + 1), 26):
        year = [r for r in rows if f"{y}-07" <= r["month"] < f"{y + 1}-07"]
        look.write(i, 0, f"{y}-{(y + 1) % 100:02d}" + ("" if len(year) == 12 else f", {len(year)} months"), text)
        span = f'approvals_council,$B$4,approvals_month,">="&DATE({y},7,1),approvals_month,"<"&DATE({y + 1},7,1)'
        look.write_formula(i, 2, f"=SUMIFS(approvals_houses,{span})", whole, sum(int(r["houses"]) for r in year))
        look.write_formula(i, 3, f"=E{i + 1}-C{i + 1}", whole, sum(int(r["other_dwellings"]) for r in year))
        look.write_formula(i, 4, f"=SUMIFS(approvals_homes,{span})", whole, sum(int(r["homes"]) for r in year))
    chart = book.add_chart({"type": "column", "subtype": "stacked"})
    for column, label, colour in ((2, "Houses", "#008F7A"), (3, "Other homes", "#8A5CC2")):
        chart.add_series({"name": label, "categories": ["Council lookup", 26, 0, i, 0], "values": ["Council lookup", 26, column, i, column], "fill": {"color": colour}, "border": {"color": "white", "width": 1}, "gap": 60})
    chart.set_title({"name": "Homes approved, year to June", "name_font": {"name": "Arial", "size": 11}, "overlay": False})
    chart.set_legend({"position": "bottom", "font": {"name": "Arial"}})
    chart.set_y_axis({"num_format": "#,##0", "major_gridlines": {"visible": True, "line": {"color": "#E4E4E4"}}, "line": {"none": True}, "num_font": {"name": "Arial"}})
    chart.set_x_axis({"num_font": {"name": "Arial"}})
    chart.set_size({"width": 620, "height": 380})
    look.insert_chart("D3", chart, {"description": "Stacked columns of houses and other homes approved in the chosen council, by financial year. The numbers are in the table below."})

    # ---- method
    about.set_column(0, 0, 110)
    about.write(0, 0, "Method and sources", title)
    lines = [
        "A council area is ahead when homes approved there each year are at least the homes needed each year. Otherwise it is behind.",
        "Four choices are open: when the clock starts, which approvals show the current pace, how the target is spread, and whether demolitions come off. Every combination is tested, which makes 24.",
        "The target is a planning target, not a yearly quota. Councils don't build the homes, and permits can come from a private building surveyor or the council's own. Behind describes the pace in the area. It doesn't mean a council has broken a rule.",
        "The planning rules give no dates. The year 2051 comes from the state's 2023 Housing Statement, and June 2051 is assumed. The targets joined the rules in September 2025, so the results include about two years before that.",
        "An approval isn't a finished home, and a demolition approval isn't always used. The ABS revises its figures, mostly within 12 to 18 months. Nothing here is a forecast.",
        f"A small target needs fewer than {SMALL} homes a year. One apartment building can change the result there.",
        f"Targets: Victoria Planning Provisions, clause 16.01-1S, {s['clause_version']}, {s['clause_date']}.",
        "Approvals and demolition approvals: based on Australian Bureau of Statistics data, Building Approvals, CC BY 4.0. The ABS hasn't checked or endorsed this workbook.",
    ]
    for i, line in enumerate(lines, 2):
        about.write(i, 0, line, wrap)
    about.write_url(len(lines) + 3, 0, f"{CODE}/blob/main/docs/method.md", link, "Read the full method")
    about.write_url(len(lines) + 4, 0, CODE, link, "Source code and data")
    book.close()


def s_years(s):
    a, b = day("2023-07"), day(s["measured_to"])
    return ((b.year - a.year) * 12 + b.month - a.month + 1) / 12


if __name__ == "__main__":
    main()
    print(f"saved {OUT.relative_to(ROOT)}")
