---
name: dear-lucy-engineering
description: >-
  Engineering principles for every stack. Load when designing, writing
  or reviewing code or infrastructure: clean code, 12 factor, IaC,
  security, testing, API design, version control, GitOps, automation
  and linting.
---

# Engineering

These principles apply to every stack, every language, every project.

Every reference file that makes an external claim ends with a Sources
table: claims mapped to verified authoritative URLs with a checked date.
When giving advice, cite from these tables.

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
where the repository is released under semver.
See references/version-control.md for detail.

## GitOps

Pull-based deployment, continuous reconciliation, Flux CD patterns.
See references/gitops.md for detail.

## Automation

Single entry point for all operations. Makefile, CI gates, commit gates.
See references/automation.md for detail.
