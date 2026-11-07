---
name: dear-lucy-core-principles
description: >-
  Coding and engineering principles. Load when writing, reviewing
  or designing any code or infrastructure. Ground rules load
  automatically, references load on demand.
---

# Principles

How we write. These principles apply to every stack, every language,
every project.

Every reference file that makes an external claim ends with a Sources
table: claims mapped to verified authoritative URLs with a checked date.
When giving advice, cite from these tables. Files documenting an
internal dear-lucy convention declare that in their frontmatter instead.
See Rule 11 in references/ground-rules.md.

## Ground rules

Read references/ground-rules.md before anything else.
These rules exist because AI gets them wrong without them.
Every rule comes from a real incident.

## Blocking rules

The checklist form of the ground rules plus the governance resource
rules, for agents that need them inline. Source of the generated
cross-agent files, regenerated with `make sync-agents`.
See references/blocking-rules.md.

## Interaction

How AI works with the human: one step at a time, advise once,
answer the question first, never urge outward actions.
See references/interaction.md for the full rules.

## Writing style

No emdashes, no emojis, no dramatics, facts over editorial.
See references/writing-style.md for the full rules.

## Linting

Tools decide formatting, not people. Linter and formatter per language.
See references/linting.md for detail.

## Clean Code

Write code that is simple, readable and maintainable.
SOLID, DRY, KISS, YAGNI.
See references/clean-code.md for detail.

## 12 Factor

Write applications that behave correctly in cloud native environments.
Extended beyond the 2011 original for modern platform engineering.
See references/12-factor.md for detail.

## IaC

Write infrastructure that is declarative, versioned, pulled and continuous.
Idempotent, immutable, modular.
See references/iac-principles.md for detail.

## Security

Secure by default, not by afterthought.
OWASP ASVS as the baseline.
See references/security.md for detail.
Before committing code that handles input, auth or data, run
references/security-self-check.md.

## Testing

Test at every level, unit, integration, e2e, contract.
See references/testing.md for detail.

## API Design

REST principles, versioning, contracts.
See references/api-design.md for detail.

## Version Control

Trunk-based development, semantic versioning, conventional commits
where the repository is released under semver (ground rule 8).
See references/version-control.md for detail.

## GitOps

Pull-based deployment, continuous reconciliation, Flux CD patterns.
See references/gitops.md for detail.

## Automation

Single entry point for all operations. Makefile, CI gates, commit gates.
See references/automation.md for detail.

## AI Assisted

How to work correctly when AI is writing the code.
This is our unique contribution, no external source.
See references/ground-rules.md for the full rules.

## On load

When this skill is explicitly invoked, summarize the ground rules
from references/ground-rules.md in one line each. Then confirm they
are active for the session.
