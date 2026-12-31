# 1. UX and UI design

The portal is used by people who run interviews and surveys next to their normal work. The user interface (UI) therefore follows the order of that work, and each screen has one task. This page first shows the path of a researcher through the portal (UX), and then the UI of the two most important screens. The pictures are redrawn in the style of this repository and contain invented content.

![Screens of the portal: records, interview and project for interviews; question builder and survey analysis for surveys; both paths end in one store of findings](../assets/screens.svg)

## Records: start with a recording

The first screen lists all interviews and has one main action, which is to add a new one. The researcher drops an audio or video file on the page, and the portal does three things in a row: it transcribes the recording, divides it into sections, and writes a summary.

This takes several minutes, so the screen shows which step is running and how far it is. The transcript is saved as a draft before the LLM starts. If the summary then fails, the portal says exactly which part is missing, and the researcher can create that part again without uploading the file a second time.

The list can be filtered by person, status, product and format, and searched by title and summary. When several interviews belong together, the researcher selects them in this list and creates a project.

## Interview: read, ask and mark

![Interview screen: the conversation, the same conversation in sections, the summary with a question box, and a panel for quotes and findings](../assets/screen-interview.svg)

This screen shows the same interview at three levels of detail, next to each other:

1. **The conversation** contains the original words. It can be searched, and it is the only place from which evidence is taken.
2. **The sections** contain the same conversation, divided into topics and without filler words. This version is faster to read.
3. **The summary** describes the participant and lists the main points. Below it, the researcher can ask questions about the interview.

An answer from the LLM is useful only if it can be checked. The researcher can therefore ask for the source of an answer, and the portal jumps to the passage in the conversation and highlights it.

The fourth part, called Studio, opens only when it is needed. Here the researcher turns a selected quote into a finding, adds a topic and a note, and sends it for approval. Colleagues can also comment on a passage.

## Project: compare many interviews

![Project report screen: the research question, a card for each person, a journey of four steps with the number of interviews, the differences and the opportunity](../assets/screen-report.svg)

A project groups the interviews that belong to one research question. The upper part shows how far the work is: the number of interviews, transcripts, findings and approved findings.

The report is always arranged in the same way, so that a reader who knows one project can read all others. It starts with the question and the people, continues with what they have in common, and ends with the differences and the opportunity. Below the report, each finding has a link to the interview it comes from. The page about [combining](03-combining.md) explains how the report is created.

## Surveys: from a question to a draft

The survey path has two screens. In the **question builder**, the researcher describes the goal of the survey, and the LLM suggests questions. It prefers questions from the question bank, and it is told not to ask again what the store already knows. The finished survey is exported to the separate tool that sends it to users.

In the **survey analysis**, the researcher imports the answers. The screen shows the share of each answer, how many answers are missing, and a table that compares two questions. A draft of the finding appears last, after the numbers on which it is based.

## Design rules behind the UI

| Rule | Where it can be seen |
|---|---|
| The source is always close to the conclusion | Three versions of one interview on one screen, and a link from every finding to its interview |
| The LLM fills in, the person decides | Every text from the LLM can be edited, and approval is a separate button |
| Long work must not be lost | Progress for each step, a saved draft, and a clear message about what is missing |
| Rare actions stay out of the way | Quotes, findings and comments open in a side panel |
