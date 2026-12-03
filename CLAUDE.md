# mario

## Project
Analyses how much an interviewer speaks vs their guest in a YouTube interview.
Claude attributes speaker changes in the transcript; all arithmetic
(durations, percentages) is done in Python, never by the model.

## Project context
Planning lives in `context/`.
- `context/stories/NN-name.md`: one file per story, with status, acceptance
  criteria and task checklist
- `context/current_story.md`: imports the story being worked on now
- `context/decisions.md`: decisions and their reasons, newest first
- `context/issues.md`: bugs and clean-ups found outside a story

Update the checklist as tasks are done. When you think a story is finished,
ask me before marking it done. Once confirmed: set its status to done, add its
decisions to `context/decisions.md`, and point `current_story.md` to the next
story.

Current story: @context/current_story.md

## Stack
- Python 3.14, managed with uv, src layout (`src/mario/`)
- anthropic SDK, FastAPI, Pydantic v2, pydantic-settings
- pytest for tests, ruff for lint and format

## Commands
- Install: `uv sync`
- Run API: `uv run fastapi dev src/mario/app.py`
- Test: `uv run pytest`
- Lint: `uv run ruff check --fix && uv run ruff format`

## Conventions
- Type hints on all functions; Pydantic models for every data structure
  crossing a boundary (API, Claude responses, files)
- Configuration via pydantic-settings; secrets only from environment or `.env`
- Docstrings and comments in English
- Small, single-purpose modules under `src/mario/`
- Commit messages follow Conventional Commits (enforced by commitizen)

## Rules
- Never call the real Anthropic API in tests: mock the client
- Claude output must be structured via tool use and validated with Pydantic;
  never parse JSON from free text
- Do not add dependencies without asking first
- Work in small steps: propose a plan before changing more than one module
