# 6. Fixed dashboard

Analytics Space answers questions that nobody planned. Some questions, however, are asked every day, for example how the current month compares with the last one. For these, the team has a fixed dashboard. It is a separate product, but it follows the same principle: the numbers are calculated once a day and stored, and the page only reads them.

This page explains how the dashboard is built, as a series of problems. Each section starts with a simpler solution, shows why it fails, and describes what was added.

| | |
|---|---|
| **Input** | Tables about transactions, events and lifecycle |
| **Processing** | About 30 separate queries, which group the data by user and month before they count |
| **Output** | Data files with one value for each metric, month, period and filter, and the latest date of every source |

## 1. Why the page does not run queries

The simplest dashboard runs a query when somebody opens it. This would require every viewer to have access to the warehouse, and every visit would read tens of gigabytes. In addition, each analyst would write a separate query and receive a separate number.

The job therefore runs the queries once each morning and saves the results as files. Each number is calculated in one place, so everyone sees the same one. This solution creates a new question, because the job must know in advance which filters people will use.

## 2. Every filter is calculated in advance

The dashboard has a limited number of filters: the period, the month, the account size and a program. The job calculates every combination of them, and the page shows the one that matches the selected filters. With a few hundred values for each metric, the files stay at a few megabytes. Questions outside these filters belong in the [pivot](../README.md), where users choose the fields themselves.

## 3. Months are compared for the same number of days

On the 16th, the current month has 16 days of data and the last month has 30. A direct comparison is misleading:

> Example (synthetic): the current month has 1.20M users up to the 16th, and the last month had 1.60M in total. This looks like a fall of 25%. Up to the 16th, however, the last month had only 1.15M users, so the correct result is a growth of 4%.

Every month is therefore cut at the same day. The job calculates five periods for each month:

| Window | Days | Available for the current month |
|---|---|---|
| D1–7 | 1–7 | from day 7 |
| D1–14 | 1–14 | from day 14 |
| D1–21 | 1–21 | from day 21 |
| MTD | 1 → cutoff | always |
| Full month | whole month | only once the month has closed |

If the current month has not reached the end of a period, the dashboard shows it as unavailable and does not show a partial number.

The five periods do not need five separate counts. A user is active in the first N days exactly when the user's first active day is on or before day N. The job therefore finds the first active day of each user and month once, and simple conditions then give all five numbers:

| Step | Rows for one user active on 3, 9 and 18 June |
|---|---|
| Transactions | 3 rows |
| Grouped by user and month | 1 row, `first_active_day = 3` |
| Counted in | D1–7, D1–14, D1–21, MTD and full month, once each |

A user whose first active day is the 9th is counted from the second period onward. The query is in [`comparable_windows.sql`](../examples/sql/comparable_windows.sql).

## 4. The whole dashboard uses one closing date

The source tables arrive at different times. If each chart used the latest date of its own table, one page could show the 17th and another the 16th, and the two would not match. The dashboard therefore uses the date that every source has reached:

```text
cutoff = MIN(latest date of each source table)
```

The latest date of each table is also saved. A late table is then visible and does not shorten the period without explanation.

## 5. Each chart says what it counts

One user can belong to several groups in the same month, for example through several accounts. Two ways of counting are correct, and they give different totals:

| Unit | Use when |
|---|---|
| Distinct users | The question is "how many people" |
| One bucket per user per month | Buckets must add up to the total, for example in a stacked chart |

For the second way, each user is assigned to the group of the first qualifying transaction in the month. The groups then do not overlap and add up to the total. The total itself is still calculated separately.

The assignment uses `ARRAY_AGG(... ORDER BY ... LIMIT 1)`. The more common `ROW_NUMBER()` sorts every row of the table, while this function keeps only one value for each group. In production, the change reduced one step from more than half an hour to less than five minutes. The query is in [`first_touch.sql`](../examples/sql/first_touch.sql).

## 6. Account size comes from behavior

An account may have five invited members although only two of them made a transaction this month. Such an account behaves like an account of two people. The size is therefore counted from the members who made a transaction in the month and not from the invitations.

## 7. Any range of dates uses an approximate count

Viewers also want to know how many people were active between any two dates. The daily numbers cannot be added, because the same person may be active on several days. Calculating every possible pair of dates in advance would create too many combinations.

The job therefore stores a HyperLogLog **sketch** for each day. A sketch is a small summary from which the number of different people can be estimated, and several sketches can be combined into one. The error is well below 1%, and the dashboard marks these numbers as approximate. The query is in [`hll_any_range.sql`](../examples/sql/hll_any_range.sql).

## 8. The results are checked before a release

A dashboard can fail in a way that nobody notices: it opens normally and shows a wrong or outdated number. Every release therefore has to pass five layers of checks:

| Layer | Checks | Failure it guards against |
|---|---|---|
| Infrastructure | Generators finished; every expected data file exists and parses; file sizes within a band of yesterday's | A partial or empty data file that the app would render as zeros |
| Data | Latest date per source table; data older than 3 days warns, older than 7 fails; no window ends after the cutoff | A source table that stopped updating while the dashboard kept presenting its last month as current |
| Definitions | Totals match anchor numbers from an independent query; children add up to parents for additive measures | A definition changed in one place but not in the official report |
| Code | A SQL linter with regression tests runs on every generator | A known mistake, such as a missing partition filter or a recalculated "new user" |
| Live | After deploy, the live site serves the new build and the numbers in it match the files | A deploy that reports success while viewers still get the previous build |

If a check fails, the release stops and the dashboard keeps the numbers from the day before:

![Deploy flow: generators, data files, quality gate, build, deploy; a failed gate keeps the previous build](../assets/deploy.svg)

The data and the code are released together. A given version always shows the same numbers, and if a release has to be undone, its numbers are undone as well.

## 9. The number files are protected

The numbers are delivered as files, and a normal web host would give them to anyone who knows the address. The files are therefore separate from the page, and the session is checked before each file is delivered. The check verifies the signature and the expiry of the token, because the presence of a cookie alone proves nothing.

## What it replaced

| Before | After |
|---|---|
| Numbers were copied by hand from sheets and separate queries | A scheduled job creates them, although a few blocks are still filled in by hand |
| Half of the current month was compared with the whole of the last month | Every month is cut at the same day |
| Nobody noticed when a source stopped updating | A failed check stops the release |
