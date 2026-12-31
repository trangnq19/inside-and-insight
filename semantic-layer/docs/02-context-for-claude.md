# 2. Context for Claude

A formula tells Claude how to calculate a number, but not when the number is the right one. Claude therefore receives more than the [metric registry](01-metric-registry.md). This page explains the three kinds of context, how they differ, and what Claude does with them before it answers.

![Context for Claude with a feedback loop: the metric registry, the knowledge base and the working rules guide Claude; corrections and missing metrics are collected, a person finds the cause, and the right part of the context is updated and tested](../assets/context.svg)

## The three kinds of context

In production, the knowledge base is a set of eight Markdown files about business terms, known problems in the data, earlier findings, the choice of tables and sample questions. A keyword search returns the few sections that match a question, so Claude does not have to read everything. The table compares the three kinds:

| | Metric registry | Knowledge base | Working rules |
|---|---|---|---|
| Question it answers | How is this number calculated? | What does this word or pattern mean? | What should Claude do now? |
| Example | `active_accounts` = `COUNT(DISTINCT account_id)` with fixed filters | "Active" and "open" are different states of an account | Ask back if a word has two meanings |
| Format | YAML with fixed fields | Markdown, one topic under each heading | Written instructions |
| How Claude gets it | Looks up the metric by name | Searches by keyword and reads the best sections | Reads it at the start |
| Can a program check it? | Yes, it is turned into SQL and tested | No, a person reviews it | Partly, with test questions |

The difference matters when two sources disagree. The registry is a contract and decides the number, while the knowledge base only explains it. A new piece of information goes into the registry if it changes a calculation, into the knowledge base if it changes an interpretation, and into the working rules if it changes what Claude should do.

The system does not use a knowledge graph. Each metric already names its table and its allowed dimensions, so one lookup is enough for most questions. A graph would be worth its extra maintenance if questions had to follow several links in a row, for example from a campaign to a metric to all the tables behind it.

## What Claude does before it answers

Correct definitions are necessary, but a question in plain words can still be unclear. The guide therefore asks Claude to follow four steps.

First, Claude works out what the person wants to count, for which period and for which group. If a word has several meanings that lead to different numbers, Claude asks which one is intended. Next, it shows a short summary of the request and waits for the person to agree. After that, it reads the data through MCP. Finally, it compares the result with a second source or a second way of counting. If the two do not agree, Claude does not return the number and looks for the reason first.

These steps make the answer slower, but they keep a wrong number from reaching a report.

Even with these steps, the context can be wrong or incomplete. The next page explains how it is [corrected over time](03-feedback-loop.md).
