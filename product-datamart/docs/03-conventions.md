# 3. Conventions

Many people read these tables, and several people change them. Shared rules for names, queries, storage and cost make the work of one person understandable to the next. A program checks many of the query rules, as the [governance](06-governance.md) page explains.

## Names

A good name tells the reader what a column contains without opening the documentation. The rules below keep names short and predictable:

| Rule | Example |
|---|---|
| English, `snake_case`, at most three words | `first_active_date`, not `first_account_txn_active_date` |
| Do not repeat the table's entity | in `membership`: `is_hidden`, not `is_member_hidden` |
| No filler words | no `_flag`, `_value`, `_info`, `total_` on a sum |
| Suffix by type | `is_` / `has_` flags · `_count` · `_days` · `_amount`, `_balance` · `_rate`, `_pct` · `_date`, `_month`, `_datetime` · `_7d`, `_30d` windows |
| One word per concept across the model | owner, member, deposit, withdraw, txn, balance, source, visit |
| Columns named by another system keep that name | CRM and connected-sheet tables keep the names their readers expect |

The best name is sometimes no new column at all. If a value can be written as one or two conditions on existing columns, the query should use those conditions. A new column is justified only when the formula is long, is used in many places and is easy to get wrong.

## Queries

The query rules protect two things, the cost of a query and the correctness of its result.

1. Partitions are filtered with constant dates. If the filter is a subquery, the warehouse reads every partition.
2. Each large table is read once in a query, and the result is reused.
3. The side of a join that has many rows for each key is grouped before the join, because otherwise rows are multiplied.
4. Placeholder IDs are removed before any join.
5. `ARRAY_AGG(... ORDER BY ... LIMIT 1)` is preferred to `ROW_NUMBER()` on a large table, because it does not sort every row.
6. Dates, limits and lists of values are declared once at the top of the file.

## Storage time

The dataset in the warehouse deletes a table after a default period, unless the table has its own setting. This default is useful for temporary tables and dangerous for permanent ones, so the two are treated differently.

- **Permanent tables** receive the setting "never expire" in a separate statement directly after they are created. Setting it inside the `CREATE` statement does not replace the default of the dataset.
- **Temporary tables** have the prefix `TMP_` and expire after 14 days, so that they do not become permanent by accident.

## Cost

Every scheduled query is tested with a dry run first, and the number of bytes it would read is recorded. The queries of each team are also billed to that team's own project, which makes the cost of each product visible.
