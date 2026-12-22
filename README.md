# Victorian Housing Target Tracker

**[Open the live tracker](https://kinikarvedant.github.io/vic-housing-targets/)**

Each of Victoria's 79 councils has a housing target for 2051. Are enough homes being approved in each area to be on pace for it, and does the answer hold if you measure it another reasonable way?

**As of 22 December 2026** (approvals and demolition approvals to September 2026):

| Result | Council areas |
|---|---|
| Ahead of the pace, however you measure it | 11 |
| Depends how you measure it | 21 |
| Behind the pace, however you measure it | 47 |

The live page has the current figures.

![The tracker's opening page, with the three results above a map of Victoria's council areas](docs/tracker.png)

## How it works

The tracker compares two official sources: the targets in Victoria's planning rules, and the Australian Bureau of Statistics (ABS) counts of homes approved in each council area.

Four things about that comparison are open to choice: when the clock starts, which approvals show the current pace, how the target is spread over the years, and whether demolitions come off. The tracker measures every council area with all 24 combinations and says which results never change. The [method](docs/method.md) was written and saved before any result was calculated.

## What it can't tell you

- An approval isn't a finished home, and a demolition approval isn't always used.
- The targets are planning targets, not yearly quotas. Councils don't build the homes, and permits can come from a private building surveyor. "Behind" describes the pace in an area, not a council's performance.
- The planning rules don't give a start year, so we test both 2023 and 2024.
- Small areas swing a lot. Any area needing fewer than 50 homes a year is marked.
- The ABS revises its figures, so a result close to the line can change.

## Get the data

Everything is in [`results/`](results) as CSV, and on the live page as an Excel workbook with working formulas.

| File | What's in it |
|---|---|
| `scorecard.csv` | One row per council: target, approvals, demolition approvals, label |
| `measures.csv` | All 24 results for every council |
| `approvals_monthly.csv` | Homes approved each month since July 2018 |
| `demolitions_quarterly.csv` | Homes approved for demolition each quarter since July 2023 |
| `choices.csv` | How many councils change sides when one choice changes |

The ABS downloads behind them are kept in [`data/raw/`](data/raw), one dated folder per release, so later revisions can be seen.

## Run it yourself

Python 3.12 or newer.

```
pip install -r requirements.txt
python fetch.py          # looks for new figures
python build.py          # works out the results
python workbook.py       # writes the Excel workbook
python test_build.py     # checks everything
python -m http.server --directory demo
```

A scheduled job does the same each month and publishes the page. If the figures don't add up to the ABS total for Victoria, or a target has changed, it stops and the last good version stays up.

The [guide](docs/guide.md) explains every step: what was done, what else was possible, and what went wrong.

## Related work

- [Delora](https://delora.ai/housing-targets) tracks all 79 Victorian councils against their targets, with suburb estimates and comparisons between similar councils.
- [Ontario Housing Targets](https://github.com/vyvjt/ontario-housing-targets) reports on 50 Ontario municipalities.
- [BC Housing Indicators](https://github.com/emmabranch/bc-housing-indicators) covers British Columbia, and tests whether its ratings hold under different cut-offs.
- [NSW Housing Targets](https://github.com/cjmuldoon/plotlay-nsw-housing-targets) compares ABS approvals with targets for 43 areas in New South Wales.

Other trackers show each area's pace. This one also shows which results change with the method.

## Sources and licence

Approvals, demolition approvals and boundaries are based on Australian Bureau of Statistics data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Targets are from the Victoria Planning Provisions, clause 16.01-1S. Full details are in [sources](docs/sources.md). Neither the ABS nor the Victorian Government has checked or endorsed this project.

The code is under the [MIT licence](LICENSE).

**To cite this:** Kinikar, V. (2026). *Victorian Housing Target Tracker*. https://kinikarvedant.github.io/vic-housing-targets/
