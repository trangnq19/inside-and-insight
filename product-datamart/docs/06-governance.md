# 6. Governance

Governance here means the small set of rules that a table must follow before and after it is released. The rules begin with a written description, continue with tests, and end with an automatic check of every SQL file.

## What a new table must explain

A new table or metric is not given to engineering until its description answers eight questions. They prevent the most common discussion after a release, which is about what the number was supposed to mean.

1. Which business question does it answer, and which questions does it not answer?
2. What is one row, and how many rows are expected for each key?
3. Which column identifies the person, and what happens when it is empty?
4. Which sources does it read?
5. Which filters are applied by default? Each one is written down, including status, transaction types and scope.
6. How is it partitioned, how long is it kept, and how far back does the source go?
7. Which period is loaded again, and does this change numbers that have already been reported?
8. Which tests must it pass?

## How a table is tested

Every table has at least two tests. One compares it with something outside the table, and the other checks it from the inside:

| Kind | Example |
|---|---|
| External | The table's total matches an independent, locked source for the same period, within a stated tolerance |
| Internal | Grain holds (`COUNT(*) = COUNT(DISTINCT key)`), or no orphan rows after a join |

The tests run after every deployment and at the end of every month. When one fails, the cause is looked for in a fixed order: first a column that changed its meaning, then a season or a campaign, and finally a mistake in the test itself. Only after that is the data called wrong.

## How the documentation stays correct

Documentation written by hand becomes outdated. The description of the tables is therefore created from the SQL that builds them. A small command-line tool searches it and answers questions such as "Which tables have this column?" in less than a second.

## What is checked before a deployment

A program reads every SQL file before it is released. Some problems block the file, and others only produce a warning:

| Blocks | Warns |
|---|---|
| Syntax errors · unknown columns · reading a column under access policy (it fails the whole query) · reading a deprecated table · a `CREATE` without expiry · a large table without a partition filter | A large table read twice · a join without an equality · `CAST` on a join key · `ROW_NUMBER()` over a large table · many `COUNT(DISTINCT)` in one query |

The checking program has tests of its own. They are a folder of SQL files that repeat past mistakes, and each of these files must still be rejected.

## What a result table may contain

Result tables stay close to the data. They contain counts, sums and simple ratios with the two numbers behind them, divided by period and group. Scores, rankings and labels such as "good" or "bad" belong in the written analysis. Readers can then see the pattern first and judge the conclusion for themselves.
