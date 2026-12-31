# 2. Cube build

The cube generator reads one detailed table and writes one small file that already holds the answer to every pivot of up to 3 dimensions. The code is [`engine/build_cubes.py`](../engine/build_cubes.py).

## The idea in one picture

A pivot can be arranged in many ways, and each way needs its own `GROUP BY`. The build prepares all of them in advance. Python writes the list of combinations, BigQuery counts them in one query, and the result is saved as a cube file.

![Cube build: Python lists the combinations of fields, one SQL query with GROUPING SETS counts them all, the result is stored as a cube file, and the browser reads the rows it needs](../assets/cube-build.svg)

`GROUPING SETS` is a SQL clause that runs several `GROUP BY` operations in one statement. A cube file is a small data file with the finished rows of all combinations. Python is needed because the list of combinations is long and changes with the catalog. It writes the query, runs the checks and saves the file, but the counting is always done by the warehouse.

## From table to file

The code is [`engine/build_cubes.py`](../engine/build_cubes.py). It follows eight steps:

1. **Read the catalog** to learn the fields, the values and the depth.
2. **Prepare the source if necessary.** Production tables may need duplicates removed or codes changed into labels. The synthetic table is already clean.
3. **List the combinations.** For 6 fields and a depth of 3, there are 1 + 6 + 15 + 20 = 42.
4. **Write one query** that contains all 42 combinations.
5. **Run it** on the detailed table, which is read only once.
6. **Sort the rows** by the combination they belong to.
7. **Make the file smaller** by storing each field value once and referring to it by its position.
8. **Check, then save.** The [checks](04-pipeline-and-gates.md) compare the cube with separate queries. If one fails, nothing is saved.

In the small version, 24,746 transactions become 42 combinations and 786 rows.

## How this differs from a summary table

An ordinary summary table keeps only the most detailed rows, such as month and rail, and lets the reader add them up. In the picture above, this works for the amount, because 300 + 350 = 650. It fails for users, because 1 + 2 = 3 although only 2 people exist. The cube therefore stores the less detailed rows too, and each of them is counted from the source.

## How one query covers every combination

Running one query for each combination would read the source 93 times for a table with 8 fields. The list of combinations is created by a short function, which means that nobody has to type it:

```python
def grouping_sets(dims, k):
    return [c for r in range(min(k, len(dims)) + 1) for c in itertools.combinations(dims, r)]
```

The list is then placed inside the query:

```sql
SELECT month, rail, user_type, action, role, status,
       GROUPING(month) AS g_month, GROUPING(rail) AS g_rail, ...,
       COUNT(DISTINCT user_id) AS active_users,
       SUM(amount_in)          AS tpv_in,
       SUM(amount) AS avg_amount__sum, COUNT(amount) AS avg_amount__cnt
FROM txn
GROUP BY GROUPING SETS ((), (month), (rail), ..., (month, rail, status), ...)
```

Every `COUNT(DISTINCT …)` is calculated for its own combination by the warehouse. A count of people is never derived later from more detailed rows.

## How an unknown value differs from a total

In the result of this query, an empty value in the `rail` column can mean two things. The row may be a total over all rails, or the rail may really be unknown. The build does not guess. It reads the `GROUPING()` flag, which states whether the field was part of the combination:

| `user_type` value | `g_user_type` | Meaning | Stored as |
|---|---|---|---|
| `new` | 0 | real value | `new` |
| NULL | 0 | real, unknown user type | `∅` |
| NULL | 1 | rolled up, all user types | not part of this combination |

In the synthetic data, 2% of the rows have no user type on purpose. If the build dropped them or treated them as a total, the checks would fail, as the [mutation check](../mutation_check.py) shows.

## What the file looks like

The browser has to load the file, so it is kept small. Field values are stored once, and only combinations that contain data are written:

```json
{
  "table": "transaction",
  "k": 3,
  "dims": ["month", "rail", "user_type", "action", "role", "status"],
  "dimValues": {"month": ["2025-01", "..."], "rail": ["bank", "wallet"], "user_type": ["new", "reactivated", "retained", "∅"]},
  "values": ["active_users", "tpv_in", "tpv_out", "transactions", "txn_rows", "receivers", "avg_amount"],
  "additive": {"active_users": false, "tpv_in": true, "avg_amount": "parts"},
  "sets": [
    {"dims": [],     "rows": [[4000, 2848270000, "...", ["<sum>", "<count>"]]]},
    {"dims": [0, 1], "rows": [[0, 0, 167, "..."], [0, 1, 283, "..."]]}
  ]
}
```

An average is stored as a sum and a count. Two averages cannot be combined correctly, but two sums and two counts can.

## Daily cubes and cost

The same code builds a daily cube when the month is replaced by the day. A daily cube has about 30 times as many rows, so it covers a shorter period.

In production, refreshing all cubes reads about 112 GB each day, because the whole history is calculated again. Adding only the newest period would reduce this cost, and it has not been built yet.
