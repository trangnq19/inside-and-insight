# 2. Processing: from raw feedback to a finding

This page follows one piece of feedback from the moment it enters the portal until it is a checked finding. Interviews, surveys and analyses are prepared differently, because an LLM can read text and small tables, but it cannot be trusted to count.

![Processing: interviews are transcribed and read by an LLM, survey answers are counted by code and described by an LLM, analyses arrive as conclusions; a person checks each draft](../assets/research-flow.svg)

## Interviews

### Step 1: audio becomes text

![Audio pipeline: direct upload, split long audio, signed link, transcription with speaker separation, segments joined and saved as one draft](../assets/audio-pipeline.svg)

A recording of one hour is too large and takes too long for a single request to the API. Three choices solve this problem:

- **The browser sends the file directly to the file storage,** because the API accepts only a few megabytes per request.
- **A recording of more than eight minutes is cut into parts of eight minutes,** because a function on the server may run for only five minutes. Two parts are transcribed at the same time, and a failed part is tried again.
- **The transcription service reads the file through a signed link** that expires after one hour, because recordings are private.

The service marks who is speaking. The parts are then joined and saved as a draft. The recording is deleted automatically after two days, and only the text remains.

### Step 2: text becomes readable

A spoken conversation is hard to read, so an LLM edits it lightly. It corrects spelling, removes filler words and divides the conversation into topics. It must not summarize, and it must not change the order or add anything. Long transcripts are edited in parts of about 14,000 characters. The original text is kept next to the edited one.

### Step 3: readable text becomes a draft

The LLM reads the original transcript and writes a summary. Its instructions prevent the mistakes that are typical for interviews:

| Possible mistake | Instruction |
|---|---|
| The interviewer is described instead of the participant | First find out who asks and who answers, then describe only the person who answers |
| The summary is too general | Write 5 to 8 points, each with a label of a few words and a short quote if there is one |
| Something is added that nobody said | Use only information from the transcript |
| The recording was unclear | Add a note that the transcript needs a review |

When the researcher asks a question about the interview, the same rule applies. If the interview does not cover the topic, the LLM has to say so. On request, it also finds the one or two exact passages that support its answer.

### Step 4: a draft becomes a finding

A summary is not evidence. The researcher selects the exact words in the transcript, gives them a topic, and sends them as a finding. A manager compares the conclusion with the quote and approves it. Only then does the finding enter the store, with the quote, the interview, the participant's alias and the name of the manager.

## Surveys

A survey arrives as a table with one row for each respondent and one column for each question.

1. **Code counts the answers.** For each question, it calculates the share of each answer and the number of missing answers. A column with many different texts is treated as an open question, and only a few examples are shown.
2. **Code compares two questions.** A cross-tab shows, for example, whether new and returning users chose different answers.
3. **The LLM describes the finished numbers.** It receives the counts and not the task of counting. It writes 4 to 6 observations, each with its number, is told not to guess motives, and adds a warning when the sample is small.
4. **A person edits the text and saves it** together with the counts as evidence. Unlike an interview quote, it does not need a second person, because the counts can be checked by anyone.

One type of question still needs care. When respondents can choose several answers, the survey tool puts all of them in one cell, and the portal counts each combination as one answer.

## Analyses

An analysis already contains a conclusion and a number, so nothing has to be extracted. An analyst enters it, or sends it from a chat with Claude. A manager's entry is stored directly, and an entry from anybody else waits for approval.

## The record

All three paths end in the same record. This is one row from the synthetic store, [`insights.json`](../examples/insights/insights.json):

| Field | Value | Why it exists |
|---|---|---|
| `statement` | People who top up from a bank stop when the transfer takes more than a few seconds to show up. | A conclusion, not a topic |
| `evidence` | 4 of 9 interviewed bank users described a top-up they believed had failed. | Required. Shows how much stands behind the statement |
| `quote` | "I sent the money and nothing changed on screen, so I thought it failed and did not try again." | The participant's words, not a summary |
| `source_ref` | interview round 3, participant 7 | Can be traced back |
| `confidence` | medium | Nine interviews, not a measurement |
| `validated_by` | research lead | Empty means never returned |
| `segment` | `rail=bank` | The link to the datamart, used in [combining](03-combining.md) |
