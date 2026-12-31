# 2. Identity and traps

The payment ledger contains six traps, and each of them gives a wrong number without an error message. This page describes them in the same way: how to recognize the trap, where the model corrects it, and which test keeps it corrected. All six are reproduced in the synthetic data by [`raw/make_raw.py`](../model/raw/make_raw.py).

## 1. The person's ID is in a different column for one transaction type

**How to recognize it.** When the data is divided by transaction type, one type shows payment volume but no users.

**How it is corrected.** The core layer creates one `person_id` column and chooses the source column by transaction type. After that, no later query has to make this choice.

```sql
CASE WHEN txn_type = 'deposit_bank' THEN bank_payer_id ELSE user_id END AS person_id
```

In production, this rule is a small mapping for each transaction type, and it is kept in one place. Some rows are created by the system and have no person. They are assigned to the account owner only when the business definition says so.

**Which test protects it.** `bank_deposits_have_person.sql` fails if a bank deposit has no person.

## 2. One movement of money is stored as a parent and its children

**How to recognize it.** The volume of one transaction type is about twice the figure from the finance team.

**How it is corrected.** The core layer removes the parent rows and keeps the children, because only the children show where the money really went.

**Which tests protect it.** Removing the parents is safe only if the children always add up to them, so `split_parent_equals_children.sql` checks this first. Then `amount_reconciles_to_raw.sql` compares the amounts and the number of rows with the raw ledger.

## 3. The status column changed its meaning

**How to recognize it.** Older months show no active users when the data is filtered on finished transactions. Before a change in the source system, a finished transaction kept an intermediate status.

**How it is corrected.** The rule depends on the period and on the purpose of the count:

| Purpose | Before the change | After the change |
|---|---|---|
| Counting people | anything not failed | completed or later refunded |
| Counting money | anything not failed | completed only |

The two purposes differ for a refund. A refunded transaction still shows that the person used the product, so it counts as activity. The money came back, so it does not count as volume.

**Which test protects it.** `kpi_matches_direct_count.sql` compares the active users in the serving table with an independent count from the transaction table. The test fails if a later query filters the status in the way it works today.

## 4. A placeholder is stored instead of a person

**How to recognize it.** One user has an unusually large number of transactions.

**How it is corrected.** The core layer changes the placeholder `'0'` into an empty value with `NULLIF(person_id, '0')` before any join or grouping. If the placeholder stayed, all of these rows would match each other in a join and become one very large fake user.

**Which test protects it.** `no_placeholder_person.sql` fails if a placeholder is left.

## 5. A table that knows only today is used for the past

**How to recognize it.** The distribution of account sizes stays the same, whichever past month is chosen.

**How it is corrected.** The derived layer calculates the size from the people who made a transaction in the account in that month (`account_month.sql`). The membership table is used only for questions about today.

**Which test protects it.** `account_size_not_above_membership.sql` fails if more people made a transaction than the account has members.

## 6. Counts of people are added up

**How to recognize it.** The total of several groups is higher than the number of people.

**How it is corrected.** Every total is counted directly and never added from groups. [Analytics Space](../../analytics-space/), which reads this model, marks each value as additive or not and follows the same rule.

**Which tests protect it.** `lifecycle_adds_up.sql` checks that the lifecycle labels add up to the active users. `churn_matches_previous_month.sql` checks that last month's active users are now either retained or churned. Both are possible only because each person has exactly one label in each month.

## What the six traps have in common

Looking at these cases together, three kinds of change break a model without an error. Every review of a source table now looks for them:

1. A column keeps its name but changes its meaning.
2. An ID moves to another column for one part of the data.
3. A table begins to hold several rows for one key.
