# 5. Decisions and trade-offs

The table lists the main decisions behind Insight Hub. For each one, it names the alternative that was rejected and the cost that was accepted.

| Decision | Chosen | Rejected | Cost accepted |
|---|---|---|---|
| What is stored | One conclusion with its evidence | A collection of transcripts | Somebody has to write and check each conclusion |
| Who decides what is true | An LLM drafts, a person checks | An LLM publishes its own summary | A finding appears later |
| What counts as evidence | The exact words of the participant, or a counted number | A summary | The quote has to be selected by hand |
| How interviews are combined | A fixed structure with people, journey, differences and opportunity | A free summary of all interviews | A result that does not fit the structure can be missed |
| How long recordings are kept | They are deleted after a fixed period, and the transcript stays | Keeping all audio | Nobody can listen to an old interview again |
| Access for the assistant | The assistant uses the token of the person who asks | One account for the assistant | Each person has to connect the assistant once |

One idea connects these decisions: a finding is useful only if a reader can see where it comes from. This is why evidence is required, why a person checks every draft, and why the store holds conclusions and not only recordings.
