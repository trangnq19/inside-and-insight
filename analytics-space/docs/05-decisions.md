# 5. Decisions and trade-offs

Each part of Analytics Space could have been built differently. This page records the main choices, the reasons for them and what they cost, so that a later reader can judge whether the reasons still hold.

## Calculate in advance instead of running a query on each click

| Option | Gains | Costs | Chosen? |
|---|---|---|---|
| Live SQL per click | Any combination, always current | Warehouse access and cost per click; every query must avoid the known traps without review | No |
| Pre-computed cubes, shipped as files | Instant, cheap, reviewed once, works without warehouse access | Depth capped; refreshed daily | **Yes** |
| A semantic-layer server with rollups | Rollups and an SQL API | Another service to run and secure; viewers still need network access to it | Not needed for this scale |

The first option was rejected because every click would cost money and every query would have to avoid the known data problems without a review. The third option would add a server that somebody has to run and protect. Stored files give the same effect at this size: a click is only a lookup, and viewers never need access to the warehouse.

## Do not let AI calculate the numbers

When the pivot was first built, one proposal was to let an AI agent calculate each answer from the fields that the user had chosen. It was rejected for three reasons:

1. The mistakes that this tool prevents are mistakes of discipline and not of reasoning. A cube applies the rule about counting people once, in the same way every time. An agent would have to remember it in every request.
2. The team had already seen two such mistakes. One sheet added groups that overlapped, and one query calculated "new users" locally and was two to three times too high. In both cases, somebody calculated a number that should have been read.
3. A query written at the moment of the question does not go through the usual review.

AI may explain a number that is already in a cube, and it may suggest which field to remove. This decision applies to exploring, where one session contains many views. A single question in plain words follows a different path, through the [Semantic Layer](../../semantic-layer/), where the definition is fixed before Claude reads the data. The decision should be reviewed if people need more combinations than can be calculated in advance.

## Stop at three fields

| k | Combinations for 8 dimensions | Covers |
|---|---|---|
| 2 | 37 | Row × header, or row + filter |
| **3** | **93** | Row × header + one filter, or two rows × header |
| 8 (full) | 256 | Everything, at nearly three times the build and file size |

Three fields match the way people build a pivot. The cost is visible to the user: a fourth field shows "no number" together with the reason.

## What is still open

- The daily build reads the whole history again, because it cannot yet add only the newest day.
- Three tables of the main product have no cube. The table of app events is the most expensive of them.
