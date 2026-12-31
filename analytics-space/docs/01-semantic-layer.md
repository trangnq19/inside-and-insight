# 1. Field catalog

The catalog is the starting point of Analytics Space. For users, it is the list of tables and fields that they can explore. For the cube build, it is the list of what must be calculated. Because both use the same file, a field that appears on the screen always has numbers behind it. The version that runs is [`semantic/catalog.yaml`](../semantic/catalog.yaml).

## How a table is presented

Business users choose a table by the question it answers and not by its technical name. Each table therefore has a card:

| Part | Example | Why it is there |
|---|---|---|
| Business name and one line | "Transactions: money in and out of accounts each month" | People pick tables by question, not by table name |
| What it helps you know | "Who is active, how much moves, who is new or returning" | Sets expectations before dragging anything |
| Semantic fields | 13 business fields | The only fields that may go into a pivot |
| Raw columns | 68 warehouse columns, each with a meaning | Browsable for context, never pivoted directly |

In this example, the user sees 13 fields although the table has 68 columns, and this difference is intentional. A column becomes a field only after the team has agreed on its meaning. If the definition is still under discussion, the field is removed from the pivot until it is settled.

## Where a field may be used

A pivot has four areas, and the catalog states which of them each field may enter:

| Zone | Holds | Example |
|---|---|---|
| Value | A (field, aggregation) pair | Active users = `COUNT(DISTINCT user_id)` |
| Row | A dimension shown down the side | Month, user type, action, role |
| Header | A dimension shown across the top | Rail, status, month |
| Filter | A dimension with "is" or "is not" | Status is success |

A field cannot be dropped in an area where it makes no sense. A category cannot be added up, for example, and an ID cannot be averaged.

## Why a value is a field together with a calculation

The same field can be measured in different ways, and these ways follow different rules. Whether a value can be added up therefore belongs to the pair of field and calculation, and not to the field alone:

| Field | Aggregation | Additive? | Why offer it |
|---|---|---|---|
| `amount` | sum | yes | Money in and out |
| `amount` | average | as (sum, count) | Stored as two parts so it can be merged correctly |
| `txn_id` | count | yes | Raw rows; shown next to the distinct count on purpose |
| `txn_id` | distinct | no | Real transactions; bank top-ups are logged twice in the source |
| `user_id` | distinct | no | Active users |

The two counts of `txn_id` show why this is useful. The source stores some transactions twice. When a user sees 24,746 rows next to 19,300 transactions, the duplication is visible and does not have to be explained in a footnote.

Each additional calculation is repeated in every combination of the cube. For this reason, a field receives a second calculation only if the two results mean something different.

## How deep each table goes

The catalog also sets the depth, which is the largest number of fields that can be combined:

| Dimensions on the table | k | Combinations |
|---|---|---|
| 8 | 3 | 93 |
| 5 | 3 | 26 |
| 4 or fewer | full cube | 2ⁿ |

Small tables contain every combination. Larger ones stop at three fields, which is enough for the usual pivot of one or two rows, a header and a filter. The next page explains how these combinations are [built](02-cube-build.md).
