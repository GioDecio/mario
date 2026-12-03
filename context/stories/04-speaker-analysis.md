# 04: Speaker analysis via the Claude API

**Status:** not started (rough, refine before starting)
**Exam domains:** prompt engineering and structured output; agentic architecture and orchestration

As a user, I give a video id and its participants and get back who speaks when,
and how much each participant speaks, in seconds and percentage.

## Acceptance criteria
- `POST /analysis` takes a video id and participants (`id`, `name`, `role`), with
  at least two participants, unique ids and exactly one host
- Claude attributes speaker turns via tool use; the output is validated with
  Pydantic (known participant ids, valid segment indexes)
- Python computes speaking time and percentages; the model does no arithmetic
- Time per turn is the next turn's start minus this start, never a sum of
  `duration` (snippets overlap)
- No test calls the Anthropic API: the client is mocked
- Claude can mark a turn as `unknown` speaker instead of guessing; unknown time
  is reported separately in the result
- Each turn carries `evidence` (the cue used, e.g. a name in third person or a
  hand-over like "Jonathan has a...") and a `confidence` level
- Short interjections may be misattributed; accuracy is judged on speaking-time
  percentages within a tolerance, not turn by turn

## Notes from a manual test (MCP, `xdmdGTrJ2nI`)
Asked in Claude Code to attribute statements to each guest: Claude found cues
for 6 passages and explicitly reported 7 passages with no cue. Captions do not
separate speakers; `>>` marks some changes. Cues are indirect (third-person
names, biographical references, hand-overs).

## Tasks (rough)
- [ ] Models: `Participant`, `Role`, `AnalysisRequest`, `SpeakerTurn`,
      `SpeakerAttribution`, `ParticipantStats`, `AnalysisResult`
- [ ] Prompt with the compact transcript; tool `record_speaker_turns`
- [ ] Pure calculation function from turns and segments to stats
- [ ] `POST /analysis` endpoint and tests
