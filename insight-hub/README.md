# Insight Hub: one place for what users tell us

## Problem statement

Users explain their behavior in interviews, surveys and other feedback, but this information was spread over recordings and slides. A team that wanted to know why a number had changed could not find what users had already said about it. The company needed one place that collects this feedback, checks it, combines it, and makes it easy to use again.

## Business context

Insight Hub is part of an internal web portal called Insight Zoo at a fintech company. The portal is in use and requires a company account. The other two data layers help people find a number: [Analytics Space](../analytics-space/) is for growth teams who explore, and the [Semantic Layer](../semantic-layer/) is for product owners who need one number. Both groups then ask why the number looks the way it does, and Insight Hub answers this question.

Before the portal existed, a one-hour interview took several hours to transcribe by hand, and the conclusions were put in slides. Once a presentation was over, the conclusion was hard to find again, and nobody could see which words of a user stood behind it.

## Technical solution

A place to store recordings would not have solved this problem, because people would still have to listen to them. The portal therefore covers the whole path from a recording to a conclusion. The LLM does the slow work of transcribing, sorting and drafting, and a person decides what is true.

![Architecture: interviews, surveys and analyses are drafted by an LLM and checked by a person, then stored as findings; the findings are used in project reports, by the assistant and when a new survey is written](assets/architecture.svg)

The result is always the same kind of record, called a finding. A finding is one conclusion with its evidence, its source and the name of the person who checked it. The path has three parts, and each one has its own page.

### 1. UX and UI: the evidence stays next to the conclusion

A researcher works on one interview in a single screen. The original conversation is on the left, a version divided into topics is in the middle, and the summary is on the right. The researcher can therefore check a sentence of the summary without leaving the page.

![Interview screen: the conversation, the same conversation in sections, the summary with a question box, and a panel for quotes and findings](assets/screen-interview.svg)

*Redrawn with invented content. The page about [UX and UI design](docs/01-ux-ui-design.md) shows the rest of the interface.*

### 2. Each type of feedback is processed in its own way

An interview is audio and must first become text, while a survey is a table and must first be counted. An LLM reads the prepared material and writes a draft, using only what is in the source. A person then compares the draft with the source and chooses the exact quote or number as evidence. The page about [processing](docs/02-processing.md) explains each step and the instructions that the LLM receives.

### 3. Findings are combined step by step

One interview is only one opinion. The portal first combines all interviews of a project in a report, which shows what the participants have in common and where they differ. Interviews, surveys and analyses then meet in one store, because they have the same structure. Finally, a finding can be placed next to the number for the same segment. The page about [combining](docs/03-combining.md) explains these levels with one example.

## Results and limits

| Before | After |
|---|---|
| Interviews were transcribed by hand | Transcripts are created automatically, with the speakers separated |
| Every interview was read alone | A project report compares all interviews of a project |
| Conclusions stayed in slides | About 140 findings are stored in one place, with evidence, source and reviewer |
| The wording of a survey question changed each time | A question bank keeps it the same, so that two surveys can be compared |

These limits remain in the current version:

- **There is no screen for browsing all findings.** People see findings in a project or ask for them through the AI assistant.
- **A finding from an interview does not carry its segment.** The segment is saved with the interview and is not copied when the finding is approved, so the link to the number is shown only in the example here.
- **A finding shows that an experience exists, but not how common it is.** It has to be tested before a team acts on it.

## Run the example

```bash
pip install duckdb pyyaml
python insight-hub/examples/insights/answer.py
```

The script answers one question on synthetic data: why are bank top-up users less active? It returns the number together with the reviewed findings for the same segment.

## Go deeper

| Document | Covers |
|---|---|
| [UX and UI design](docs/01-ux-ui-design.md) | The path of a researcher through the portal, the interface, and the design rules |
| [Processing](docs/02-processing.md) | From a recording or an answer table to a checked finding |
| [Combining](docs/03-combining.md) | From one interview to a project, to all methods, to the number |
| [Architecture](docs/04-architecture.md) | The parts of the portal, a request from login to finding, and who may see what |
| [Decisions](docs/05-decisions.md) | What was chosen, what was rejected, and what it costs |

The code runs on synthetic data and contains no production code.
