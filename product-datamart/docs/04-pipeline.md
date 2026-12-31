# 4. Pipeline

One daily Airflow DAG builds the whole model. Its tasks are grouped by cluster, and a group starts when the groups that it reads are finished. This page explains the order of the groups, how the pipeline waits for late data, and how it loads and reloads history.

![Daily pipeline task groups in dependency order](../assets/pipeline.svg)

## How the pipeline waits for late data

One source, the notification logs, arrives at a different time every day. A fixed start time would either use half of the data or wait too long. The pipeline therefore checks the source repeatedly and continues when one of three conditions is true:

1. The source has reached its usual share of a full day.
2. The number of rows has stopped growing between two checks and has reached a lower limit.
3. The latest allowed time has passed.

The limits were chosen by measuring how much of a day has usually arrived by each hour. On quiet days the final share is lower, so the limit is not set to the level of a typical full day. Groups that do not need this source do not wait for it, and reports start as soon as their own tables are ready.

## How each day is loaded

Tables are loaded in different ways, because their sources behave differently:

| Pattern | When | How |
|---|---|---|
| Cumulative fact | Source is append-only by day | Delete yesterday's partition, insert yesterday |
| Snapshot fact | Source is a daily snapshot that can revise old rows | Delete yesterday's partition, insert; full rebuild deduplicates by latest snapshot |
| Merged fact | Built from other facts | Delete and insert yesterday from the upstream facts' same partition |
| Event fact | App events mapped to product actions | Map with a maintained event dictionary; validate new event names against 7 days of real data before mapping |

The first three patterns delete a day before they insert it again. A task can therefore run twice without creating duplicate rows.

## How history is loaded again

A new table that is loaded day by day contains only one day at first. Loading its history is a separate step with an explicit range of dates. The description of the table states two things about this step: whether it changes numbers that have already been reported, and how far back the source allows it to go. A source that keeps 45 days cannot be loaded further back than that.

## How a change is deployed

A deployment contains the changed SQL files, the DAG file and a list of files to delete, and nothing else. This matters because the DAG finds each SQL file by its path. If a file has been moved in the repository but not in the scheduler, the task fails when it starts. A moved file is therefore delivered with a table that shows the old and the new path.
