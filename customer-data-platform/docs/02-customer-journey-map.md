# 2. The customer journey map

The map shows the path of a customer step by step, from the installation of the app to the last order. For each step, it says in which situation the customer can be and what would help. This page first shows the map and then the 15 journeys that the team designed from it. A journey is a planned sequence of messages for one step of the map.

## The map

Before building anything, the team drew the whole path of a customer. For each situation, the map answers one question: what would help this person now?

![Six situations of a customer with the action and the journeys for each: not signed up, new, ordering, after an order, regular, leaving](../assets/stages.svg)

Customers do not always follow this order. Somebody can leave after the first order, or stay a regular customer for years. The map only makes sure that no situation is forgotten and that two teams do not write to the same person for the same reason.

## A journey is not a campaign

A campaign asks who should get a message today. A journey asks what this customer needs next, and what to do if the customer does not react. It always has three parts:

1. **An entry rule.** Customers enter on the day when their profile fits the rule.
2. **A check after every message.** Customers who did what was suggested leave the journey. The others receive the next step or another channel.
3. **An exit.** Nobody stays in a journey that no longer fits.

## The 15 journeys

| # | Journey | Who enters | What happens |
|---|---|---|---|
| | **Not signed up** | | |
| 1 | Install to sign-up | Installed the app 10 minutes ago, no account | A reminder, checked again every day for 3 days |
| | **New** | | |
| 2 | Motorbike leads | Signed up 7 days ago, or more than 30 days ago, without an order | Push or pop-up, and another one some days later if there is still no order |
| 3 | Truck sign-ups | Signed up, no truck order | Push or pop-up from the first day |
| | **Ordering** | | |
| 4 | Abandoned booking | Business customer who left a booking without a discount code | After 3 minutes, a push with a code for one hour |
| | **After an order** | | |
| 5 | Bulky delivery, 1 hour | Uses instant delivery, never bulky delivery | Messages on days 3, 5 and 7 |
| 6 | Bulky delivery, 2 hours | Uses a similar service | Messages on days 0, 1, 3, 5 and 7, until the first order |
| 7 | Bulky cancellation | Cancelled a bulky order | A short survey about the reason |
| 8 | Food app | Uses only delivery, only the food app, or both | Messaging app for new customers, push for existing ones |
| 9 | Economy truck | Uses trucks, never the economy truck | Suggests the cheaper service |
| 10 | Intercity | First intercity order | A follow-up, so that the customer orders again |
| | **Regular** | | |
| 11 | No subscription yet | Uses many codes, or had a code that failed | Offers a subscription |
| 12 | Subscribers | Active or recently expired subscription | Reminds of the benefits or the renewal |
| 13 | Motorbike to business account | Orders 1 to 5 by motorbike | Leads to a business account |
| 14 | Truck to business account | Orders 1 to 3 by truck | Leads to a business account |
| | **Leaving** | | |
| 15 | Declining orders | Orders fell by 10% or more | An offer that depends on the size of the decrease |

Marketing, the business teams and CRM each own some of the journeys. Not all 15 were live at the same time, because some of them waited for data.

## Three journeys step by step

Each of these journeys solves a different problem: the first knows when to stop, the second reacts within minutes, and the third gives each group something different.

### Install to sign-up: know when to stop

Somebody installs the app but does not create an account. The journey waits ten minutes, because many people sign up without help.

![Install to sign-up: wait 10 minutes, check sign-up, push 1, wait a day, push 2 and add to a retargeting audience, pop-up if the push was opened, exit on sign-up or after day 3](../assets/install-to-signup.svg)

After every message, the journey checks whether the person has signed up. Nobody receives a third push. After two of them, the person is added to an audience for online advertising instead, and the journey ends after the third day.

### Abandoned booking: react within minutes

A business customer enters an address, sees the price and leaves. This moment lasts only a few minutes, so the daily profile would be too late. The app itself therefore reports the event.

![Abandoned booking: the app reports a paused session, Insider waits 3 minutes, creates a one-hour code in the admin portal and sends a push; tapping it applies the code to the order in progress](../assets/abandoned-booking.svg)

Insider waits three minutes and checks that the customer does not have a code already. It then creates a discount code that is valid for one hour and sends it. When the customer taps the message, the code is added to the booking. The discount is spent only on people who return and finish the order.

### New business customer: not the same for everybody

The first 30 days decide whether a business customer stays. The team first studied how long customers need until their first order, and then divided them into three groups:

| First order | What it means | What the customer receives |
|---|---|---|
| On the first day | High potential | Daily messages about offers and cash on delivery |
| In the first week | Interested | Messages that depend on what the customer does in the app |
| Not in the first week | Needs a reason to start | A welcome code in a pop-up |
