---
name: dear-lucy-god-mode
description: >-
  Let the agent finish a task on its own while the user is away. Run only
  when the user types /dear-lucy-god-mode. A first argument `main` also
  allows pushes to main or master.
disable-model-invocation: true
---

# God mode

The user typed /dear-lucy-god-mode. That is the go for the task in this
session, until it is done. Follow AGENTS.md, except where this skill says
otherwise.

Usage: `/dear-lucy-god-mode [main] <task>`. The task can also follow in
the next message.

## While the user is away

- Ask nothing. Pick the default and note the assumption.
- Stay inside the task. Mention extras in the report, do not do them.
- Commit and push as the task needs. Pushes to other branches go through.
- Pushes to main or master go through only after
  `/dear-lucy-god-mode main`. Without it, the push hook asks and the push
  waits for the user.

## Still never

- No cloud or cluster command, unless the task asks for it.
- No `--no-verify`, no force push, no skipped checks.
- No customer data across repos (work item 11).
- Hooks still block terraform destroy and commits with secrets. Stop and
  report when a hook blocks.

## Sandbox

Prefer a sandbox: a container, a VM or a separate clone without live
cloud credentials. Say in the report where the work ran.

## Report

End with one report:

- Done: what changed, with commits and pushes.
- Assumed: each default you picked.
- Open: what failed, what waits for the user, and extras you skipped.
