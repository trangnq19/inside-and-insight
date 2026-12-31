# Product datamart: from a payment ledger to "who is active, new or gone"

## Problem statement

The growth team needs to know how many people are active each month, how many are new, and how many have left. The company's payment ledger cannot answer these questions directly, because it records movements of money and not people over time. When analysts query the ledger anyway, they receive a number that looks normal but is often wrong, and nothing in the system warns them.

## Business context

The product is a payment service in a fintech company, and it includes accounts that several people can share. The growth team uses the monthly user numbers to decide who should receive a campaign and to judge whether the product is growing.

Before this datamart existed, each analyst wrote a separate query on the ledger and handled its special cases from memory. As a result, two reports could show two different numbers for the same metric. One report counted about 1% too many active users because it added groups that overlapped. In other queries, the number of new users was two to three times too high. The team therefore had to agree on the number before it could discuss the decision.

## Technical solution

The datamart solves this problem by placing a set of tested tables between the ledger and its readers. These tables correct each problem in the source once, and then turn the corrected transactions into one row per person per month. This makes the datamart the foundation of the whole system. [Analytics Space](../analytics-space/) and the [Semantic Layer](../semantic-layer/) read their numbers from it, and so do dashboards, chat reports and CRM segments. [Insight Hub](../insight-hub/) uses its segment names. They therefore all start from the same people and the same transactions.

The tables are organized in the [medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion), a common pattern in which data becomes more reliable at each level. Bronze holds the raw data, silver holds clean data, and gold holds data that is ready for a business question. The pattern fits this problem because it separates three jobs that every query used to do at once: correcting the source, applying the business rules, and preparing a table for its reader. Each correction is therefore written once, and when a number is wrong, the levels can be checked one after another to find where the mistake began. The page on [layers and grain](docs/01-layers-and-grain.md) compares this choice with a simpler design.

![Medallion layers with one person followed through them: raw keeps five ledger entries, core finds the person and removes the double row, derived gives each month a label, serving counts everyone by month](assets/layers.svg)

The lower half of the picture follows one person through the layers. In the ledger, this person appears in two different columns, and one payment of 800,000 is stored twice: once as a total and once more as its two parts. The core layer finds the person and removes the total. The derived layer then shows what the ledger alone cannot show, which is that the person left twice and came back twice. The serving layer finally counts all people together, so that a dashboard only has to read one row for each month.

The production model has 67 tables in 7 clusters, and one pipeline builds it every day. The [`model/`](model/) folder rebuilds the core of that model on synthetic data, so that anyone can run it on a laptop. The rest of this page uses the small version to explain what is wrong with the ledger, how the layers correct it, and how the tests protect the result.

## What is wrong with the ledger

The ledger does its own job well, which is to record payments. It becomes misleading only when someone uses it to count people. Six of its properties cause a wrong answer, and none of them causes an error message:

| Property of the ledger | What happens when you count people |
|---|---|
| A bank top-up stores the person in `bank_payer_id` and leaves `user_id` empty | These people disappear from the count |
| A split transfer is stored as one parent row and several child rows | The amount is counted twice |
| Until 1 March, a finished transaction kept the status `processing` | A filter on `success` finds nobody in January and February |
| Some rows contain the placeholder ID `'0'` instead of a real person | All of these rows become one fake user |
| The membership table shows only today's members | The size of an account in the past is calculated with the wrong people |
| One person can appear in several groups or months | Adding the groups or months gives a total that is too high |

Every analyst would have to know all six and remember them every time. For this reason, the model corrects them in one place. The [identity and traps](docs/02-identity-and-traps.md) page explains each of them.

## How the layers correct it

**The core layer (silver) makes every row correct.** It finds the right person for each type of transaction, removes the parent rows of split transfers, and replaces the placeholder ID with an empty value. The 7,769 rows of the ledger become 7,411 clean transactions, because 358 parent rows are removed.

This layer also decides what each transaction counts for. After a refund, the person did use the product, so the transaction counts as activity. The money came back, however, so it does not count as payment volume. Each transaction therefore carries two separate marks.

**The derived layer (gold) adds time.** It creates one row per person per month and compares each month with the month before. Every person then has one label for the month: `new`, `retained`, `resurrected` (back after a break) or `churned` (just left). The size of an account is calculated here too, from the people who made a transaction in that month, because the membership table cannot describe the past.

**The serving layer (gold) prepares tables for readers.** It only joins and counts, so a number on a dashboard always follows the rules set in the layers below it.

The small version corrects each problem exactly once. The production model does so in most places, but some queries there still handle the old `processing` status themselves.

## How we know the numbers are right

Because the ledger gives no warning when a number is wrong, the model has to check itself. A test is a query that looks for a mistake. If it finds one, the run stops. There are 12 tests, and they answer one question for each level:

| Level | Question | How it is answered | Example from the small version |
|---|---|---|---|
| Bronze (1 test) | Is the source sound? | A split payment is stored as one total and several parts. The parts must add up to the total, because the model later removes the total and keeps the parts | 430,000 + 370,000 = 800,000 |
| Silver (5 tests) | Did cleaning lose data? | The clean table is compared with the ledger. Rows, money and people must still be there, and nothing may appear twice | 7,769 rows in the ledger, minus 358 double rows, gives 7,411 clean rows |
| Gold (6 tests) | Is everyone counted exactly once? | Every active person must have exactly one label, and the total must equal a second count made in a different way | In June, 54 new + 237 retained + 208 resurrected = 499 active users |

A test is useful only if it fails when something is wrong. A second script therefore removes one correction at a time, for example the rule for the bank payer's ID, and confirms that a named test notices each of the five changes.

In production, the checks run again after every deployment and at the end of every month.

## What a direct query would have reported

The person in the picture above shows why the corrections matter. A direct query on the ledger looks for successful transactions with a `user_id`. It misses January, because the status was still `processing`, and it misses April, because the ID is in the other column. June is the first month it finds, so it reports a new user and a payment volume of 1,600,000. The model reports a person who has come back for the second time and a volume of 800,000.

The same difference appears in the totals. For January, the direct query finds 0 active users and the model finds 511. For June, the direct query finds 441 and the model finds 499.

## Results and limits

In production, the datamart replaced several habits that had caused the wrong numbers:

| Before | After |
|---|---|
| Each analyst handled the ledger in a separate query | The core tables handle it, and an independent count checks the result |
| "New user" was recalculated locally and was 2 to 3 times too high | One table defines it, and an automatic check blocks any recalculation |
| Overlapping groups were added, which gave about 1% too many active users | Each total is counted directly |
| One step that assigns a value to each user took over 30 minutes | The same step takes under 5 minutes, because it no longer sorts every row |

These results have a cost. When an old transaction is corrected late, every later label of that person can change, so the model is more expensive to build and to run again than a simple transaction table. A question about money that does not involve people should therefore still use the transaction table. The datamart is worth its cost when the question is about who came, who stayed and who left.

## Run it

```bash
pip install duckdb
python product-datamart/run.py
python product-datamart/mutation_check.py
```

The first command builds the model, runs the tests and prints the monthly KPIs next to the ledger query. The second removes five corrections, one at a time, and shows which test catches each one.

## Go deeper

| Document | Covers |
|---|---|
| [Layers and grain](docs/01-layers-and-grain.md) | The four layers, the seven production clusters, what every table must state |
| [Identity and traps](docs/02-identity-and-traps.md) | Each source problem: symptom, fix, test |
| [Conventions](docs/03-conventions.md) | Naming, query rules, retention, cost |
| [Pipeline](docs/04-pipeline.md) | Task order, late sources, incremental loads, backfill |
| [Schema changes](docs/05-schema-migration.md) | Renaming a partition column or a live table, recovering a dropped one |
| [Governance](docs/06-governance.md) | What a new table must answer, assertions, linting |
| [Semantic Layer](../semantic-layer/) | Metrics declared in YAML on top of these tables |

The code and data here are synthetic. Table counts and timings describe the real system.
