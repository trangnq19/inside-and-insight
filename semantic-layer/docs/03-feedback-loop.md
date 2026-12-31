# 3. Feedback loop

A fixed context becomes outdated, because definitions change and people ask questions that nobody expected. The feedback loop turns these cases into improvements. It has three steps, shown in the lower part of the diagram.

![Context for Claude with a feedback loop: the metric registry, the knowledge base and the working rules guide Claude; corrections and missing metrics are collected, a person finds the cause, and the right part of the context is updated and tested](../assets/context.svg)

**First, collect the signals.** There are three of them: a person says that an answer is wrong, a question has no matching metric, or the comparison with a second source does not agree. A person who simply stops asking gives no signal, so silence does not mean that the answer was right.

**Next, find the cause.** The same wrong answer can have different causes, and each cause belongs to a different part of the context:

| What went wrong | Example | Where it is corrected |
|---|---|---|
| The rule is wrong or outdated | A new transaction type is missing from the filter | Metric registry |
| No rule exists | Several people ask for a number that has no metric | Metric registry, as a new entry |
| The meaning was misunderstood | "Active" was read as "open" | Knowledge base |
| The behavior was wrong | Claude answered without asking which meaning was intended | Working rules |

**Finally, update and test.** A person approves the change, because a wrong correction would affect every later answer. The case is added to the test questions, and all of them run again before the new version is published. A correction can therefore not break an older answer without being noticed.

One example from production shows the manual version of this loop. A colleague asked how many people who entered the product also made a transaction on the same day, and the existing definitions could give only an approximate answer. A review on the next day named the missing definition, and it was later added to the YAML file.

## What works today and what does not

The steps above describe the complete loop, but only a part of it runs without a person:

| Step | In the analysts' workspace | In the assistant for product owners |
|---|---|---|
| Collect signals | Automatic: questions, corrections and errors are logged | By hand: a person has to report a wrong answer |
| Find the cause | By hand. A daily review has been designed, but it has not produced a result so far | By hand |
| Update and test | A person approves the change, and the test questions run again | The same |

The first improvement would be a simple way for a product owner to mark an answer as wrong. Without it, the loop learns only from people who take the time to complain.
