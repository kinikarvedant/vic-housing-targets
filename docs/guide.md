# How this tracker was built, step by step

This guide follows the build in the order it happened. For each step it says what we did, why, what else we could have done, and what actually came out, including the wrong turns. If you know basic Python and Excel you should be able to follow it and run everything yourself.

Terms are explained in the [glossary](#glossary) at the end.

**The question.** Each of Victoria's 79 councils has a housing target for 2051. Are enough new homes being approved to be on pace for it? And does the answer hold if you measure it a different, equally fair way?

## Step 1. Find the official targets

**What we did.** We found the full table of 79 targets in the planning rules themselves: clause 16.01-1S of the Victoria Planning Provisions, the state-wide rules that every council's planning scheme contains. `fetch.py` downloads the clause as a PDF, reads the two tables, and writes `data/targets.csv`.

**Why it matters.** Every result divides by a target. If one target is wrong, or is an old draft, that council's result is wrong and nobody would notice. Draft targets were published for comment in 2024, and some changed a lot. Mornington Peninsula's draft was 31,000 and its final target is 24,000.

**What else we could have done.**

| Option | Good | Bad |
|---|---|---|
| Copy the table from the planning department's web page | Easy to read, and it is official | The page blocks scripts, so nothing could check it automatically |
| Use another tracker's table | Already typed up | Second-hand. A mistake there becomes our mistake, with no way to tell |
| **Read the clause from the planning scheme service** | It is the planning rule itself, it carries a version number, and a script can read it again every month | It is a PDF, so the numbers have to be pulled out of text |

**Why this one won.** The clause is what the targets legally are. It also solves a real problem. The state government changed after the November 2026 election, and targets set by the last government could change. The script reads the clause again on every run and stops if any number differs from ours. If the state published the table as open data, we would switch to that.

**What happened.**
- The service also has a structured data route, but it needs a login, so we left it alone and used the public PDF.
- Our first attempt to read the PDF kept the page layout, and columns slid into each other. Melton's numbers landed on the wrong row. Reading it as plain text fixed that.
- Mitchell is printed twice, once as a Melbourne growth area and once under Goulburn. Counted twice, the total is 66,000 too high. The script keeps the first and checks that both copies agree.
- Two area headings are followed by a stray dash. Our first version missed them and filed Ballarat under Barwon.
- The total came to **2,239,700**, which matches the state's published figure of 2.24 million. Where a council has a *greenfield* and an *established area* target, the two add up to its total every time.

**Check it yourself.** Open the clause at the address in `data/targets.csv` and compare any row. Then add up the `target` column in Excel: 2,239,700.

## Step 2. Work out what a target means

**What we did.** We read the clause, the state's 2023 Housing Statement and several council papers to answer three questions: what is being counted, from when, and is it a quota?

**Why it matters.** "Homes by 2051" sounds clear until you try to divide it into years.

**What we found.**
- **It is about planning, not building.** The clause tells councils to "accommodate housing targets" by making sure their zones allow enough homes. Councils don't build homes or decide when a builder starts. So being behind the pace isn't a council breaking a rule, and this project never says it is.
- **The clause gives no dates.** It doesn't mention a start, and it doesn't mention 2051 either. That year comes from the state's Housing Statement of September 2023, which says 2.24 million homes by 2051 is "around 80,000 a year". Divide one by the other and you get 28 years. The same page gives population growth "over the next 28 years". So the count starts in 2023. But Mornington Peninsula Shire's August 2024 paper used 27 years. We also assume the targets end in June 2051.
- **The targets are newer than the clock.** They joined the planning rules in September 2025. Counting from July 2023 follows the state's own sums, but it includes about two years before councils had a final target. The page says so.

**What else we could have done.** Pick 28 years and not mention it. Most readers would never ask. But a different start year changes every council's pace, so hiding the choice would hide some of the uncertainty.

**Why we didn't.** We use 28 years as the main reading, because it comes from the state's own numbers, and we test 27 years as well. That idea, testing the other fair choices instead of defending one, became the centre of the project.

**Check it yourself.** 2,239,700 ÷ 80,000 = 28.0.

## Step 3. Get the approvals

**What we did.** `fetch.py` asks the Australian Bureau of Statistics (ABS) *API* for the number of homes approved each month in every Victorian council, from July 2018. It saves the replies untouched in a dated folder in `data/raw/`.

**Why approvals?** We needed something current, official, monthly, and available for all 79 councils.

| Measure | Good | Bad |
|---|---|---|
| **Approvals** | Monthly, every council, a few weeks old | An approval isn't a finished home, and some are never built |
| Completions | Counts real homes | The ABS publishes them for states, not councils |
| Population growth | Easy to find | Measures people, not homes, and comes out once a year |

**Why the API, and not the spreadsheets?** The ABS also publishes council figures as files to download. The API lets a script ask for exactly the rows it needs, month by month, and every year arrives in the same layout. Copying numbers off a web page was never a serious option: it breaks when the page changes.

**Why keep every download?** The ABS revises its figures. If we only kept the latest copy, we could never show what changed. Each new release gets its own folder and old ones are never overwritten. Compressed, one release is under 100 KB, so this costs almost nothing.

**One dataset per year, and one council with two codes.** The ABS has a separate dataset for each financial year, because council boundaries can change on 1 July. We compared all nine lists of council codes. One thing changed: Moreland (25250) was renamed Merri-bek and became 24700 from 2023-24. The build joins the two. Without that, Merri-bek would seem to have approved nothing before July 2023.

**Check it yourself.** Run `python fetch.py`. If the ABS hasn't published anything new, it says so and saves nothing.

## Step 4. Find the homes that are knocked down

**What we did.** `fetch.py` also downloads the ABS files of demolition approvals: how many homes each council area had approved to be fully demolished, each quarter.

**Why it matters.** Knock down one house and build two townhouses, and approvals go up by two while the number of homes goes up by one. The state describes its target as extra homes, so counting both townhouses gives too much credit. The difference is large in some places. From July 2023 to September 2026, Whitehorse had 2,588 homes approved and 1,600 approved for demolition.

**What happened.** We nearly missed this. Asking the ABS API for council demolitions returned nothing, and our first plan said there was no net figure for councils. Then the ABS method page mentioned small-area demolition files, published as ZIP files beside each monthly issue. They cover every council.

No single file covers the whole period with the latest figures. The January 2026 file goes back to July 2022, and the later ones hold two financial years each. So we keep three: January 2026, June 2026 and the newest. Where two files cover the same quarter, the newer one is used. Quarters are written like `2023-3`, which means July to September 2023.

A safety check stopped our first run. Merri-bek and Moreland are both listed in every quarter, with zeros under whichever code isn't in use. The build now adds the two together, and still stops if both ever have figures in the same quarter.

**What else we could have done.**

| Option | Good | Bad |
|---|---|---|
| Ignore demolitions and say so | Simple | Flatters councils where old houses are being replaced |
| Take one state-wide demolition rate off every council | Only needs one number | Wrong nearly everywhere. Whitehorse loses about six homes for every ten approved, Wyndham about one in sixty-five |
| **Use each council's own demolition approvals** | Measures the real difference between places | Quarterly, and an approval to demolish isn't always used |

**Check it yourself.** In every quarter, the council rows in the ABS file add up to its Victorian row. `python test_build.py` checks this.

## Step 5. Fix the method before looking at the answer

**What we did.** We saved [method.md](method.md) in the project's history first. The first commit has the method and no results, and you can check that in the commit list. That shows the order things were saved in. It can't prove more than that, so every later change to the method is listed at the bottom of the file.

**Why it matters.** There are many fair ways to do this sum. If you see the results first, it is easy to drift towards the method that tells the best story, even without meaning to.

**The four choices.** Start in 2023 or 2024. Use the last year, the last three years, or everything since the start. Spread the target evenly, or work out the catch-up pace from today. Count all approvals, or take off demolitions. That makes 24 combinations, and every council is measured with all of them.

**What else we could have done.**

| Option | Good | Bad |
|---|---|---|
| Pick one method and explain it | Shortest and easiest to read | The reader can't tell which results would change under another fair method |
| Give a statistical range | Familiar to analysts | The doubt here comes mostly from definitions, not from sampling, so the range would suggest something it doesn't measure |
| **Try every fair combination and count** | Anyone can follow "ahead in 24 of 24" | The 24 aren't independent, so 18 of 24 is not a 75% chance of anything |

**Why everything stops at a full quarter.** Demolitions come out by quarter. If approvals ran a month further than demolitions, the newest month would look better than it was. So results stop at the last quarter that has both, and newer months only appear in the charts.

## Step 6. Join everything, and stop if it doesn't add up

**What we did.** `load.py` reads the saved files and checks them. `build.py` does the sums and writes the results as CSV files in `results/`. `test_build.py` tests both.

**Why it matters.** This runs every month with nobody watching. A half-finished download would still produce a map, and the map would look fine. So the build stops, and the last good version stays online, if any of these happen:

- there aren't exactly 79 councils, or a council has a missing or repeated month
- the council rows, plus the few areas outside any council, don't add up to the ABS figure for Victoria, in any month or quarter
- the targets don't add up to 2,239,700, or `fetch.py` finds that one has changed
- there are fewer months than last time

**One council by hand.** Warrnambool's target is 7,200 homes.

1. Over 28 years, that is 7,200 ÷ 28 = 257.1 homes a year.
2. From July 2023 to September 2026 is 39 months, or 3.25 years. So 257.1 × 3.25 = 836 homes were needed by then.
3. In that time 890 homes were approved, and 57 were approved for demolition. 890 − 57 = 833.
4. 833 is three short of 836. On the main measure Warrnambool is **behind**, at 99.7% of the pace.
5. Leave demolitions in and it is 890 against 836: **ahead**, at 106.5%.

So the answer depends on how you measure. Across all 24 ways, Warrnambool is ahead in 20. A tracker with one method would have to call it ahead or behind, and either would be misleading.

**What else we could have done.** We could have used a database. It would help with millions of rows or many people writing at once. We have about 9,000 rows and one writer. Plain CSV files open in Excel, and the project's history shows exactly which numbers changed each month. If this grew to every council in Australia with daily updates, a database would start to earn its place.

**What happened.** The tests use a made-up council with round figures, so the right answers can be worked out on paper. They also break the real data on purpose, one way at a time, and check that the build stops every time.

**Check it yourself.** Run `python build.py`, then `python test_build.py`. To redo the Warrnambool sum, filter `results/approvals_monthly.csv` and `results/demolitions_quarterly.csv`.

## Step 7. Read the results

These are the results on 22 December 2026, measured to September 2026. The [live page](https://kinikarvedant.github.io/vic-housing-targets/) has the current ones.

| Label | Councils |
|---|---|
| Ahead every way (all 24) | 11 |
| Depends how you measure | 21 |
| Behind every way (all 24) | 47 |

**What we learned.**

- **For 58 of the 79, all 24 methods agree.** That doesn't mean every method anyone could think of would agree. See the extra check below.
- **Four of the 11 ahead have small targets:** Ararat, Buloke, Loddon and Yarriambiack. Loddon is one home ahead, with 65 against 64 needed. One building could change that.
- **For the other 21, it decides the answer.** Anyone who quotes a single figure for one of these should say how it was worked out.
- **The time window matters most.** Swap "everything since July 2023" for "the last 12 months" and 12 councils change sides: nine to ahead and three to behind.
- **Demolitions matter next.** Leave them in and seven more councils look ahead.
- **Across Victoria,** 178,682 homes were approved and 24,232 were approved for demolition. The net 154,450 is 59% of the even pace.

**What surprised us.** The catch-up pace changed nothing on its own. It turns out it can't. If an area is ahead so far, less is left to do, so the yearly need drops. If it is behind, the need rises. Either way it stays on the same side, as long as you count everything since the start. That means four of our 24 ways repeat four others. We kept the 24, because the method was already fixed, and wrote the overlap down in [method.md](method.md). No label changes if you count only the 20 that can differ.

**A mistake we caught late.** Our first draft asked which *councils were approving* enough homes. That is wrong. In Victoria a building permit can come from a private building surveyor, not only the council. We changed the wording everywhere to homes approved *in* a council area.

**An extra check.** After the results were in, we found that Monash Council's own figures work out to 26 years, not 27 or 28. We tested a July 2025 start too. It would change one label: Hume would move out of "ahead every way". We report that, but didn't add it to the 24, because choosing methods after seeing the results is what step 5 was meant to prevent.

**What the numbers don't say.** All four of the metropolitan councils that are ahead every way are growth areas on the edge of Melbourne. It is tempting to explain that. The data doesn't, so we don't.

## Step 8. Build the page

**What we did.** The site is one HTML file, `demo/index.html`. It reads two data files: the results, and the map shapes.

**What else we could have done.**

| Option | Good | Bad |
|---|---|---|
| A server with a database behind it | Can answer any question a visitor types | Has to be kept running, patched and paid for. Nothing here needs it |
| A framework such as React | Tidier for a big app with many screens | Adds a build step and hundreds of packages to keep up to date, for one page |
| **One static page** | Free to host, quick to load, and very little can break | Everything has to be worked out in advance, which it is |

**Choosing the charts.**
- **The map** is coloured by the three labels, not by percentage. A percentage scale would make 99% and 101% look the same, and that difference is the whole question.
- **Blue and ochre, not green and red.** Red and green suggest pass and fail, and many people can't tell them apart. Shapes and stripes carry the same meaning, so colour is never the only clue.
- **No map library.** The page needs 79 clickable shapes, not streets and zooming. We drew them as plain vector shapes from the ABS's own simplified boundaries.
- **Monthly bars** show houses and other homes. The ABS doesn't split the "other" group any further for councils.
- **The table holds everything the map does,** so nobody needs to use the map.

**What happened.** Testing at phone width showed the page nearly twice as wide as the screen. Hidden labels for screen readers were sticking out past a scrolling table. We also found "100%" printed beside a "behind" marker, because 99.6% had been rounded up. The page now shows one decimal place when that happens.

**Check it yourself.** Run `python -m http.server --directory demo` and open http://localhost:8000. Try `?council=casey` on the end, and then `?council=nowhere`.

## Step 9. Build the Excel workbook

**What we did.** `workbook.py` writes a workbook where you pick a council, change the method, and watch the answer change. The sums are ordinary Excel formulas you can click on.

**Why a workbook as well.** Many planners and reporters work in Excel and want to check a number, not trust a web page.

**What else we could have done.** Export the results as plain values. That is easier, but then the workbook only repeats the answer and you can't see how it was reached.

**What happened.** We planned to use a Python library called openpyxl. It saves formulas without their answers. Excel shows downloaded files in a protected mode that doesn't calculate, so every cell would have looked empty until the reader clicked Enable Editing. We switched to XlsxWriter, which saves the answer next to the formula.

**How it was checked.** We opened it in Excel and recalculated all 763 formulas. There were no errors, and every answer matched the saved one. Then we picked five councils in the lookup (Whitehorse, Wyndham, Greater Geelong, Buloke and Queenscliffe). Each gave the same figures as the site.

## Step 10. Update it every month

**What we did.** A scheduled job on GitHub (`.github/workflows/refresh.yml`) looks for new figures every day from the 8th to the 22nd of the month. If it finds any, it rebuilds everything, runs every test, saves the new data and publishes the page. If it doesn't, nothing is saved. Either way it publishes the page again, so a failed upload fixes itself the next day.

**Why those dates.** The ABS publishes council figures about a week after its main monthly release. For the next five issues that is 18 January, 10 February, 9 March, 12 April and 11 May 2027.

**What else we could have done.**

| Option | Good | Bad |
|---|---|---|
| Run it by hand | Someone looks at the figures each time | It gets forgotten, and the page quietly goes out of date |
| A scheduled job on our own server | Full control | If the server is off, nothing updates, and nobody else can see why |
| **GitHub Actions and GitHub Pages** | Free for public projects, and the log of every run is public (GitHub asks you to sign in to read it) | Depends on GitHub |

**What happened.** We ran the job by hand on 22 December 2026. It found nothing new, ran every test, saved nothing and published the page again, which is what it should do. A month with new figures hasn't come yet. So we rehearsed one in a separate copy: we took October out of the saved data and ran the same steps. They saved a new dated folder beside the old one, rebuilt everything and passed every test. The first real one is due in January 2027.

**What could still go wrong.** The [ABS says](https://www.abs.gov.au/statistics/industry/building-and-construction/building-approvals-australia) it will move to 2026 council boundaries with its January 2027 issue, which comes out in March 2027. Until then it is still using the 2025 ones. If a council code changes, the build will stop and somebody will have to look. That is on purpose.

## Step 11. Work it all out a second time

**What we did.** Everything was recalculated separately from the source data. A second set of scripts was written from `docs/method.md` and `docs/sources.md` alone, without using the first code or its results. The new scripts downloaded the targets, approvals and demolition approvals again and measured all 79 councils, and the state total, in all 24 ways.

**Why it matters.** Tests catch the mistakes you thought of. A second build from the written method also catches a method that is written down badly, and code that doesn't do what the method says.

**What else we could have done.** Check a few councils on a calculator. We did that too (step 6), but it can miss a problem that only affects one unusual council.

**What happened.** All 1,920 results matched, and so did all 79 targets. The second build did have to guess in four places where the method wasn't clear, such as what a 3-year window means when the clock started 27 months ago. Those details are now in [method.md](method.md), under "Changes to this method".

We also compared our figures with Delora, another tracker. All 79 targets match. Approvals over the last 12 months match for 73 councils and differ by one or two homes for the other six. We found the reason: Delora's figures match the ABS total that includes homes in mainly commercial buildings, and ours covers residential buildings only.

**Check it yourself.** Pick a council and do the Warrnambool sum from step 6 with its numbers.

## Step 12. Build the Power BI report

**What we did.** We made a three-page report from the published CSV files: an overview, one council up close, and the method and sources. You choose how to measure, and the table and chart follow. It's on the [live page](https://kinikarvedant.github.io/vic-housing-targets/#data) as a `.pbix` file, and in [`powerbi/`](../powerbi) as text files, so every change to it can be seen.

![The report's page for one council, showing Casey's target, monthly approvals and all 24 results](power-bi-council.png)

**Why Power BI as well.** Many analysts work in it, and it lets them join these figures to their own.

**How the data is set up.** It's a star schema: small tables that describe things, joined to long tables that count things. `Councils` and `Date` describe. `Approvals` (7,900 rows) and `Demolitions` (1,027 rows) count. A fifth table, `Methods`, has one row for each of the 24 methods and isn't joined to anything. It only tells the sums which method you picked.

**What else we could have done.**

| Choice | What we picked | The other way, and why not |
|---|---|---|
| Shape of the data | A star schema | One wide table. It's quicker to set up, but each council's target would repeat on every monthly row, and adding up the column would give the wrong answer |
| Where the sums happen | 30 measures, written in DAX and worked out when you look at them | Calculated columns. They are worked out once, when the data loads, so they can't follow the method you pick |
| Where the 24 results come from | Worked out again inside the report | Load the finished `measures.csv`. That's easier, but you couldn't open a result and see how it was reached |
| How the data gets in | Import, which keeps a copy inside the file | A live connection. Power BI doesn't offer one for CSV files on a website. Import also means the file works offline |
| How people get it | A file to download | Publish it to the web from Power BI. That needs a work or school account, and the live page already does that job |

**What happened.**

- **The pickers didn't work at first.** When the mouse is over a table, Power BI shows a small toolbar above it. Ours covered the pickers and took the clicks. It looked fine in a picture, and only showed up when we clicked. We moved the pickers further away, on two pages.
- **Some text was cut off.** Card labels, the last row of a grid and one bar's label didn't fit, so we changed the sizes and tried again.
- **Numbers follow your computer.** Melton's target of 109,000 shows as 1,09,000 on a computer set to India. The value is the same.
- **It asks how to sign in.** The first time you press Refresh, Power BI may ask how to connect to the website. Choose Anonymous, because the files are public.

**How it was checked.** We opened the saved file, refreshed it from the live page, and compared it with `results/`. All 1,920 results matched, and so did all 79 council rows, all 100 months and the state totals. We also changed the method and the council by hand and checked what appeared.

**What it doesn't do.** The file doesn't update itself. The monthly job updates the CSV files, and the report picks them up when somebody presses Refresh.

**Check it yourself.** On the second page, choose Warrnambool. The share of an even pace should match your sum from step 6.

## What was left out, and why

- **Finished homes.** The ABS doesn't publish current figures for councils.
- **State building permit records.** Victoria's building regulator publishes permit files that may show finished homes. Its site refuses automated downloads, so we left them.
- **Townhouses and apartments separately.** The council figures only split houses from everything else.
- **Suburb figures.** The targets are for councils. Splitting them by suburb would mean guessing.
- **Forecasts and league tables of the "worst" councils.** The data can't support the first, and the second would treat a planning target as a score.
- **Reasons.** Land prices, interest rates, zoning and builders all matter. Approval counts can't separate them.

## Glossary

- **ABS:** the Australian Bureau of Statistics, the national statistics agency.
- **API:** a web address a program can ask for data, and get back rows instead of a page.
- **Approval (building approval):** permission to start building. In Victoria this is usually a building permit. It comes after any planning permit.
- **Catch-up pace:** homes still needed, divided by the years left.
- **Commit:** a saved step in the project's history, with a date and a note.
- **CSV:** a plain text table that any spreadsheet can open.
- **Established area:** a part of the city that is already built up.
- **DAX:** the formula language in Power BI.
- **Even pace:** the whole target divided by the whole number of years.
- **Greenfield:** land on the edge of a city or town that hasn't been built on.
- **Measure (in Power BI):** a sum that is worked out when you look at it, for whatever you have picked.
- **Net approvals:** homes approved minus homes approved for demolition. This is our name for it, not an official measure.
- **Planning scheme:** the rule book for how land in a council area can be used and built on. Its zones and overlays are maps that say what is allowed where.
- **Star schema:** a way to set out data, with small tables that describe things joined to long tables that count things.
- **Static site:** a page made of finished files, with no program running behind it.
- **Unincorporated area:** land that no council looks after, such as an alpine resort.
