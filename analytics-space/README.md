# Analytics Space: a pivot that reads answers instead of computing them

## Problem statement

Business growth teams often start without a precise question. They want to compare groups, change the view and look for a pattern, and they need to do this without writing code. The old self-service pivot allowed them to explore, but many of its numbers were estimates or wrong totals, and the screen did not say so. The problem was therefore to keep the same freedom while making sure that every number is real.

## Business context

Analytics Space is one of three data layers built on the [product datamart](../product-datamart/), and it is made for people who explore. A person who explores may look at dozens of views in one session, so each view must appear immediately and must not depend on writing the right question. This is the main difference from the [Semantic Layer](../semantic-layer/), which serves people who already know which number they need and ask Claude for it.

The teams work on three payment products. They use the pivot to compare months, payment methods and types of user, often while they are preparing a decision.

In the old version, only a few combinations of fields had a real query behind them. For all the others, the tool multiplied the monthly total by a fixed share, for example "wallet = 62% of users". On the main product, 9 of 13 fields were real, and on the other two products none were. The "Total" row had a different problem. It added people who appeared in several rows, so it was between 3.1 and 11.5 times too high, depending on the table. Nobody had noticed, because an estimated number looks exactly like a measured one.

## Technical solution

Analytics Space calculates the answers before anyone asks for them. Once a day, the data warehouse calculates every combination of up to three fields and saves the results in small files. When a user builds a pivot, the browser finds the matching combination and reads the stored result. If that combination was never calculated, the cell shows "no number" and explains the reason, so a user never receives an estimate.

![Architecture: datamart tables and a semantic catalog feed a daily cube generator with five gates; cube files are loaded by the app, where a lookup engine answers every pivot with an exact number or no number](assets/architecture.svg)

The [`engine/`](engine/) folder rebuilds this process on synthetic data. The following sections explain it in the order in which it happens: how the answers are calculated, why the totals need special care, how each file is checked, and what a user finally sees.

## How the answers are calculated in advance

The process starts with a [catalog](docs/01-semantic-layer.md), which lists the fields that people may use. For each table, the catalog says which fields can divide the data, such as month or payment method, and which fields can be measured, such as active users or amount. A column from the warehouse is added to this list only after the team has agreed on its meaning.

The build then uses this list to calculate the combinations. In the small version, the table has 24,746 transactions, and the catalog offers 6 fields that divide the data. Choosing up to 3 of them gives 42 combinations. A Python script writes these 42 combinations into one SQL query, and the `GROUPING SETS` clause lets the warehouse count all of them while reading the table only once. The result is a file of 786 rows and 42 KB. Such a file, which holds the finished answers for one table, is called a cube file. The [cube build](docs/02-cube-build.md) page shows the process with four transactions.

The limit of three fields keeps the files small. With 8 fields, all possible combinations would number 256, but combinations of up to 3 fields number only 93. Three fields are also enough for most pivots, which usually need rows, a header and one filter.

![Combinations to pre-compute: full cube grows as 2 to the n; capping the depth at 3 keeps 8 dimensions at 93](assets/k-cap.svg)

## Why the totals are calculated separately

Storing the combinations is not enough, because a total of people cannot be calculated from its parts. An amount of money can be added across months. A person who is active in two months, however, is still one person. In the synthetic data, the monthly active users add up to 8,152, but only 4,000 different people exist.

For this reason, the warehouse counts every total directly from the transactions, and the cube stores it as a separate combination. The browser then reads the total in the same way as any other cell and never adds people together.

The same reasoning explains one case that surprises users. When a filter says "is not failed", the pivot shows "no number" for active users. One person can have both a failed and a successful transaction, so subtracting the failed group from the total would also remove people who should stay. The [lookup engine](docs/03-lookup-engine.md) page lists all of these rules.

## How each file is checked

Users trust the stored numbers without seeing a query, so the numbers are checked before they are saved. The build compares each cube with separate queries on the original table. If one check fails, the new file is not saved and the file from the day before stays in use. A viewer may then see an older number, but not one that failed a check. The [pipeline and checks](docs/04-pipeline-and-gates.md) page lists the five checks and the mistakes they catch.

## An example: one pivot from start to finish

Suppose that a user wants to see active users by month and by payment rail, which is the wallet or the bank. The user drags **Month** to the rows, **Rail** to the header and **Active users** to the value area.

The result looks like one table, but the browser reads four stored combinations to fill it:

| Part of the table | Stored combination |
|---|---|
| One month and one rail | (month, rail) |
| Total of one month | (month) |
| Total of one rail | (rail) |
| Total of everything | () |

If the user then adds **User type** as a filter, the pivot needs three fields, so the answer is still available. If the user adds a fourth field, the pivot shows "no number: 4 dimensions, cube pre-computes up to 3". This message tells the user what to do next, because removing any one field brings the numbers back.

![Analytics space screen with a field panel, drop zones, an exact pivot with totals read from the cube, and a four-dimension pivot that shows no number and the reason](assets/workspace.svg)

## Results and limits

The estimates were removed first, even before the new files were ready. For some time, many cells therefore showed "no number", which was more honest than showing a number without a basis. Today, 8 of the 11 tables in the catalog are served from cubes, and 6 of them are also available by day. The page also loads less code than before, 138 KB instead of 4.4 MB, because each cube is loaded only when it is needed.

This design gives up some freedom in exchange for correct numbers, as the comparison with other tools shows:

| | Pivot on an exported file | BI tool with live queries | Analytics Space |
|---|---|---|---|
| When the user clicks | The tool calculates on the user's computer | The warehouse runs a query | The browser reads a stored result |
| Number of people | Wrong when a summary is added up | Correct | Correct, or "no number" |
| Personal data leaves the warehouse | Yes, when the file has detailed rows | No | No |
| Fields that can be combined | All fields in the file | All fields | Up to 3 at once |
| Age of the data | The day of the export | Live | The last daily build |

The [decisions](docs/05-decisions.md) page explains why this exchange was accepted. Four limits also remain in production:

- A full daily build reads about 112 GB, because it calculates the whole history again each time.
- Some builds still use fixed dates, so running them again does not always bring newer data.
- The cubes use an older definition of "active user" than the [Semantic Layer](../semantic-layer/) does, so the two data layers can still show different numbers for this metric.
- Users cannot choose how a value is calculated, for example sum or average. Only the small version offers this choice.

## Run it

```bash
pip install duckdb pyyaml
python analytics-space/run.py
python analytics-space/mutation_check.py
```

The first command writes the source tables, builds one cube per catalog table, runs the checks and eight lookup tests, and prints the pivots above. The second makes three common mistakes on purpose and shows that they are caught.

The folder [`examples/`](examples/) contains two smaller pieces: a minimal cube with its browser lookup in TypeScript, and the BigQuery queries of the fixed dashboard.

## Go deeper

| Document | Covers |
|---|---|
| [Field catalog](docs/01-semantic-layer.md) | The catalog, where each field may be dropped, depth per table |
| [Cube build](docs/02-cube-build.md) | From table to file, with a four-row example |
| [Lookup engine](docs/03-lookup-engine.md) | The five rules, totals, reasons for "no number" |
| [Pipeline and checks](docs/04-pipeline-and-gates.md) | Daily waves, the five checks, coverage |
| [Decisions](docs/05-decisions.md) | Cubes or live SQL, why AI does not compute the numbers, why depth 3 |
| [Fixed dashboard](docs/06-fixed-dashboard.md) | The related dashboard for daily questions: equal periods, one closing date, checks before a release |

The engine runs on synthetic data. Coverage, size and overlap figures describe the real system.
