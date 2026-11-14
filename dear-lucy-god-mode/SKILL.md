---
name: dear-lucy-god-mode
description: >-
  Highest autonomy level. Load only when the user explicitly invokes
  /dear-lucy-god-mode or says "god mode". Agents work autonomously:
  no pause per step, commit and push of feature branches without
  asking. The human reviews twice: the architecture package and the
  merge request. Claude Code only. Does not and cannot bypass
  hook-enforced checks (push to main and terraform apply ask,
  terraform destroy and secrets deny).
---

# God mode

This is the escalation above `dear-lucy-yolo`. Plain yolo still
pauses before commit, push, apply, pipeline runs and destructive
actions. God mode does not.

## What this actually changes

Ground rules Rule 6 says report and wait before these actions:

- `git commit`
- `git push`
- pipeline runs
- other destructive actions

Under god mode, proceed with these without asking first. Still show
what you did afterward: the commit made, the diff, the push target,
the pipeline run. `terraform apply` and `destroy` are not on this list:
the pipeline applies, and the hooks below ask or deny. Evidence over celebration still applies,
report actual output, not an assumed outcome.

## Autonomous workflow

Rule 6 also asks to explain each change and wait for a go before the
next one. Under god mode that per-step pause moves to two review
points:

1. **Architecture package.** When design work is needed, the
   architecture agent runs all its stages without stopping, records
   each gate decision as proposed, and hands over one package. Wait
   for the human to approve it before building.
2. **Merge request.** Build, explain, verify, commit and push the
   feature branch without asking. Open or prepare the merge request
   and stop. The human and a colleague review it; the pipeline applies.

Between those points:

- Chain steps without waiting for a go. Do not skip the steps
  themselves: verification, tests, pre-commit, QA still run.
- Delegate paced agents (onboarding, QA, architecture) as subagents.
  Say "god mode is active" in the delegation prompt; they then return
  their full output instead of stopping after the first stage or topic.
- Keep the explanation, just deliver it afterwards: the merge request
  description states what changed, why, the assumptions made, and the
  ADRs written by `dear-lucy-explain`.
- Stop and ask when a step fails twice, the request is ambiguous, or a
  hook denies.

## Claude Code only

The hard blocks below are Claude Code hooks. Other runtimes (Copilot,
opencode, Codex, Gemini, Pi) have no hooks, so asking first is their
only brake. Outside Claude Code, do not apply god mode: say so in one
line and continue in the default mode.

## What this cannot change

Hooks enforce independently of any skill or instruction. They are
not advice, they intercept the tool call itself. God mode does not
touch them and cannot talk them down:

- `block-push-to-main.sh` asks the user for every `git push` that
  touches `main`/`master`, unconditionally, god mode included.
  Every other push asks the user, unless the user typed
  `/dear-lucy-god-mode` in this session. Loading this skill yourself
  does not count, and neither does the phrase "god mode": only the typed slash command unlocks pushing. It also
  asks when it cannot tell which repository is pushed, for example
  after a `cd`; push with `git -C <repo>` or from inside the repository.
- `block-terraform-apply.sh` asks the user for every `terraform`/`tofu`
  apply and denies every destroy, unconditionally, god mode included.
- `scan-staged-secrets.sh` still scans before commit.

If a hook denies, stop and report the denial to the user. Do not
retry, work around, or reach for a different tool to get the same
effect. That is bypassing a hook, which is blocked regardless of
mode.

## On load

Confirm god mode is active in one line, name the two review points
and the actions that stay hook-enforced no matter what, then continue
with the user's request under these rules.

Stays active until the user says "stop god mode" or "stop yolo", or the session ends.
