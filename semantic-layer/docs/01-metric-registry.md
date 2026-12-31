# 1. Metric registry

The metric registry is the list of all agreed metrics. It exists because a formula that is written in many places slowly becomes many formulas. In the registry, each metric is written once, and Claude and the growth team's sheets receive it from there. Analytics Space and the fixed dashboard do not use it yet.

## How it connects to the datamart

The registry contains no data. It only names the tables of the [product datamart](../../product-datamart/) that may be read and the columns that a formula uses. This gives the two parts a clear division of work: the datamart makes sure that a row is correct, and the registry makes sure that the rows are counted in the agreed way.

Three files describe this connection:

| File | What it answers |
|---|---|
| [`tables.yaml`](../tables.yaml) | Which tables may be read, what is one row, and which date column must be filtered? |
| [`dimensions.yaml`](../dimensions.yaml) | In which ways can each table be divided, for example by payment rail? |
| [`metrics.yaml`](../metrics.yaml) | How is each number calculated from these tables? |

## What one entry contains

An entry gives the name, the meaning in one sentence, the table, the formula and the filters. It also says whether the metric can be added up:

```yaml
active_users:
  label: Monthly active users
  definition: People with at least one counted user action in the month
  table: txn_fact
  expr: COUNT(DISTINCT person_id)
  filters: *active
  additive: false          # cannot be summed across groups or months
```

The last line prevents a common mistake. A person who is active in two months would be counted twice if the months were added, so the program refuses the request and does not return a number that is too high.

## How an entry becomes a query

The program [`semantic.py`](../semantic.py) reads the three files and writes the SQL. For `active_accounts` in June, it produces this query:

```sql
SELECT DATE_TRUNC('month', txn_date) AS month, COUNT(DISTINCT account_id) AS active_accounts
FROM txn_fact
WHERE txn_date BETWEEN DATE '2025-06-01' AND DATE '2025-06-30'
  AND is_user_action AND counts_for_activity AND person_id IS NOT NULL
GROUP BY 1
ORDER BY 1
```

Before a query runs, the program parses it and checks its structure. It accepts only `SELECT` statements, only tables from the list, and only queries that filter the date column. It also refuses to divide a metric in a way that its table does not support.

## How the definitions stay in sync

A definition is useful only if every place that shows it says the same thing. In production, 77 metrics are kept in one YAML file, and scripts create the other versions from it: a table for people to read, a file for other systems, and the reference pages in the guide for Claude. When a definition changes, the team edits the YAML file and runs the scripts again. The YAML file is the original, and the other versions are only copies of it.

A set of questions with known answers then protects each change. In production, there are 15 such questions. Ten of them check a number, and five check behavior, for example whether the assistant refuses a request that it should refuse. The small version has 20 checks of the same kind in [`run_golden.py`](../run_golden.py).
