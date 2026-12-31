# 4. Architecture

Insight Hub stores recordings, transcripts and findings, and some of them contain personal information. This page explains which parts the portal consists of, how a request moves through them, and who may see what.

## The parts and the reasons for them

| Part | Choice | Why |
|---|---|---|
| Front end | React and TypeScript, one page application | Interviews, surveys and findings share one login and one navigation |
| API | Express, deployed as one serverless function | One code base for every route; it costs nothing while nobody uses it |
| Database | Postgres for users, projects, surveys, interviews and findings | Findings are added one at a time and have to be searched |
| Files | Object storage with links that expire | Recordings are too large for a request to the API |
| Speech-to-text and LLM | External services, called by the API | They create the transcript and the draft of a finding |
| Assistant | An MCP server with a few read tools | People can search findings in plain words, with their own access rights |

## How a request moves through the system

![Request flow: the viewer logs in and receives a session; each request for findings is checked for role and feature before the database is read](../assets/request-flow.svg)

A viewer first receives the empty page, which contains no data. After the login, every request carries a token. The API checks this token, the role of the person and the part of the portal that is requested before it reads the database.

## Who may see what

Access is decided in two steps. The role says what a person may do, and the feature list says which parts of the portal the person may open:

| Dimension | Values | Used for |
|---|---|---|
| Role | admin, manager, member | Actions such as approving a finding from an interview |
| Feature | One setting for each part, such as research or interviews | Opening this part of the portal |

Features are stored for each person. A stakeholder can therefore read findings without seeing the original interviews.
