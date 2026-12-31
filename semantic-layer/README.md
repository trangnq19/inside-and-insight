# Semantic Layer: one definition for each metric, so Claude gives everyone the same number

## Problem statement

A product owner often knows exactly which number is needed, for example the number of active accounts last month. Building a pivot for one number takes too many steps, and waiting for an analyst takes too long, so asking Claude in plain words is the natural choice. An assistant that can read the data warehouse will almost always return a number, but it does not know which definition the company uses. Two people can therefore ask the same question and receive two different answers, and both answers will look equally certain.

## Business context

Claude can reach company data through MCP (Model Context Protocol), a standard way to connect an AI assistant to other systems. This connection solves the problem of access, but it does not solve the problem of meaning. A word such as "active account" can describe an account with a transaction this month or an account that is still open, and the two numbers are far apart.

Before this work, the correct meaning of each metric lived in the queries and in the memory of a few analysts. A colleague who asked Claude had no way to know that a choice had been made, or which one.

## Technical solution

A semantic layer is the place that translates business words into exact rules for reading the data. This one writes down each metric once and gives Claude the same definition that the analysts use. The definitions are stored in YAML, a plain text format that both people and programs can read. A script then copies them into the guide that Claude reads before it looks for data. When someone asks a question, Claude finds the agreed definition, reads the data through MCP and checks the result before it answers.

![Flow: metrics are written once in YAML and synchronized into a guide for Claude; a colleague asks a question; Claude confirms the meaning, reads the datamart through MCP and checks the number before it answers](assets/architecture.svg)

This is one of three data layers built on the [product datamart](../product-datamart/). The datamart provides correct rows, and this layer decides how the rows are counted. The next sections describe its three parts, and each part has a page with the details.

## The three parts

**The metric registry holds the rules.** Each metric has one entry in YAML with its meaning, table, formula and filters. The entry points to a table in the datamart, and a program turns it into SQL. In production, 77 metrics are kept in this way. See [metric registry](docs/01-metric-registry.md).

**The context helps Claude use the rules correctly.** In addition to the registry, Claude receives a knowledge base, which explains words and known data problems, and working rules, which say when to ask back and how to check a result. See [context for Claude](docs/02-context-for-claude.md).

**The feedback loop keeps both of them correct.** When an answer is wrong or a metric is missing, a person finds the cause, corrects the right part and adds a test. See [feedback loop](docs/03-feedback-loop.md).

## An example: "How many active accounts did we have in June?"

This question looks simple, but it has two possible meanings. In the synthetic data, 900 accounts exist, while only 391 of them had a counted transaction in June. An assistant without a definition could return either number.

With the semantic layer, the definition of `active_accounts` says that an account is active when it has at least one counted user action in the month. The answer is therefore 391, and the person also receives the definition behind it. If a colleague asks the same question the next day, the answer is the same.

## Why this does not replace Analytics Space

Claude can answer many questions, so it is fair to ask why a pivot is still needed. The two data layers serve people in different situations, and for this reason they also work differently underneath:

| | Semantic Layer with Claude | [Analytics Space](../analytics-space/) |
|---|---|---|
| Typical user | A product owner | A business growth team |
| Starting point | The person knows which number is needed | The person is still looking for a pattern |
| Way of working | One question in plain words | Many views, one after another, by dragging fields |
| When the number is calculated | When the person asks | Once a day, in advance |
| Technology | YAML definitions, MCP and Claude | Cube files and a lookup in the browser |
| Main limit | An unclear question needs a confirmation first | Up to 3 fields at once |

Having two data layers also has a cost. Each one currently keeps its own rule for active users, so a product owner and a growth team can still bring two different numbers to the same meeting. Moving both to one definition is the most important next step.

## Results and limits

The analyst no longer has to be present for a simple question, and the definition travels with the number. Four limits remain:

- Claude confirms and checks a request because written instructions tell it to. Code does not enforce this, unlike the rules in `semantic.py`.
- The [feedback loop](docs/03-feedback-loop.md) still depends on a person who reports and corrects a mistake.
- Some questions need the whole history of each person, such as "Where did our new account owners come from?" This path cannot answer them, so they still go to an analyst.
- This folder contains the definitions, the program that writes the SQL and the checks. It does not contain the MCP connection or the guide for Claude, because both belong to the company's systems.

## Run it

```bash
pip install duckdb pyyaml
python semantic-layer/run_golden.py
```

The command builds the small datamart, calculates each metric from its YAML definition, and confirms that unsafe requests are refused.

## Go deeper

| Document | Covers |
|---|---|
| [Metric registry](docs/01-metric-registry.md) | The link to the datamart, one entry, the SQL it becomes, and how copies stay in sync |
| [Context for Claude](docs/02-context-for-claude.md) | Registry, knowledge base and working rules, and why there is no knowledge graph |
| [Feedback loop](docs/03-feedback-loop.md) | How mistakes lead to corrections, and what is still done by hand |

The code and data here are synthetic. The number of metrics and test questions describes the real system.
