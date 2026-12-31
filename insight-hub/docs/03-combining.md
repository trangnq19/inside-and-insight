# 3. Combining findings

A single quote is easy to believe and easy to overrate. Its value becomes clear only when it is compared with other interviews, with other methods and with numbers. This page explains how the portal combines evidence on four levels, and what is lost on each of them. All examples use synthetic data.

![Four levels: quotes of one interview become findings, interviews of a project become a report, all methods meet in one store, and a finding meets the number for the same segment](../assets/combine.svg)

## Level 1: one interview

A person often returns to the same topic several times during an interview. The LLM gives each point of the summary a short label, and the researcher selects the exact words that support it. Each finding contains one conclusion, so that it can later agree or disagree with a finding from another interview.

## Level 2: all interviews of one project

The LLM receives the transcripts of all interviews in the project, together with the research question. Every transcript has a number, and each longer one is shortened to the same length, so that a talkative participant does not outweigh the others. The LLM fills in a fixed structure instead of writing free text:

| Part | Content | Rule for the LLM |
|---|---|---|
| People | Context, goal, main problem and one quote | One card for each interview. With more than ten interviews, similar people are grouped into at most eight cards |
| Journey | Four steps in the order in which they happen, each with a problem and a need | Each step names how many interviews mention it, and each quote names its interview |
| Differences | What participants disagree about, or what is surprising | Leave it empty if there is nothing |
| Opportunity | What the product could try | Only what follows from the interviews |

People and journey answer different questions. The people cards keep each participant visible, while the journey shows what they share. The part about differences is asked for separately, because a summary otherwise tends to make all participants sound alike.

In the example, nine people who top up from a bank were interviewed:

| Step | Problem | Interviews |
|---|---|---|
| Decide to save | Needs a reminder of the goal | 7 of 9 |
| Send the money | Has to copy the transfer details | 6 of 9 |
| **Wait for the balance** | **Sees no change and believes that the transfer failed** | **4 of 9** |
| Come back | Has no reason to open the app | 3 of 9 |

The most frequent problem is not automatically the most important one. Four people had trouble while waiting, but this is the step where they gave up. The differences add another detail: some participants already knew that a transfer takes a minute, and they were not worried. The problem may therefore be the missing message and not the waiting time.

The report can then be saved as a finding of its own. If a manager saves it, it enters the store directly. If somebody else does, it waits for approval.

**What to check:** the LLM estimates the number of interviews for each step, and code does not count them. Before a report is used for a decision, somebody has to compare these numbers with the quotes. In a project with many interviews, the end of a long transcript may also be missing.

## Level 3: interviews, surveys and analyses

The three methods answer different questions. An interview explains how something happens, a survey shows how often people say it, and an analysis shows what they do. They can be compared because all of them are stored as the same record:

| | Interview | Survey | Analysis |
|---|---|---|---|
| Example | Believed that a top-up had failed | Opened an account for one occasion | Bank users return less often than wallet users |
| Evidence | Exact quote | Share of answers | Number and period |
| Good for | A possible reason | The size of an opinion | The size of a behavior |
| Cannot show | How common it is | What people really do | Why they do it |

The portal does not merge two findings into one. If they agree, the reader sees two separate sources for the same conclusion. If they disagree, both remain visible, and the first step is to check whether they describe the same group and the same period.

The store is also used before new research starts. When somebody writes a survey, the LLM first receives the most relevant existing findings, and it is told to ask only for what is missing. In this way, each round of research builds on the previous one.

## Level 4: a finding and a number

A finding is useful next to a number only if both describe the same group of users. In this repository, the segment field makes this connection. It has the form `dimension=value`, and the names come from the [dimensions file](../../semantic-layer/dimensions.yaml) that the metrics use:

| Segment on the finding | How the datamart finds these users |
|---|---|
| `rail=bank` | `txn_type = 'deposit_bank'` |
| `rail=wallet` | Every other transaction type |
| `lifecycle=new` | The first active month is this month |
| `all` | No filter, because the finding is about everyone |

In the example, active bank top-up users fell from 186 in May to 170 in June, while wallet users moved from 438 to 440. The change is therefore limited to `rail=bank`. The store holds two findings for this segment: the analysis which shows that bank users return less often, and the interview finding about top-ups that seemed to fail. The script [`answer.py`](../examples/insights/answer.py) returns the number and both findings together, and it refuses to start if a finding uses a dimension that the datamart does not have.

What to do next depends on which evidence exists:

| Number | Finding | What it means | Next step |
|---|---|---|---|
| Shows a change | Offers a reason for the same segment | A hypothesis | Test it, for example with an experiment |
| Shows a change | None | The reason is unknown | Plan interviews with this segment |
| No change, or not measured | Describes a problem | The size is unknown | Measure how many users are affected |
| Contradicts the finding | Contradicts the number | They may describe different groups | Check the segment and the period first |

Even when both agree, this is not proof. Nine interviews show that an experience exists, but not how common it is.

**What production does not do yet:** the segment of a participant is saved with the interview, but it is not copied to the finding when a manager approves it. The list of segments also does not match every dimension of the datamart. Until this is solved, a person has to make the connection on level 4.
