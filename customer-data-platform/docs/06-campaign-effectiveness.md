# 6. Campaign effectiveness

A campaign can look successful without having any effect. If 100 customers receive a voucher and 30 of them order, it is tempting to say that the voucher brought 30 orders. However, some of these customers would have ordered anyway. This page explains how the central profile makes it possible to measure the real effect.

## Three questions, in this order

![Campaign effectiveness: customers of one persona and one step are divided by chance into a group with a message and a group without; their orders are compared, and the result decides whether the journey is kept, changed or stopped](../assets/effectiveness.svg)

| Question | What is measured | What it does not show |
|---|---|---|
| Did the message arrive? | Delivered and opened messages | Whether the customer did anything |
| Did the customer act? | Sign-ups, orders, order value | Whether the customer would have done it anyway |
| Did the customer act **because of** the message? | The difference to a group without a message | Whether the effect lasts |

Only the last question shows the effect of a campaign. It needs a second group that is similar in everything except the message.

## Why this was not possible before

Before the CDP, every list had its own rules, so two groups were already different before the test began. The central profile solves this problem in three ways:

1. **The same rule for everybody.** Both groups come from the same profile, the same stage and the same persona.
2. **A division by chance.** Because all customers of the audience are known, they can be divided at random.
3. **The same measurement.** The orders of both groups are counted with the same definition.

## An example: is it the message or the discount?

The journey for customers who order less contains a message and a discount. If these customers order again, which of the two was the reason? This matters, because a message costs almost nothing and a discount costs money.

A normal test with two groups cannot answer the question. The team therefore used four groups, which is called a 2×2 test:

| | No message | Message |
|---|---|---|
| **No discount** | Group 1: nothing | Group 2: only the message |
| **Discount** | Group 4: only the discount | Group 3: both |

The groups are compared as follows:

- **Effect of the message:** group 2 compared with group 1.
- **Effect of the discount:** group 4 compared with group 1.
- **Do they help each other?** The message may work better together with a discount. To find out, the effect of the message is calculated once with and once without the discount, and the two results are compared.

The test did not include everybody in this journey. It used the most serious cases: 440 valuable customers who had almost stopped ordering. All of them had recently opened the screen for the recipient, which shows that they still needed a delivery. The test ran for 7 days and measured the number and the value of orders.

**The result is not reported here.** The four groups were fixed before the test started. A strong conclusion also needs groups that are divided by chance, so this should be the first thing to check in any repeat of the test.

**What the test can and cannot show:** each group had only about 110 people, so only a large effect can be seen. The result was used to plan the next test and not as a final answer.

## What happens with the result

Every result leads to one of three decisions. A journey that works is kept. A journey that works only for one persona is limited to this persona. A journey without an effect is changed or stopped, because each unnecessary message makes the customer less willing to read the next one.

**What was still missing:** delivered and opened messages were not yet brought back from Insider to the warehouse. The first question therefore had to be answered in Insider, and the other two in the warehouse.
