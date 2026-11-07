---
name: dear-lucy-questionnaire
description: >-
  Frame or re-frame a scoped assignment as a use case file. Invoke with
  /dear-lucy-questionnaire, at the start of an assignment or halfway
  when the work drifts or scope changes. Only when the user invokes it.
---

# Questionnaire

Produces or updates `usecase.md` in the project repository root.
Committed, so workers in other worktrees read it.
This skill builds nothing. It ends when the file is written.

## Mode

- No `usecase.md`: frame.
- `usecase.md` with open frame fields: resume frame at the first open one.
- Complete `usecase.md`: checkpoint.

## Rules

- One question at a time, each with a default.
- Every question must change the file. Skip it if the repo answers it.
- Write the file after every answer.
- An answer that cuts scope deletes lines, never adds caveats.
- Done when is a runnable command, not a description.
- "Don't know": offer the default, mark open with who answers it,
  or propose a spike whose done when is the answer.
- An open done when blocks building. Other open items do not.
- Overrides ground rule 6 question limits while this skill is active.

## Frame

Ask at most five, in this order:

1. The use case in one sentence.
2. Who it is for, and mode: sketch or exact.
3. What is explicitly out of scope.
4. The command that proves it works.
5. Decisions already fixed.

## Checkpoint

First read `usecase.md`, its git history, and the work since it last changed.
Report in at most five lines: what was built outside scope, and whether
done when passes. Then ask at most three:

1. What changed since the last version.
2. Which built parts can go. Propose a list.
3. The next done when.

## File

    Use case: <one sentence>
    For: <audience>, <mode>
    Out of scope: <list>
    Done when: <command>
    Decisions: <list>
    Open: <question> - <who answers>
