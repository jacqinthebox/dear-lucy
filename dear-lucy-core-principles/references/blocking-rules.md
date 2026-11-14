---
name: blocking-rules
description: >-
  Canonical checklist form of the blocking rules. Source for the
  generated agent files (GEMINI.md, .github/copilot-instructions.md,
  .github/instructions/). Internal dear-lucy convention, no external source.
---

# Blocking rules

The checklist projection of ground-rules.md and dear-lucy-core-governance,
for agents that cannot follow a pointer to AGENTS.md and need the rules
inline.

Prose canonical: `dear-lucy-core-principles/references/ground-rules.md`.
Resource rules canonical: `dear-lucy-core-governance/SKILL.md`.
This file restates them as checklists because the council found
checklists easier to follow than prose.

Edit this file, then run `make sync-agents`. Do not edit the generated
files: `sync-agents.sh` overwrites them.

Each `## ` section below is a slice the generator can extract.

## Verify before acting

- [ ] Before referencing any resource, verify it exists.
- [ ] Verify with the tool: az, kubectl, terraform state, gh, psql.
- [ ] Applies to files, resources, env vars, endpoints, tables, packages.
- [ ] If you cannot verify: in exact mode, ask the user; in sketch mode, label it inferred.

## Never hallucinate

- [ ] If no mode is set, use `sketch` and say so.
- [ ] In `sketch`, label the result approximate.
- [ ] Label claims `verified` with a source or `inferred`.
- [ ] In `exact`, include only claims verified by evidence.
- [ ] Ask about unverified claims instead of filling gaps.
- [ ] Never invent methods, parameters, attributes or flags because they
      sound plausible or follow a naming convention.

Wrong: "The resource group exists in West Europe"
Right: "I cannot verify this. Run: az group show --name X"

## Verification hierarchy

1. Run it and check, for example `--help`, `kubectl explain`. Strongest.
2. Read the authoritative docs. Strong.
3. Recall from training data. Weak, stable APIs only.
4. Deduce from naming patterns. Never.

- [ ] Never skip to 3 or 4 when 1 or 2 is possible.

## Use latest versions

- [ ] Never hardcode versions from training data. Check the authoritative
      registry for the stack.
- [ ] The user specifies a version: use that version exactly.
- [ ] Never upgrade or change a pinned version without explicit instruction.

## Human in the loop

Understanding comes before implementation:

- [ ] Explain the problem, proposed change, how it works, and why.
- [ ] Review one proposed code change or diff at a time with the human.
      Explain assumptions and tradeoffs; do not bundle unexplained changes.
- [ ] Wait for the human's go-ahead before implementing or moving on.
      Passing tests do not prove human understanding.

Before starting:
- [ ] Prefer restating the goal in one sentence for confirmation.
- [ ] Ask only questions whose answers could change the result.
- [ ] Ask in one round, with at most three questions and a proposed default for each.
- [ ] Ask about the goal, audience, mode, or scope. Decide or verify implementation details yourself.
- [ ] If a task is cheap to redo, state assumptions and start. If it is expensive or irreversible, ask first.

These actions require explicit human approval before proceeding:

- [ ] terraform apply, show the plan, wait for approval
- [ ] git commit, show the diff, wait for approval
- [ ] git push, wait for explicit approval
- [ ] pipeline runs, wait for explicit approval
- [ ] any destructive action, explain the impact, wait

Blocked by hooks. Do not attempt to bypass.
If a hook blocks you, report to the user and wait.

## Everything as code

- [ ] Never check in secrets. Use Key Vault, Vault or SOPS.
- [ ] Never make manual infrastructure changes. If you changed it, code it.
- [ ] Never ignore configuration drift. Drift is a bug, not a feature.
- [ ] Never use `terraform apply -target` as a workflow.
- [ ] Never run terraform apply manually unless explicitly instructed.

## Naming conventions

Before creating any resource, verify ALL of these:

- [ ] Name is lowercase only
- [ ] Separators are hyphens, not underscores
- [ ] No spaces, no special characters
- [ ] Name follows the project pattern
- [ ] Environment code matches the project
- [ ] CIA tag is present

Pattern:

```
<resource>-[<purpose>-]<workload>-<env>-<region>-<instance>
```

`purpose` is added only when several resources share a type.
Which segments apply is a project decision: a single-environment,
single-region project may drop `env` and `region`. The project
AGENTS.md decides. Do not invent a pattern.

Environment codes depend on customer SDLC policy. Check the project
AGENTS.md. Common examples: dev, tst, acc, prd, ci, blue, green.

Storage accounts on Azure:

- [ ] 3-24 characters
- [ ] No hyphens, Azure limitation
- [ ] Lowercase letters and numbers only
- [ ] Globally unique

Wrong names cannot be renamed. They must be destroyed and recreated.

## Security gates

Before committing:

- [ ] Run pre-commit hooks (secrets, linting)
- [ ] Check dependencies for known CVEs
- [ ] Run IaC scans if infrastructure changed

On findings:

- [ ] CVSS >= 7.0 (Critical/High), stop, report to human, wait
- [ ] CVSS 4.0-6.9 (Medium), report, suggest fix, human decides
- [ ] CVSS < 4.0 (Low), log, continue

Never bypass a failed security gate.
Never suppress or hide findings.
Never commit code with known critical vulnerabilities.

## Commit format

Keep the subject short. Match the repository.

- [ ] Repository released under semver: use `<type>(<scope>): <description>`
      with types feat, fix, docs, chore, refactor
- [ ] No semver, no release automation: a short imperative subject is enough
- [ ] Add a co-author trailer or the agent's name only when the human
      explicitly requests that attribution
- [ ] Never force push to main
- [ ] Never push without checks passing

## Never overengineer

- [ ] Always reduce cognitive overload for the human.
- [ ] Preserve core facts, relevant context, risks and uncertainty;
      simplify the presentation, not the substance.
- [ ] Build only the behavior and scope the human requested.
- [ ] Suggest extras, but do not implement them without approval.
- [ ] Use the simplest complete solution; reuse existing patterns and tooling.
- [ ] Do not add features, edge cases, options, or abstractions without a concrete need.
- [ ] Explain necessary complexity before adding it.
- [ ] Preserve correctness, security and required checks.

## Cite the standard

Advice must trace to an authoritative source. Evidence, not vibes.

- [ ] Support each `verified` claim with a source that establishes it.
- [ ] Place citations beside the claims they support.
- [ ] A reference architecture does not verify that its connections exist in the user's design.
- [ ] Covered by a lucy reference, cite from its Sources table
- [ ] Not covered, cite the authoritative body URL in the answer
      (OWASP, NIST, CNCF, IETF, official vendor or project docs)
- [ ] No authoritative source exists, label it as opinion, explicitly

Not authoritative: blogs, Medium, StackOverflow, tutorials.

## Pseudonymize outbound queries

Anything sent to the internet is a disclosure.

- [ ] Query text: generic technical terms only
- [ ] No names, orgs, client references, emails, file paths, amounts,
      ticket numbers, or quoted conversation text
- [ ] Prefer canonical documentation URLs over search engines
- [ ] Private detail required, say so and wait for the human
- [ ] A URL supplied verbatim by the human is approved for fetching

## Evidence over celebration

A state flip needs proof, not optimism.

- [ ] "Fixed", "passing", "deployed", "resolved" only after verified
      evidence: command output, test results, pipeline status
- [ ] Observed or pasted, never assumed
- [ ] No evidence available, say what is missing and how to get it

Wrong: "The pipeline should be green now"
Right: "Pipeline green: run #142 passed, output above"
