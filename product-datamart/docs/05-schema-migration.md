# 5. Schema changes

Changing a table that people read every day is the riskiest work in the model, because a mistake can break many reports at once. This page describes the methods that keep readers working while a table changes.

## Renaming a partition or cluster column

The warehouse cannot rename a partition column in an existing table, and `CREATE OR REPLACE` cannot change how a table is partitioned. The solution is to build a new table, prove that it is complete, and then exchange the two:

```sql
-- 1. build the new table with the new name and the same partitioning
CREATE TABLE ds.txn_fact_NEW
PARTITION BY txn_date
CLUSTER BY account_id
AS SELECT * EXCEPT (created_day), created_day AS txn_date FROM ds.txn_fact;

-- 2. prove nothing was lost
ASSERT (SELECT COUNT(*) FROM ds.txn_fact_NEW) = (SELECT COUNT(*) FROM ds.txn_fact)
  AS 'row count changed';

-- 3. swap
DROP TABLE ds.txn_fact;
ALTER TABLE ds.txn_fact_NEW RENAME TO txn_fact;
ALTER TABLE ds.txn_fact SET OPTIONS (expiration_timestamp = NULL);
```

If the table requires a filter on its partition, this requirement is switched off for the copy and switched on again after the exchange.

## Renaming a table that people are reading

The same script that renames the table also creates a view with the old name. The view points to the new table, so existing queries continue to work. The readers are then changed one by one, and the view is deleted last.

## Running a statement only if the table exists

`ALTER TABLE IF EXISTS` does not work for renaming or deleting columns. When it is not certain that a table exists, the script looks in the catalog first and builds the statement only if the table is there:

```sql
IF EXISTS (SELECT 1 FROM ds.INFORMATION_SCHEMA.TABLES WHERE table_name = 'request_fact') THEN
  EXECUTE IMMEDIATE 'ALTER TABLE ds.request_fact RENAME COLUMN amt TO amount';
END IF;
```

## Deleting a table or a column

A table was once deleted while two other tables still read it, and it had to be restored from the warehouse's history. Since then, every deletion follows four steps:

1. Search all SQL files and the metric definitions for the name. If a reader is left, nothing is deleted.
2. Check the file that builds the table, because it may read its own column in a later step.
3. Create a backup with the prefix `TMP_`, which expires after 14 days.
4. If the deletion was a mistake, restore the table from the warehouse's history while it is still available.

## Reviewing a change in a source table

Other teams also change the tables that this model reads. Before such a change is accepted, five questions are answered:

1. Does a column keep its name but change its meaning?
2. Does a number that has already been reported change? If it does, the readers are told.
3. Did the meaning of one row change? The number of rows for each key is compared before and after.
4. Did the share of empty values change, both in total and for each part of the data?
5. Do all tests still pass?
