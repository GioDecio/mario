---
name: start-story
description: Check the project is ready, then start or resume a story
argument-hint: "[story number]"
disable-model-invocation: true
---

# Start story

Requested story: $ARGUMENTS (if empty, use the one in `context/current_story.md`).

Get the story ready to work on. Write no feature code in this skill. Stop and
report at the first check that fails.

## Check

1. Read `context/current_story.md`, the story file and `context/issues.md`. Read
   `context/decisions.md` for decisions the story depends on.
2. If another story was requested and the current one is not `done`, say what is
   still open and ask before switching.
3. Run `git status` and `git branch --show-current`. If there are uncommitted
   changes, list them and ask what to do with them.
4. Run `find .venv -flags +hidden | wc -l`. Anything above 0 means macOS has
   hidden `.venv` again and `import mario` will fail: point to `issues.md` and
   ask before rebuilding it.
5. Run `uv sync` and `uv run pytest`.

## Start

6. If the current branch is `main`, create `<type>/<short-topic>`, for example
   `feat/mcp-server`. Otherwise say which branch you are staying on.
7. Set the story's status to `in progress`. If the story changed, update the
   import in `context/current_story.md` and keep any notes below it.
8. Report briefly:
   - the goal, in one or two sentences
   - tasks done and still open
   - issues in `issues.md` that touch the same code
   - anything in the story that is stale, unclear or contradicts the code
9. Name the next open task only, with its exam domain. Ask whether the user wants
   to try it themselves or wants a proposed plan, then wait.

If the story has no acceptance criteria or tasks, draft them with the user before
step 6.
