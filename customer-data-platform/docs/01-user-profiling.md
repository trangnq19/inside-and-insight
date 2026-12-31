# 1. User profiling

User profiling means deciding what the company has to know about a customer, and describing every customer in the same way. It is the most important part of the whole system. The map, the campaigns and the tests can only be as good as the profile behind them.

## Why it comes first

It is easy to start with the available data and to put all of it into one table. The result is a wide table that nobody uses. A better start is the opposite question: **what do we have to know in order to treat two customers differently?**

A piece of information belongs in the profile only if it can change what the customer receives. The city matters if an offer exists in only one city. The model of the phone does not matter if no message depends on it.

## Six questions about every customer

![Six questions about a customer, the data that answers them, and the answers for one customer called Minh; together they lead to a different decision than the orders alone](../assets/profiling.svg)

| Question | What the profile contains | What it can change |
|---|---|---|
| Who is it? | City, individual or business, source of sign-up | The offer and the tone |
| What do they order? | Number and value of recent orders, last order of each service | Which service to suggest |
| How do they pay? | Subscription, orders with a discount code | Discount, renewal or nothing |
| What do they do in the app? | Last visit, reached the screen for the recipient | Whether there is a need right now |
| Are they satisfied? | Support tickets, last satisfaction score | Whether to solve a problem before sending an offer |
| Where are they now? | One of seven stages | Which step of the [journey map](02-customer-journey-map.md) fits |

## An example: why one answer is not enough

Minh is a customer from the synthetic data. If we look only at his orders, he ordered 3 times in the last 30 days and 4 times in the 30 days before. The obvious reaction is a discount.

The full profile tells more. Minh opened a support ticket in the last 30 days, and his last satisfaction score was 3. He has never used a subscription, and he has already tried two services. The better first step may be to solve his problem, because a discount does not repair a bad experience.

Minh is not the only one. In the example, 8 of the 177 customers who order less had given a score of 3 or lower. With the orders alone, they look exactly like the other 169.

## One definition for everybody

A profile helps only if every team reads it in the same way. The most important definition is the stage, which says where the customer is now. The rules are checked from top to bottom, and the first one that fits is used, so every customer has exactly one stage:

| Stage | Rule | Step on the journey map |
|---|---|---|
| `install_no_signup` | Has the app but no account | Not signed up |
| `lead` | Has an account but no completed order | New |
| `long_inactive` | Last order more than 60 days ago | None of the 15 journeys |
| `recent_inactive` | Last order 31 to 60 days ago | None of the 15 journeys |
| `onboarding` | First order in the last 30 days | New |
| `declining` | Orders fell by at least 10% compared with the 30 days before | Leaving |
| `active` | Everybody else | Regular |

Two steps of the map are not stages, because a customer of any stage can be in them. "Ordering" comes from an event in the app, and "after an order" comes from the last order of each service.

All 27 columns of the profile are listed in a [registry](../model/attributes.yaml) with their meaning. If a team needs a new column, it is added there first. A column that is used by an audience can therefore not disappear without anybody noticing.
