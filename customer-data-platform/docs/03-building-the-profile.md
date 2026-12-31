# 3. Building the profile

The page about [user profiling](01-user-profiling.md) explains what the company wants to know about a customer. This page explains how the data warehouse creates this profile every night. The task sounds simple, but the sources were not made for it. Minh, for example, has made 12 orders, but the order log contains 24 rows about them.

## From six tables to one row

![Building the profile: clean the raw tables, make one row per customer from each source, join them and add the stage; Minh goes from 24 rows in the order log to one profile](../assets/build.svg)

**Step 1: clean.** Each source has its own problem, and it is corrected first. The order log writes a new row whenever the status of an order changes, so only the last status is kept. Support tickets arrive from two help desks, so copies are removed.

**Step 2: make one row per customer from each source.** Orders are counted for the last 7 days, the last 30 days and the 30 days before. The other sources are summarized in the same way.

**Step 3: join.** Only now are the sources put together. If the order of steps 2 and 3 were reversed, a customer with 3 orders and 2 tickets would become 6 rows, and both counts would be wrong.

**Step 4: add the stage.** The [rules for the stages](01-user-profiling.md#one-definition-for-everybody) are applied to the finished row.

Steps 2 to 4 are in one SQL file, [`01_user_profile.sql`](../model/attributes/01_user_profile.sql).

## Finding what changed

After the build, the profile of today is compared with the profile of yesterday:

| Result | Action | Profiles in the example |
|---|---|---|
| New customer | `insert` | 16 |
| Known device, new account | `identify` | 8 |
| Something changed | `update` | 301 |
| Nothing changed | Not sent | 2,675 |

Only 325 of 3,000 profiles are sent. The comparison is reliable because "the last 30 days" is counted from the date of the profile and not from the time when the code runs. If the same day is built again a week later, the result is the same.

### A profile can change when the customer does nothing

Most changes do not come from a new order. They come from time passing, because "the last 30 days" moves forward by one day every night.

Minh shows how this works. He ordered on 1 May. On 30 May, this order was still inside the last 30 days. One day later it was too old, so it moved to the period before:

| | 30 May | 31 May |
|---|---|---|
| Orders in the last 30 days | 4 | 3 |
| Orders in the 30 days before | 3 | 4 |
| Stage | `active` | `declining` |

Minh did nothing on these two days, but the numbers now show that he orders less than before. His profile is sent as an `update`, and he enters the audience "declining orders". In the example, 236 of the 301 updates are of this kind. A system that waits for a new order or a new event would miss all of them.

## One customer before and after sign-up

A person who installs the app does not have an account yet, but may already need a message. The profile therefore starts with the device:

1. After the installation, Insider knows only the device and creates an anonymous profile.
2. When the person signs up, the warehouse sees the same device with an account. It sends `identify` together with the old anonymous key.
3. Insider combines both, so that the earlier behavior is not lost.

## Protecting the columns

The build stops if the table and the [registry](../model/attributes.yaml) of columns are different. An audience in Insider may use any column, so if somebody removed one without noticing, the audience would stop working.

## Mistakes that the tests prevent

| If this is forgotten | This happens |
|---|---|
| Keep only the last status of an order | An order is counted two or more times |
| Leave out cancelled orders | The order value is too high |
| Ignore everything after the date of the profile | Building an old day again gives a different result |
| Remove copies of tickets | The number of tickets is too high |
| Keep people without an account | New installations disappear |
| Compare before sending | Every profile is sent every day |

The difference is large. A simple query on the order log reports 3,478 orders in 30 days, while the correct number is 1,420.

**Known gap in the example:** city, customer type and source of sign-up are not hidden before the sign-up, so an anonymous profile can already show a city.
