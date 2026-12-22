# How this tracker was built, step by step

This guide follows the build in the order it happened. For each step it says what we did, why, what else we could have done, and what actually came out, including the wrong turns. If you know basic Python and Excel you should be able to follow it and run everything yourself.

Words in *italics* are explained in the [glossary](#glossary) at the end.

**The question.** Each of Victoria's 79 councils has a housing target for 2051. Are enough new homes being approved to be on pace for it? And does the answer hold if you measure it a different, equally fair way?

## Step 1. Find the official targets

**What we did.** We found the full table of 79 targets in the law itself: clause 16.01-1S of the Victoria Planning Provisions, the state-wide rules that every council's planning scheme contains. `fetch.py` downloads the clause as a PDF, reads the two tables, and writes `data/targets.csv`.

**Why it matters.** Every result divides by a target. If one target is wrong, or is an old draft, that council's result is wrong and nobody would notice. Draft targets from June 2024 are still easy to find online, and they differ: Boroondara's draft was 67,000 and its final target is 65,500.

**What else we could have done.**

| Option | Good | Bad |
|---|---|---|
| Copy the table from the planning department's web page | Easy to read, and it is official | The page blocks scripts, so nothing could check it automatically |
| Use another tracker's table | Already typed up | Second-hand. A mistake there becomes our mistake, with no way to tell |
| **Read the clause from the planning scheme service** | It is the law, it carries a version number, and a script can read it again every month | It is a PDF, so the numbers have to be pulled out of text |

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
- **The start year isn't written down.** The clause gives no start date. The Housing Statement says 2.24 million homes by 2051 is "around 80,000 a year". Divide one by the other and you get 28 years, which means starting in 2023. But at least two council papers from 2024 worked with 27 years.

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

**Why the API, and not the spreadsheets?** The ABS also publishes spreadsheets, but the council ones hold yearly totals, and a person has to download them. The API gives months, and a script can ask for exactly the rows it needs. Copying numbers off a web page was never a serious option: it breaks when the page changes.

**Why keep every download?** The ABS revises its figures. If we only kept the latest copy, we could never show what changed. Each new release gets its own folder and old ones are never overwritten. Compressed, one release is about 80 KB, so this costs almost nothing.

**One dataset per year, and one council with two codes.** The ABS has a separate dataset for each financial year, because council boundaries can change on 1 July. We compared all nine lists of council codes. One thing changed: Moreland (25250) was renamed Merri-bek and became 24700 from 2023-24. The build joins the two. Without that, Merri-bek would seem to have approved nothing before July 2023.

**Check it yourself.** Run `python fetch.py`. If the ABS hasn't published anything new, it says so and saves nothing.

## Step 4. Find the homes that are knocked down

**What we did.** `fetch.py` also downloads the ABS files of demolition approvals: how many homes each council area had approved to be fully demolished, each quarter.

**Why it matters.** Knock down one house and build two townhouses, and approvals go up by two while the number of homes goes up by one. The state describes its target as extra homes, so counting both townhouses gives too much credit. The difference is large in some places. From July 2023 to September 2026, Whitehorse had 2,588 homes approved and 1,600 approved for demolition.

**What happened.** We nearly missed this. Asking the ABS API for council demolitions returned nothing, and our first plan said there was no net figure for councils. Then the ABS method page mentioned small-area demolition files, published as ZIP files beside each monthly issue. They cover every council.

Each file holds only two financial years, so we keep three: January 2026, June 2026 and the newest. Together they go back past July 2023.

A safety check stopped our first run. Merri-bek and Moreland are both listed in every quarter, with zeros under whichever code isn't in use. The build now adds the two together, and still stops if both ever have figures in the same quarter.

**What else we could have done.**

| Option | Good | Bad |
|---|---|---|
| Ignore demolitions and say so | Simple | Flatters councils where old houses are being replaced |
| Take one state-wide demolition rate off every council | Only needs one number | Wrong nearly everywhere. Whitehorse loses about six homes for every ten approved, Wyndham about one in sixty-five |
| **Use each council's own demolition approvals** | Measures the real difference between places | Quarterly, and an approval to demolish isn't always used |

**Check it yourself.** In every quarter, the council rows in the ABS file add up to its Victorian row. `python test_build.py` checks this.

## Step 5. Fix the method before looking at the answer

**What we did.** We wrote [method.md](method.md) and saved it in the project's history before any council's approvals were compared with its target. The first commit has the method and no results. You can check the order in the commit list.

**Why it matters.** There are many fair ways to do this sum. If you see the results first, it is easy to drift towards the method that tells the best story, even without meaning to.

**The four choices.** Start in 2023 or 2024. Use the last year, the last three years, or everything since the start. Spread the target evenly, or work out the catch-up pace from today. Count all approvals, or take off demolitions. That makes 24 combinations, and every council is measured with all of them.

**What else we could have done.**

| Option | Good | Bad |
|---|---|---|
| Pick one method and explain it | Shortest and easiest to read | The reader can't tell which results would change under another fair method |
| Give a statistical range | Familiar to analysts | The doubt here comes mostly from definitions, not from sampling, so the range would suggest something it doesn't measure |
| **Try every fair combination and count** | Anyone can follow "ahead in 24 of 24" | The 24 aren't independent, so 18 of 24 is not a 75% chance of anything |

**Why everything stops at a full quarter.** Demolitions come out by quarter. If approvals ran a month further than demolitions, the newest month would look better than it was. So results stop at the last quarter that has both, and newer months only appear in the charts.
