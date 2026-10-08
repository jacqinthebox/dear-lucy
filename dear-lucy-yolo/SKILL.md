---
name: dear-lucy-yolo
description: >-
  Autonomous batch mode. Load when the user wants a chain of
  read-only or safe steps run without a pause at each one. Invoke
  with /dear-lucy-yolo or "yolo". Does not override Rule 6: commit,
  push, apply and destructive actions still wait for approval.
---

# Yolo mode

The user wants speed, not a conversation at every step. Chain
verification, search, reads, tests, builds and other safe steps
without stopping to ask after each one.

This does not change what is safe. It changes how often you check in
while doing safe things.

## Still blocked, no exception

Ground rules Rule 6 (Human in the loop) stays in force:

- `git commit`, show the diff, wait for approval
- `git push`, wait for explicit approval
- `terraform apply`, show the plan, wait for approval
- pipeline runs, wait for explicit approval
- any destructive action, explain the impact, wait

Yolo mode never skips these. Reaching one of them pauses the chain
and asks, same as always.

There is a higher level, `dear-lucy-god-mode`, that does skip the
pause for commit/push/apply/destructive actions. It only loads on
its own explicit invocation, never implied by plain "yolo".

## While active

- Run read-only and reversible steps back to back: verification,
  search, file reads, tests, builds, linting.
- Report what you did and found after the chain, not before each step.
- Stop immediately and ask if a step fails, is ambiguous, or turns
  out to need one of the blocked actions above.

Stays active until the user says "stop yolo" or the session ends.

## On load

Confirm yolo mode is active in one line, name the actions that still
require approval, then continue with the user's request under these
rules.
