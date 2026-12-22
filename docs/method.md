# Method

First saved on 22 December 2026, in a commit with no results in it. If the method changes, the change and the reason are listed at the bottom.

## The question

In which Victorian council areas are enough homes being approved to be on pace for the 2051 housing target, and which of those answers hold when the measurement is done another reasonable way?

## What goes in

| Item | Source | Detail |
|---|---|---|
| Target | Victoria Planning Provisions, clause 16.01-1S (VC300, 16 April 2026) | One number for each of 79 councils, adding up to 2,239,700 |
| Approvals | ABS Building Approvals, council datasets | Homes approved each month: all types of dwelling, public and private, new buildings and conversions. Original figures, not seasonally adjusted |
| Demolition approvals | ABS Building Approvals, council demolition files | Homes approved to be fully demolished, each quarter |

Mitchell appears in both of the clause's tables and is counted once. Unincorporated areas have no target and are left out. Moreland and Merri-bek are the same council under two names.

## What "on pace" means

A council area is **ahead** when the homes approved there per year are at least the homes needed per year. Otherwise it is **behind**.

The target is a planning target. The clause asks councils to make sure their zones allow enough homes. It doesn't ask them to build homes, set a yearly quota or give any dates. The year 2051 comes from the state's 2023 Housing Statement. "Behind" describes the pace of approvals. It doesn't mean a council has broken a rule or done something wrong.

## Four choices, 24 ways to measure

The sources leave four choices open. Each option below is one a careful person could defend.

| Choice | Options |
|---|---|
| **When the clock starts** | July 2023, which gives 28 years. The state's 2023 Housing Statement says 2.24 million homes by 2051 is "around 80,000 a year", which works out to 28 years. The same page gives population growth "over the next 28 years". Or July 2024, which gives 27 years, the number Mornington Peninsula Shire used in August 2024 |
| **Which approvals show the current pace** | The last 12 months, the last 3 years, or everything since the clock started |
| **How the target is spread** | Evenly across the whole period. Or a catch-up pace: homes still needed, divided by the years left |
| **What counts** | All approvals. Or approvals minus demolition approvals, so a home that replaces a demolished one doesn't count as extra |

That makes 2 × 3 × 2 × 2 = 24 combinations. Every council is measured all 24 ways.

**The main measure**, used wherever one number is shown, is: clock starts July 2023, everything approved since then, target spread evenly, minus demolition approvals. The state describes the target as its share of the "extra" homes Victoria needs, and a home that replaces a demolished one isn't extra.

## The three labels

- **Ahead every way:** ahead in all 24.
- **Behind every way:** behind in all 24.
- **Depends how you measure:** anything else. The number of ways it is ahead is always shown.

## Rules for reading the numbers

- **Everything is measured to the end of the last full quarter** that has demolition figures. Newer months are shown in the charts but don't change a label. Labels can therefore change once a quarter.
- **Small targets are flagged.** If the even pace is under 50 homes a year, one apartment building can change the result. Even if nothing changed, a place averaging 50 a year would usually land somewhere between about 36 and 64, by chance alone (2 × √50 is about 14 either way). The actual counts are always shown beside the percentage.
- **No forecasts.** Nothing here predicts whether a target will be met.
- **No reasons.** The data shows how many homes were approved. It doesn't show why.

## What these numbers can't tell you

- An approval isn't a finished home. Some approved homes are never built, and those that are can take years.
- A demolition approval isn't a demolition. Some don't go ahead, and homes lost to fire or flood, or demolished without approval, aren't counted.
- The ABS revises its figures. It says revisions are generally confined to the last 12 to 18 months. For the 16 months from July 2024, the first figures published for the 79 councils added up to 74,215 homes. The same months now add up to 76,080. One council's month can move much further: Moonee Valley's October 2024 figure was first 46 and is now 333.
- Approvals minus demolition approvals isn't an official measure of new homes. The ABS works out real gains from homes finished minus homes removed, which it doesn't publish for councils. We call ours "net approvals". A demolition is usually approved some months before its replacement, so it only makes sense over long periods.
- The dates are our reading. The clause doesn't give a start or an end. We take 2051 to mean June 2051.
- The targets joined the planning rules in September 2025 (amendment VC283). Our clock starts in July 2023, so the results include about two years before councils had a final target in their planning schemes.
- A council can't control how many people apply to build. It doesn't issue every permit either: in Victoria a building permit can come from [a private building surveyor or the council's own](https://www.consumer.vic.gov.au/housing/building-and-renovating/plan-and-manage-your-building-project/plans-and-permits). "Ahead" and "behind" describe the area, not the council's performance.
- Homes approved before July 2023 aren't counted, even if they were finished later and add to the area's homes.
- A few homes are missed. The ABS council total we use covers residential buildings, so homes in mainly commercial buildings are left out. In 2025-26 that was 7 of Victoria's 55,803.

## Changes to this method

**22 December 2026, after the results were calculated.** The 24 ways, the labels and the rules are unchanged, and so is every result. We:

- changed "councils approving homes" to "homes approved in council areas", because private building surveyors issue permits too
- added four limits: homes approved before July 2023, homes in mainly commercial buildings, how far figures get revised, and what "net approvals" isn't
- noticed that four of the 24 ways repeat four others. When everything since the start is counted, the even pace and the catch-up pace always agree: if enough has been approved so far, the yearly need from now on is lower too. So there are 20 ways that can differ. The labels are the same whether you count 20 or 24
- spelled out details that someone repeating the sums would otherwise have to guess. A 3-year window is always the last 36 months, even with the July 2024 start, which is only 27 months back. In the catch-up pace, "homes still needed" uses the same count as the approvals, so it is net when demolition approvals come off and gross when they don't. With the July 2024 start, homes approved before then earn no credit. A tie counts as ahead. When two ABS demolition files cover the same quarter, the newer file is used
- corrected how we describe the dates. The clause names no year, so we now say where 2051 comes from, that we assume June 2051, and that the targets joined the planning rules in September 2025. The 27-year option is now credited to the one council paper we can point to
- stopped saying "however you measure it" about the results. The honest claim is "under all 24 methods"
- added an extra check. Monash Council's [August 2025 figures](https://www.monash.vic.gov.au/About-Us/News/Responses-to-Media-Questions/Media-Responses-2025/Media-response-Planning-approvals) work out to 26 years, not 27 or 28. We tested a July 2025 start as well and list the areas whose "ahead every way" or "behind every way" label wouldn't survive it, in `results/summary.json`. It doesn't change any label, because it was added after we had seen the results.
