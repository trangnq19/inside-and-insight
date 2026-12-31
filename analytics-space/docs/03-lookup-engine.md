# 3. Lookup engine

After the cubes have been built, the browser has only one task: it finds the right stored number, or it explains why there is none. This page describes the rules it follows. The version that runs is [`engine/lookup.py`](../engine/lookup.py).

![Lookup decision: if more dimensions than k, no number; distinct counts are read only from an exact combination and never across an exclusion or multi-value filter; additive values are read exactly or added up from the smallest finer combination](../assets/lookup-rules.svg)

## The five rules

The letter S stands for all the fields that the user has placed in the rows, the header and the filters. The rules are checked in this order:

| # | Situation | Result |
|---|---|---|
| 1 | More dimensions in S than k | No number: outside the pre-computed depth |
| 2 | A combination equal to S exists | Read it |
| 3 | No equal combination; value is additive | Add up the smallest combination that contains S |
| 4 | No equal combination; value is a distinct count | No number |
| 5 | Distinct count with an "is not" filter, or with several "is" values | No number: the users of A ∪ B cannot be rebuilt from A and B |

The fifth rule often surprises people. "Everyone except failed transactions" sounds like the total minus the failed ones. A person who has one failed and one successful transaction, however, belongs to both groups. Subtracting the failed group would remove this person, although the person should stay.

The small version tests each rule against the finished cube:

```text
  lookup rules
    pass  exact combination is read as is
    pass  additive value rolls up from a finer combination
    pass  distinct value is never rolled up across a multi-value filter
    pass  additive value may sum a multi-value filter
    pass  distinct value with an exclusion filter has no number
    pass  more dimensions than k has no number
    pass  distinct total is read from the coarser combination, not summed
    pass  average rolls up from (sum, count), not from averages
```

## How totals are found

A pivot of active users by month and rail has three kinds of totals. None of them is a sum, and each one is read from its own combination:

| Total | Read from |
|---|---|
| Row total (one month, all rails) | the combination without the header dimension |
| Column total (one rail, all months) | the combination without the row dimension |
| Grand total | the combination with only the filters |

These combinations always have fewer fields than the body of the table. A pivot that is within the depth therefore always has its totals.

## How large the old mistake was

The first production version calculated the "Total" row by adding the rows. After the new rule was in place, the two results could be compared:

| Cube · split · value | Sum of rows ÷ distinct total |
|---|---|
| Payment-link payers by month | 11.5× |
| Receivers by month | 3.35× |
| Account owners by month | 3.35× |
| Transaction receivers by month | 3.14× |
| Transactions by month | 1.00× |

Most counts of people overlap, but not all of them do, and the same value can overlap for one field and not for another. The screen therefore offers a choice between "Distinct total" and "Sum of rows" only when the two are different for the data that is shown.

## Why "no number" always gives a reason

An empty cell helps the user only if it says what to do next. Each "no number" therefore states its cause, for example too many fields, an exclusion filter on a count of people, or a field that this table does not have. If the pivot has four fields, removing one of them brings the numbers back.
