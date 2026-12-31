# 5. User personas

A profile describes one customer. A persona describes a group of customers who behave in a similar way and need similar things. Nobody can plan a message for each of a thousand customers, but a team can plan for a few personas.

## Profile, stage and persona

These three words are easily confused:

| Word | Question | Example |
|---|---|---|
| Profile | What do we know about this customer? | Minh: individual, two services, 3 orders, one ticket |
| Stage | Where is this customer now? | Declining. It can change every night |
| Persona | What kind of customer is it? | An individual who uses several services. It changes slowly |

The stage says **when** to act, and the persona says **how**. Two customers can both order less than before. A business that sends goods every day needs a different message than a person who sends a gift twice a month.

## How a persona is built

1. **Choose the columns that change the action.** A persona needs only two or three of them. With ten columns, there would be hundreds of groups.
2. **Divide the customers.** Every customer belongs to exactly one persona, so that no person is counted twice.
3. **Describe each group in words.** What does this customer want, and what prevents it?
4. **Check with real customers.** The data shows what people do and not why. Interviews or a survey have to confirm the description.

## The personas in the example

These personas were created for this repository, in order to show the method. They are not the personas of the company.

The example uses two columns: the type of customer and the number of services. The [query](../model/personas.sql) divides the 1,388 customers with at least one order:

| Persona | Customers | Orders in 30 days | What may help |
|---|---|---|---|
| Individual, one service | 498 | 0.6 | Show a second service that fits (journeys 5, 6 and 9) |
| Individual, several services | 472 | 1.5 | Offer a subscription or a business account (journeys 11, 13 and 14) |
| Business, one service | 226 | 0.6 | Help with an unfinished booking, show a second service (journeys 4 to 6) |
| Business, several services | 192 | 1.6 | Keep the relationship: subscription and renewal (journeys 11 and 12) |

In both types, customers with several services order more often. This does not prove that a second service causes more orders, because frequent customers also have more occasions to try one. A [test](06-campaign-effectiveness.md) has to answer this question.

The numbers come from synthetic data. The last column is a starting point for the team and not a result.

## How the team uses personas

- **Marketing** writes one message for each persona instead of one message for everybody.
- **Product** sees which kind of customer stops at which step of the map.
- **CRM** compares the effect of a campaign for each persona, because an offer can help one group and be wasted on another.
