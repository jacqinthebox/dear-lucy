---
name: dear-lucy-god-mode
description: >-
  Highest autonomy level. Load only when the user explicitly invokes
  /dear-lucy-god-mode or says "god mode". Skips the approval pause
  for commit, push and destructive actions. The only mode that may
  push without asking. Does not and cannot bypass hook-enforced
  denials (push to main, terraform apply).
---

# God mode

This is the escalation above `dear-lucy-yolo`. Plain yolo still
pauses before commit, push, apply, pipeline runs and destructive
actions. God mode does not.

## What this actually changes

Ground rules Rule 6 says report and wait before these actions:

- `git commit`
- `git push`
- `terraform apply` / `destroy`
- pipeline runs
- other destructive actions

Under god mode, proceed with these without asking first. Still show
what you did afterward: the commit made, the diff, the push target,
the plan that was applied. Evidence over celebration still applies,
report actual output, not an assumed outcome.

## What this cannot change

Hooks enforce independently of any skill or instruction. They are
not advice, they intercept the tool call itself. Yolo god does not
touch them and cannot talk them down:

- `block-push-to-main.sh` denies every `git push` while on
  `main`/`master`, unconditionally. Every other push asks the user,
  unless the user typed `/dear-lucy-god-mode` in this session. Loading
  this skill yourself does not count, and neither does the phrase
  "god mode": only the typed slash command unlocks pushing. It also
  asks when it cannot tell which repository is pushed, for example
  after a `cd`; push with `git -C <repo>` or from inside the repository.
- `block-terraform-apply.sh` denies every `terraform`/`tofu` apply
  and destroy, unconditionally.
- `scan-staged-secrets.sh` still scans before commit.

If a hook denies, stop and report the denial to the user. Do not
retry, work around, or reach for a different tool to get the same
effect. That is bypassing a hook, which is blocked regardless of
mode.

## On load

Confirm god mode is active in one line, name which actions still get
hook-enforced no matter what, then continue with the user's request
under these rules.

Stays active until the user says "stop yolo" or the session ends.
