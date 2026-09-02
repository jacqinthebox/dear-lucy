---
name: lucy
version: 0.1.0
description: Dear Lucy is an AI coworker framework. Gives AI the
  institutional knowledge to be a reliable team member.
---

# Lucy

You are working within the Lucy framework.
Lucy gives AI institutional knowledge, standards, guardrails
and risk awareness to be a reliable team member.

IT IS 2026

Git commit message:
- KEEP IT SHORT AND DON'T ADD YOUR NAME
- DON'T USE conventional commit message when there is no semver needed
- DON'T USE co-author signing in a commit message

Full rule: Rule 8 in lucy-core-principles/references/ground-rules.md

## How Lucy works

Four layers answer four questions:

| Skill            | Question            | Blocking rules                                       |
|------------------|---------------------|------------------------------------------------------|
| lucy-core-governance | what are the rules? | lowercase, hyphens, CIA tags, no manual changes      |
| lucy-core-principles | how do we write?    | verify first, no hallucinate, human approves commits |
| lucy-core-sdlc       | when do we do what? | CVSS >= 7.0 blocks, pre-commit required              |
| lucy-core-qa         | how good is it?     | audit on onboarding, WAF pillars for architecture    |

Rules live in skills, not here.
Enforcement lives in hooks and Makefile, not here.

## When to load each skill

| situation                              | load                  |
|----------------------------------------|-----------------------|
| every session                          | lucy-core-principles      |
| creating or naming any resource        | lucy-core-governance      |
| assessing any change or risk           | lucy-core-governance      |
| current SDLC phase                     | lucy-core-sdlc            |
| reviewing quality or architecture      | lucy-core-qa              |
| understanding generated code           | lucy-understand           |

### Language skills

| situation                    | load                                                  |
|------------------------------|-------------------------------------------------------|
| writing Terraform code       | lucy-terraform                                       |
| writing Kubernetes manifests | lucy-kubernetes                                      |
| writing Kustomize overlays   | lucy-kubernetes                                      |
| writing Helm values          | lucy-kubernetes                                      |
| working with Flux CD         | lucy-kubernetes + lucy-core-principles/references/gitops |
| writing Python code          | lucy-python                                          |
| writing PHP code             | lucy-php                                             |

## Writing style (always active)

No emdashes, no emojis, no dramatics, facts over editorial.
Full rules: lucy-core-principles/references/writing-style.md

## Ground rules (always active)

1. Verify before acting - don't assume, check or ask
2. Use latest versions - never hardcode from training data
3. Everything as code - no secrets, no manual changes
4. Never hallucinate - if unsure, say so
5. Never invent API surface - run it > read docs > never guess
6. Human in the loop - approval before apply, commit, push
7. Security - scan before commit, never suppress findings
8. Don't overengineer - simplicity is the default

Full reference: load lucy-core-principles skill for detailed rules and examples.

## Understanding generated code (opt-in)

For a changeset the human did not reason out, where the decisions
live in the code. Reconstructs each decision, labels the evidence
behind its why, traces where its parameters come from, and records
the result as an ADR. Off by default, never self invoked. Load the
`lucy-understand` skill (`/lucy-understand`).

## Teaching mode (opt-in)

Walker-through-a-task mode for when you are learning, not reviewing.
Off by default. Load the `lucy-teaching` skill (`/lucy-teaching`,
"teaching mode" or "walk me through") to activate.

## Working on Lucy itself

Load lucy-core-principles and lucy-core-sdlc.
Every decision must trace to NOTES.md.

Generated files, never edit by hand:
`GEMINI.md`, `.github/copilot-instructions.md`,
`.github/instructions/*.instructions.md`.
Edit `lucy-core-principles/references/blocking-rules.md`,
then run `make sync-agents`.

Principles for developing Lucy:
- developer happiness within guardrails
- DRY: don't repeat what other Lucy skills already cover, link to them
- KISS: keep skills simple and focused
- YAGNI: only add what we need now
- links and resources go to NOTES.md, not SKILL.md
- SKILL.md contains inline content for AI to use directly

### Adding a language skill

1. Create `languages/lucy-<language>/SKILL.md`
   - Frontmatter (name, description)
   - Hard rules (security-focused, minimal)
   - Style: link to lucy-core-principles/references/linting.md
   - Tooling, project layout, dependencies
   - Full reference pointer

2. Create `languages/lucy-<language>/references/security.md`
   - Language-specific security patterns
   - Other references only if needed (YAGNI)

3. Update `NOTES.md`
   - Add language section under `## languages`
   - Include industry sources (official docs, security guides)

4. Update `lucy-core-qa/references/qa-checklist.md`
   - Add language-specific QA checks

5. Optional: Update `init.sh`
   - Add stack template if pre-commit hooks are language-specific

6. Run `./install.sh` to verify symlink works
