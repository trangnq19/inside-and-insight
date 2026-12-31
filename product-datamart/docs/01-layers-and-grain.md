# 1. Layers and grain

The model combines two established methods. The medallion architecture decides how the layers are organized, and dimensional modeling decides how each table inside a layer is shaped. This page explains both, and why they fit this problem.

## How the layers are organized: medallion architecture

The layers follow the [medallion architecture](https://docs.databricks.com/aws/en/lakehouse/medallion), in which data becomes cleaner and more structured from bronze to silver to gold. Here `raw` is bronze, `core` is silver, and `derived` and `serving` are two parts of gold.

The [project page](../README.md) shows what each layer does to the rows of one person.

### Why this pattern

Before the datamart existed, every report read the ledger directly. Each query then had to do three different jobs at once: correct the source, apply the business rules, and prepare the result for the reader. The medallion architecture was chosen because it gives each of these jobs a separate place. This addresses three problems of the earlier way of working:

| Problem | What the separation changes |
|---|---|
| The same source problem was corrected in many queries, and each query did it a little differently | The correction is written once, in silver. Every table after it receives the corrected rows |
| When two reports disagreed, nobody knew where the difference began | The levels can be checked one after another. If silver is right and gold is wrong, the mistake is in a business rule and not in the source |
| A change in the source could affect every report | Only silver reads the source, so only silver has to change |

The three jobs also change for different reasons. The source changes when another team changes its system. A business rule changes when the company defines "active" differently. A table for a dashboard changes when a reader needs another column. Because each change belongs to one level, the other levels can stay as they are.

A simpler design would have been possible. One table built directly from the ledger is faster to create and is enough for a single report. It stops being enough when many readers need the same definition, which is the situation here. The price of the pattern is more tables to maintain and a longer daily build.

### Where this model differs from the pattern

No reader uses bronze, and most of them use gold. The Semantic Layer also reads `txn_fact` in silver, because some metrics have to be divided by transaction type, and this detail is no longer present in the monthly tables.

The model differs from the pattern in two ways. In the pattern, bronze is a copy that keeps the whole history. Here, `raw` is the source system's own tables, which can change without notice, so the model has to protect itself in silver. Gold is also divided into two layers. The pattern allows more than one gold layer, usually for different departments, while this model uses the division to keep the rules about time apart from the tables for each consumer.

## How each table is shaped: dimensional modeling

The medallion levels say how clean the data is, but they do not say what a table should look like. For this, the tables follow dimensional modeling, also known as the Kimball method. It keeps events apart from descriptions, so an event is stored only once and can be combined with any description. This suits the growth team's questions, which usually count one kind of event and divide it in different ways.

The transaction fact records events, dimensions describe accounts, a bridge table links people to accounts, and [periodic snapshots](https://learn.microsoft.com/en-gb/training/modules/design-dimensional-models-fabric/3-design-fact-tables) store the state of each person or account in each month.

![Data model: raw tables become a transaction fact, an account dimension and a membership bridge; the derived layer builds monthly snapshots; the serving layer builds aggregates](../assets/data-model.svg)

Each type of table has its own purpose:

| Table type | What it stores | Example in this model |
|---|---|---|
| Transaction fact | One row for each event | `txn_fact`: one movement of money |
| Dimension | A description of one thing | `account`: its owner and creation date |
| Bridge | A link between two things that can each have many of the other | `membership`: which people belong to which account |
| Periodic snapshot | The state of something in each period | `user_month`, `lifecycle`, `account_month` |
| Aggregate | A total that is ready to show | `kpi_monthly` |

The labels in `lifecycle` (`new`, `retained`, `resurrected`, `churned`) follow a method that growth teams call growth accounting. It explains the change in active users as the people who arrive and return, minus the people who leave.

One part differs from a textbook design. The `membership` bridge has no history, because the source shows only today's members, and this is why past account sizes come from transactions instead.

## What each layer may and may not do

The names of the layers are useful only if each layer has clear limits. The table states them. The most important limit is in the first row: only `core` may read the raw tables, so a problem in the source can never reach a dashboard directly.

| Layer | Owns | Allowed to | Not allowed to |
|---|---|---|---|
| raw | Source systems | Change without notice | Be read by anything but core |
| core | One row per real-world thing: account, membership, transaction, request | Resolve identity, remove duplicates, fix status meaning, drop placeholder IDs | Aggregate over time |
| derived | Behavior over time: user-month, lifecycle, sessions, traffic, attribution | Aggregate, label, window | Re-read raw; re-fix a trap core already fixed |
| serving | Wide tables for a named consumer | Join and rename | Add business logic |

## How the production tables are grouped

The layers describe how clean a table is, but they do not say what it is about. In production, the 67 tables are therefore also divided into seven clusters by subject. Each cluster has one owner and one place in the daily pipeline.

| Cluster | Answers | Example grains |
|---|---|---|
| Core entity | What exists and what moved | account · account × person · transaction · request |
| User lifecycle | Who is active, new, retained, resurrected, churned | person × month |
| Events and sessions | What people saw and tapped before acting | event · event × parameter · session · person × day |
| Growth tactics | Who received which reward, notification or banner | person × tactic × day |
| Attribution | Which tactic gets credit for an active user | active person × month |
| Serving | Flat tables for dashboards, bots and connected sheets | one row per entity the consumer needs |
| Segments | Attributes in the format the CRM expects | person |

## Why every table states its grain

The grain is the meaning of one row. If two people have a different idea of it, they will count the same table differently. For this reason, every SQL file begins with the grain and the key:

```sql
-- grain: one row per account x month with any counted user action
-- key:   (account_id, month)
```

A comment can become outdated, so a test checks the main tables after each build. It looks for keys that appear more than once and must return no rows:

```sql
SELECT account_id, month, COUNT(*) FROM account_month GROUP BY 1, 2 HAVING COUNT(*) > 1
```

In some tables, a key may repeat for a good reason. A person can, for example, receive the same reward twice in one day. Such a table explains this in its header, and its readers count it with `COUNT(DISTINCT key)`.

## Why the derived layer exists

Many dashboard questions could be answered from the transaction table alone. Three questions cannot, and they are the reason for the derived layer:

1. **"Is this person new this month?"** The answer needs the person's whole history. Calculating it in every query would be slow, and the copies would slowly become different. The `lifecycle` table answers it once.
2. **"How big was this account in March?"** The membership table knows only today's members. The size is therefore calculated from the people who made a transaction in that month.
3. **"How many people were active?"** The answer depends on which transaction types and statuses count. The `user_month` table fixes this choice in one place.
