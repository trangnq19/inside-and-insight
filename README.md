# Inside and Insight

*From data architecture to insight applications*

**When a number drops, a product team asks three questions: how many, which users, and why?** I care a lot about these three questions, because I have seen good teams argue about a number for an hour and never reach the third one. This repository shows how we try to answer all three at a fintech company, with a synthetic example that you can run.

![Three questions about one drop: the product owner asks how many users were active and the Semantic Layer answers; the growth team asks which users were lost and Analytics Space answers; both ask why and Insight Hub answers with research; the product datamart is the foundation](assets/three-questions.svg)

In this example, the teams learn that they lost bank top-up users, and that some of these users believed their transfer had failed. It is not the final answer, but it is a good place to start testing.

## Problem statement

Before this system, each of the three questions was hard to answer:

| Question | What happened before | What happens now |
|---|---|---|
| **How many?** | Two reports gave two different numbers | 77 metrics are defined once, and Claude looks up the definition before it answers |
| **Which users?** | An analyst wrote a query, and the team waited | The team explores alone, and the answers are calculated in advance every day |
| **Why?** | The reason was in an old slide that nobody could find | About 140 findings are stored in one place, each with its evidence |

## Business context

The company has several payment products, and many teams look at the same users every day. The teams do not work in the same way. A product owner knows which number is needed. A growth team does not know yet what it is looking for, so it has to explore. One tool could not serve both.

The raw data made it harder. It was built to record payments and not to describe people. Every analyst had to interpret it again, and small differences between their queries led to different numbers.

## Technical solution

The system has four parts. The first one prepares the data, and each of the others answers one question:

1. **[Product Datamart](product-datamart/): prepare the data.** It corrects the payment records once and turns them into a monthly history of each person. It consists of 67 tables that are built every day.
2. **[Semantic Layer](semantic-layer/): how many?** Each metric is written once in a shared file. Claude uses this file to answer a question in plain words.
3. **[Analytics Space](analytics-space/): which users?** People drag fields into a table. Every combination of up to three fields is already calculated, so the answer appears without a new query.
4. **[Insight Hub](insight-hub/): why?** Interviews and surveys become short findings. An LLM writes the draft, and a person checks it against the words of the user.

<details>
<summary><b>For engineers: how the parts are connected</b></summary>

![Technical architecture: Airflow builds the datamart in BigQuery; the cube build writes stored answers for a browser lookup; a metric registry and other context guide Claude, which queries through MCP; checked findings from qualitative data are stored in Postgres and served by an API](assets/architecture.svg)

`BigQuery SQL` · `Airflow` · `Python` · `TypeScript / React` · `Express` · `Postgres` · `Vercel` · `MCP`

</details>

## Try the example

```bash
pip install -r requirements.txt
python insight-hub/examples/insights/answer.py   # a number and a reason for the same question
python product-datamart/run.py                   # build the tables and run the tests
```

## What I am still working on

The system is useful today, but it is not finished. These are the parts that I would like to improve:

- **Not every part uses the shared definition.** Analytics Space and the fixed dashboard still count active users with an older rule.
- **Wrong answers are corrected by hand.** Only a part of the feedback loop runs automatically.
- **A reason is not a proof.** Interviews show that a problem exists, but not how common it is. It still has to be tested.

---

Thank you for reading. I am **Trent Nguyen**, and I work on product growth and analytics. If you have solved one of these problems in a better way, I would be happy to learn from you: please [open an issue](../../issues). My other project here is the **[Customer Data Platform](customer-data-platform/)** from my previous role.
