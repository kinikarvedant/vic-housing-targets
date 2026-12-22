# Victorian Housing Target Tracker

**[Open the live tracker](https://kinikarvedant.github.io/vic-housing-targets/)**

Each of Victoria's 79 councils has a housing target for 2051. Are enough homes being approved in each area to be on pace for it, and does the answer hold if you measure it another reasonable way?

**As of 22 December 2026** (approvals and demolition approvals to September 2026):

| Result | Council areas |
|---|---|
| Ahead of the pace under all 24 methods | 11 |
| Depends on the method | 21 |
| Behind the pace under all 24 methods | 47 |

Four of the 11 have small targets, where one apartment building can change the result. The live page has the current figures.

![The tracker's opening page, with the three results above a map of Victoria's council areas](docs/tracker.png)

## How it works

The tracker compares two official sources: the housing targets in Victoria's planning rules, and the Australian Bureau of Statistics (ABS) counts of homes approved in each council area.

Four things about that comparison are open to choice: when the clock starts, which approvals show the current pace, how the target is spread over the years, and whether demolitions come off. The tracker measures every council area with all 24 combinations and says which results never change. The [method](docs/method.md) was saved in the project's history before the results, and every later change to it is listed.

## What it can't tell you

- An approval isn't a finished home, and a demolition approval isn't always used.
- The targets are planning targets, not yearly quotas. Councils don't build the homes, and permits can come from a private building surveyor. "Behind" describes the pace in an area, not a council's performance.
- The planning rules give no dates. 2051 comes from the state's 2023 Housing Statement. We test July 2023 and July 2024 as the start, and assume the targets end in June 2051.
- The targets joined the planning rules in September 2025, so the results include time before councils had a final target.
- Small areas swing a lot. Any area needing fewer than 50 homes a year is marked.
- The ABS revises its figures, so a result close to the line can change.

## Get the data

Everything is in [`results/`](results) as CSV, and on the live page as an Excel workbook with working formulas and a Power BI report.

| File | What's in it |
|---|---|
| `scorecard.csv` | One row per council: target, approvals, demolition approvals, label |
| `measures.csv` | All 24 results for every council |
| `approvals_monthly.csv` | Homes approved each month since July 2018 |
| `demolitions_quarterly.csv` | Homes approved for demolition each quarter since July 2023 |
| `choices.csv` | How many councils change sides when one choice changes |

The [Power BI report](https://kinikarvedant.github.io/vic-housing-targets/downloads/vic-housing-targets.pbix) opens in Power BI Desktop, which is free and runs on Windows. It shows the figures from the day it was saved, 22 December 2026. Press Refresh to load the newest ones. Its model and pages are also in [`powerbi/`](powerbi) as text files.

![The Power BI report's first page, with four headline figures, four pickers for the method, a table of councils and a bar chart of planning areas](docs/power-bi-overview.png)

Quarters look like `2023-3`, which means July to September 2023.

The ABS downloads behind them are kept in [`data/raw/`](data/raw). Approvals get a new dated folder for each release, so later revisions can be seen.

## Run it yourself

You need Git and Python 3.12 or newer.

```
git clone https://github.com/kinikarvedant/vic-housing-targets
cd vic-housing-targets
pip install -r requirements.txt
python fetch.py          # looks for new figures
python build.py          # works out the results
python workbook.py       # writes the Excel workbook
python test_build.py     # checks everything
python -m http.server --directory demo
```

Then open http://localhost:8000 in your browser.

A scheduled job does the same each month and publishes the page. If the figures don't add up to the ABS total for Victoria, or a target has changed, it stops and the last good version stays up.

The [guide](docs/guide.md) explains every step: what was done, what else was possible, and what went wrong.

## Related work

- Delora tracks all 79 Victorian councils against their targets, with suburb estimates and comparisons between similar councils.
- [Ontario Housing Targets](https://github.com/vyvjt/ontario-housing-targets) reports on 50 Ontario municipalities.
- [BC Housing Indicators](https://github.com/emmabranch/bc-housing-indicators) covers British Columbia, and tests whether its ratings hold under different cut-offs.
- [NSW Housing Targets](https://github.com/cjmuldoon/plotlay-nsw-housing-targets) compares ABS approvals with targets for 43 areas in New South Wales.

This tracker measures each area 24 ways and marks the results that change with the method.

## Sources and licence

Approvals, demolition approvals and boundaries are based on Australian Bureau of Statistics data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Targets are from the Victoria Planning Provisions, clause 16.01-1S. Full details are in [sources](docs/sources.md). Neither the ABS nor the Victorian Government has checked or endorsed this project.

The code is under the [MIT licence](LICENSE).

**To cite this:** Kinikar, V. (2026). *Victorian Housing Target Tracker*. https://kinikarvedant.github.io/vic-housing-targets/
