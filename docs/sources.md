# Sources

Every source below was read on 22 December 2026 unless it says otherwise.

## Used in the results

| What | Source | Licence |
|---|---|---|
| Housing targets, all 79 councils | [Victoria Planning Provisions, clause 16.01-1S](https://api.app.planning.vic.gov.au/planning/v2/generate/vpp/ordinanceNumber/16.01), Tables 1 and 2, version VC300, 16 April 2026. The clause is state-wide, so every council's planning scheme prints the same tables | We found no open licence for the clause. The 79 numbers are given here as facts, with their source. The clause's text and layout aren't copied |
| Homes approved, monthly, from July 2018 | Australian Bureau of Statistics (ABS), Building Approvals by Local Government Area, datasets `BA_LGA2018` to `BA_LGA2026`, from the [ABS Data API](https://data.api.abs.gov.au/rest/dataflow/ABS) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Homes approved for demolition, quarterly, from July 2023 | ABS, [Building Approvals, Australia](https://www.abs.gov.au/statistics/industry/building-and-construction/building-approvals-australia), small area demolition files from the January 2026, June 2026 and newest issues | CC BY 4.0 |
| Council boundaries for the map | ABS, [ASGS Edition 3 local government areas, 2025](https://geo.abs.gov.au/arcgis/rest/services/ASGS2025/LGA/MapServer), simplified and redrawn | CC BY 4.0 |

Based on Australian Bureau of Statistics data. We joined, summed and compared the figures. The ABS hasn't checked or endorsed this work.

## Used to work out what a target means

| Question | Source | What it says |
|---|---|---|
| Built homes or planning capacity? | Clause 16.01-1S | Councils plan for the targets by making sure zones and overlays leave enough "realisable development capacity" |
| | [Victoria's progress report on the National Planning Reform Blueprint](https://treasury.gov.au/sites/default/files/2026-06/p2026-772102-vic-progress-report-september-2025.pdf), September 2025 | Calls them "housing capacity targets", each council's share of "the extra 2.24 million homes" |
| From when? | [Victoria's Housing Statement](https://vic.gov.au/sites/default/files/2023-09/DTP0424_Housing_Statement_v6_FA_WEB.pdf), September 2023, page 7 | 2.24 million homes by 2051 is "around 80,000 a year", which gives 28 years. The same page gives population growth "over the next 28 years" |
| | Mornington Peninsula Shire, submission on the draft targets, August 2024 | Divides its draft target by 27 years |
| In force since when? | The same progress report, page 4 | The targets joined the planning rules in September 2025 (amendment VC283) |

## Used for the notes on accuracy

| Statement | Where it comes from |
|---|---|
| First published figures for July 2024 to October 2025 added up to 74,215 homes, against 76,080 now | The council file in each of those 16 monthly ABS issues, added over the 79 councils, against the figures in `results/approvals_monthly.csv` |
| 7 of Victoria's 55,803 homes approved in 2025-26 were in mainly commercial buildings | ABS Data API, dataset `BA_LGA2025`: building type `TOT` (all buildings) minus `100` (residential buildings) |

## Not settled

- **The dates.** The clause gives no years. 2051 comes from the Housing Statement, and we assume June 2051. No official document we found states a start year, which is why both 2023 and 2024 are tested.
- **The new state government's plans.** Victoria's government changed after the November 2026 election. On 22 December 2026 we found no statement about keeping, changing or dropping the council targets, and the clause still listed all of them. The monthly update reads the clause again and stops if a target has changed.
