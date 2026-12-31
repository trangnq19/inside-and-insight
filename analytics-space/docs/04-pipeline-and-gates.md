# 4. Pipeline and checks

Users trust the numbers in Analytics Space without seeing a query. This page explains how the cubes are refreshed each day and how a wrong cube is stopped before it reaches them.

## The order of the daily build

Each table has its own build script. Some scripts read a file that another script has written, so they cannot all run at the same time. They are grouped into waves, and each wave waits for the one before it:

![Daily pipeline: wave 1 builds independent cubes in parallel, wave 2 reads files from wave 1, wave 3 follows; every generator runs its gates before writing; if all cubes are written the app is typechecked, built and deployed, otherwise yesterday's cubes stay live](../assets/daily-pipeline.svg)

In production, ten scripts covered the three products at first. Two more were added later, and with them a third wave, so that a daily cube never starts before the monthly cube it depends on.

## Five checks before a file is saved

Each script checks its own result. If one check fails, the script saves nothing and the cube from the day before stays in use. The five checks look for different mistakes:

| Gate | Checks | Catches |
|---|---|---|
| Scan ceiling | Dry-run bytes under a fixed limit before the real query | A missing partition filter that would scan the whole history |
| Anchor totals | Grand totals equal numbers computed independently: a separate query in the re-creation, fixed reference totals in production | A forgotten `DISTINCT`, a filter that dropped rows, a definition drift |
| Additive children equal total | For sums, counts and (sum, count) parts, every split adds back to the total exactly | Rows filed under the wrong combination |
| Distinct children at least total | For distinct counts, every split covers at least the total | A group lost on the way, for example rows with a NULL dimension |
| Every combination and value present | All expected combinations exist; every value seen in the source is in the cube | A combination silently missing; a value that disappeared |

The small version runs the last four on every build. The [mutation check](../mutation_check.py) makes three mistakes on purpose and confirms that each one is caught: it counts rows instead of people, it drops rows with an empty field, and it treats a count of people as something that can be added.

## How the cubes reach the browser

All cubes together have a size of about 5.5 MB. When they were part of the page's code, the page grew to 4.4 MB. Now each cube is a separate file that is loaded only when it is needed, and the page itself has 138 KB. It appears immediately and shows "no number" until each cube has arrived.

## Which tables are covered

| Product | Tables served from cubes | Monthly | Daily |
|---|---|---|---|
| Main product | 3 of 6 | yes | 1 of 3 |
| Receiving money | 1 of 1 | yes | yes |
| Collecting money | 4 of 4 | yes | yes |

The three products do not all cover the same period. A comparison between them is valid only for the months that all three have, so the page shows the period of each table under the date selector.
