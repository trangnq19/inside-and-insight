# Customer Data Platform: the right message at the right moment

**How a delivery company moved from lists of user IDs to messages that follow the situation of each customer.** I led CRM on this project and worked on it together with the data, product and marketing teams. The system ran in production, and this folder rebuilds its data model on synthetic data. What I like most about it is a simple idea: a customer should receive a message because it helps at this moment, and not because the name was on a list.

| Before | After |
|---|---|
| An analyst combined several sources by hand for each campaign | A team writes a rule on one shared profile |
| Every team had its own meaning of "inactive" | One definition for everybody |
| An A/B test was almost impossible | Both groups can come from the same profile |

![Three levels: user profiling and the customer journey map are the foundation; the CDP turns the data into one profile for each customer; user personas and campaign effectiveness are the results that teams work with](assets/solution.svg)

## Problem statement

The company had a lot of data about its customers, but it could not use this data to send the right message at the right time. The data about one customer was spread over many places, and every team described its customers in a different way. As a result, nobody could say where a customer was on the way from the first visit to a regular order, or what this customer needed next.

## Business context

This project comes from my previous role, where I led CRM. The company offered on-demand delivery to individuals and to small and medium businesses, and it reached its customers with push notifications, pop-ups and vouchers. Two large problems made this work slow and its results unclear.

![Two problems: every campaign combines data from several places by hand and arrives late; and the same customer is inactive for one team and active for another, so an A/B test is not possible. Both need one central profile](assets/before.svg)

### Problem 1: enough data, but no place to use it

Orders, app events, support tickets and accounts were all recorded, but each of them was stored in a different place. No place existed where a team could divide customers into groups and start a message for one of them.

Suppose that the CRM team wanted to reach business customers who had opened the booking screen but had not ordered. The accounts showed who was a business, the app events showed who had opened the screen, and the orders showed who had not ordered. Somebody had to collect the three parts, combine them and export a list of user IDs. For the next campaign, the same work started again. By the time a list was ready, some customers on it had already ordered.

### Problem 2: every team had its own definition of a customer

Because every list was made separately, every list also had its own rules. One team could call a customer "inactive" after 30 days, and another after 60 days. A customer whose last order was 45 days ago was then inactive for the first team and active for the second.

This made A/B testing almost impossible. A test compares two groups that are the same in everything except the message. If the groups are chosen with different rules, they are different from the beginning, and nobody can say whether the message or the choice of customers caused the result. The teams sent many campaigns, but they could hardly learn which ones worked.

Both problems have the same cause. The company had data about orders, events and tickets, but no shared view of **the customer**.

## Solution

The solution has three levels, as shown in the diagram at the top. Each one is built on the level below it:

- **The foundation is an agreement and not a technology.** User profiling defines what the company has to know about a customer. The customer journey map defines the steps of a customer and what would help at each step.
- **The customer data platform (CDP) does the work.** It collects the data, fills the profile of every customer, and starts the right message.
- **The results are used by the teams.** User personas show which kinds of customers exist. Campaign effectiveness shows which messages really help.

The order matters. A CDP without the foundation is only a large table, because nobody knows which data to collect or what to do with it.

## Foundation 1: user profiling

### What it does

User profiling is the key part of the solution. It describes every customer with the same six questions: who is it, what do they order, how do they pay, what do they do in the app, are they satisfied, and where are they now?

![Six questions about a customer, the data that answers them, and the answers for one customer called Minh; together they lead to a different decision than the orders alone](assets/profiling.svg)

The example shows why all six are needed. Minh orders less than before, so a discount seems to be the right answer. His profile, however, also contains a recent support ticket and a low satisfaction score. He may need help and not a discount.

### Approach

A useful profile does not start with the data that is available. It starts with the question of what has to be known in order to treat two customers differently, and only this information belongs in it. Every column has one definition in a shared list. This solves the second problem from the beginning, because "inactive" now means the same thing for every team. The page about [user profiling](docs/01-user-profiling.md) contains the questions and the definitions.

## Foundation 2: the customer journey map

### What it does

The map divides the path of a customer into six steps and says what would help at each of them. The profile then shows which customer is at which step. When both are put together, they lead to one action for each customer:

![The journey map shows six steps of a customer; for each step, the profile shows what is known about this customer; together they decide the action](assets/profile-and-map.svg)

### Approach

1. **List the touchpoints.** A touchpoint is a moment when the customer meets the product, such as opening the app, leaving a booking or rating a driver.
2. **Decide what would help.** For each touchpoint, choose one action and one goal that can be measured.
3. **Write each action as a journey.** A journey has a rule for who enters, a check after each message, and an exit. A customer who has already ordered therefore does not receive the next reminder.

In our case, the plan contained 15 journeys. The page about the [journey map](docs/02-customer-journey-map.md) lists all of them and shows three step by step.

## The CDP: from data to action

### What it does

The CDP fills the profile for every customer and keeps it current. When the profile shows that a customer has reached a new step of the map, the journey for this step starts without a new list.

### Technical approach

The CDP consists of two systems. We built the profile in the data warehouse, because the data was already there. The company bought Insider, a messaging tool, to choose the audiences and to send the messages.

![Overview: every night the data warehouse collects data, builds one profile per customer and finds what changed; Insider updates the audiences and sends the message; urgent events go from the app to Insider directly; one customer is followed through every step](assets/overview.svg)

1. **Collect.** Every night, the orders, app events, support tickets and accounts are read.
2. **Build a profile.** Everything that is known about one customer is put into one row. Each profile also contains one stage, for example `active` or `declining`.
3. **Find changes.** The new profile is compared with the one from the day before. Only profiles that changed are sent to Insider.
4. **Update audiences.** An audience is a rule on the profile. A customer enters or leaves it when the profile changes.
5. **Send a message.** The audience starts the journey from the map.

Some touchpoints cannot wait until the night. When a customer leaves a booking, for example, the app reports it to Insider directly, and the message is sent within minutes.

Because messages are sent automatically, a wrong profile means a wrong voucher that nobody can take back. The example therefore tests every profile before it would be sent. The page about [building the profile](docs/03-building-the-profile.md) explains the steps and the tests, and the page about [daily operation](docs/04-daily-operation.md) proposes how to run them every day.

## Result 1: user personas

A profile describes one customer, and a persona describes a group of customers who need similar things. The stage says **when** to act, and the persona says **how**. A business that sends goods every day and a person who sends a gift twice a month can both order less than before, but they need different messages.

Personas are possible only because all customers are described in the same way. In the example, two columns of the profile, the type of customer and the number of services, already divide 1,388 customers into four clear groups. The page about [user personas](docs/05-user-personas.md) shows how they are built and used.

## Result 2: campaign effectiveness

If 30 of 100 customers order after a voucher, it is not clear how many of them would have ordered anyway. The answer needs a similar group without a voucher. Before the CDP, such a group could not be found. With the CDP, both groups can come from the same profile and the same step, and they can be divided by chance.

The first test of this kind had four groups, in order to separate the effect of the message from the effect of the discount. The page about [campaign effectiveness](docs/06-campaign-effectiveness.md) explains the method, the test and its limits.

## Results and limits

The daily profiles ran in production and replaced the lists for in-app messages and vouchers:

| | Before | After |
|---|---|---|
| Find a group of customers | Combine several sources by hand, for each campaign | A rule on one profile, without SQL |
| Keep it current | The list never changed | It changes every day with the profiles |
| Meaning of "new" or "inactive" | Different in each list | One shared stage for each customer |
| A/B testing | Almost impossible, because the groups were not comparable | Possible, because all groups come from the same profile |
| Vouchers | Large waves in busy seasons | Linked to a moment, such as an abandoned booking |

I am glad about what changed, but the work was not complete. Three points were still open:

- The team designed 15 journeys, but not all of them were live. Some waited for the data they needed.
- The first [test with four groups](docs/06-campaign-effectiveness.md#an-example-is-it-the-message-or-the-discount) included 440 valuable customers who had almost stopped ordering. This is a small number, so it can show only a large effect.
- Data about delivered and opened messages was not yet brought back from Insider.

## Go deeper

| Level | Page | Question it answers |
|---|---|---|
| Foundation | [1. User profiling](docs/01-user-profiling.md) | What do we have to know about a customer? |
| Foundation | [2. The customer journey map](docs/02-customer-journey-map.md) | What does a customer need at which step? |
| CDP | [3. Building the profile](docs/03-building-the-profile.md) | How do six tables become one correct row for each customer? |
| CDP | [4. Daily operation](docs/04-daily-operation.md) | How should this run every day without sending a mistake? (A proposal) |
| Results | [5. User personas](docs/05-user-personas.md) | Which kinds of customers do we have? |
| Results | [6. Campaign effectiveness](docs/06-campaign-effectiveness.md) | Which messages really help? |
| All levels | [7. Rules for messages](docs/07-message-rules.md) | Who decides what may be sent, and how often? |

## Run the example

```bash
pip install duckdb pyyaml
cd customer-data-platform
python run.py
python mutation_check.py
```

The first command builds the profiles for two days, tests them and prints the changes. The second removes one correction at a time and shows that a test notices it. The code was written from scratch on synthetic data and contains no production code, schema or data.
