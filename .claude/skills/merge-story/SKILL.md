---
name: merge-story
description: Check, commit and merge the current work into main, without pushing
disable-model-invocation: true
---

# Merge story

Commit the pending work and merge it into `main`. Stop and report at the first
step that fails; do not work around it.

1. Run `uv run pytest`, `uv run ruff check` and `uv run ruff format --check`.
   Stop if any of them fails.
2. Run `git status` and `git diff`. If there is nothing to commit and the branch
   has no commits ahead of `main`, say so and stop.
3. If the current branch is `main`, create a branch named `<type>/<short-topic>`,
   for example `feat/ingest-endpoint`.
4. Stage files by name, never with `git add -A` or `git add .`. Leave out `.env`,
   cookies, PDFs, databases and anything under `data/`. If a file looks like it
   holds secrets, or you cannot tell whether it belongs to this work, ask.
5. Show the staged files and the proposed commit message, and wait for approval.
   The message follows Conventional Commits (enforced by commitizen).
   Do not add `Co-Authored-By` or any other attribution line to commit or
   merge messages.
6. Commit. If it fails (for example in a git hook), stop and report: never use
   `--no-verify`. If a hook changed files, show the changes and go back to step 4.
7. Only after confirming that the commit succeeded and that
   `git log main..HEAD --oneline` lists at least one commit, switch to `main` and
   merge the branch with `git merge --no-ff`. Chain dependent git commands with
   `&&`. On a conflict, run `git merge --abort` and report the conflicting files.
8. Run `uv run pytest` again on `main` and report the result.
9. Print the push command for the user to run. Never run `git push`.

Do not delete the branch unless the user asks.
