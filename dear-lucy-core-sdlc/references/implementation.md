---
name: implementation
description: Implementation phase practices and gates.
  Loaded when working on coding tasks.
---

# Implementation phase

Building it. Code is written, reviewed, and validated continuously.

---

## Entry criteria

Before starting implementation:

- Design is approved
- Architecture is documented
- Risks are mitigated or accepted
- Patterns are chosen
- Commit hooks configured (see dear-lucy-engineering/references/linting.md)

If these are not met, go back to Design phase.

Write the plan-level test from the requirement before the code.

---

## Exit criteria

Before moving to Verification:

- All code committed and pushed
- All linting gates passing
- All unit tests passing
- No blocking security findings
- Code reviewed (4-eyes)

---

## Commit gate

One chain, each check defined once. The laptop and the pipeline run the
same gate.

1. `.pre-commit-config.yaml` holds the fast checks: format, lint and
   secrets. The git hook runs them on every commit.
2. `make check` runs `pre-commit run --all-files`, then the slower checks
   such as tests.
3. CI runs `make check`. Failures block merge.

```makefile
check:
	pre-commit run --all-files
	$(MAKE) test
```

Push is a separate step that needs human approval (ground rule 6).

Never bypass the gate. Never use `git commit --no-verify`.

---

## Linting in implementation

Linting runs at three points:

1. **On save** - editor formats automatically
2. **On commit** - pre-commit hooks validate
3. **On push** - CI pipeline validates

If any point fails, fix before proceeding.

See dear-lucy-engineering/references/linting.md for tool configuration.

---

## Coding principles

During implementation, load dear-lucy-engineering:

- Clean Code (SOLID, DRY, KISS, YAGNI)
- 12 Factor App
- Security (OWASP)
- Language-specific standards

These are not optional. They are enforced by linting and review.

---

## Blocking rules

AI and humans must follow these. No exceptions.

- Never commit secrets
- Never skip tests
- Never bypass linting
- Never push directly to main
- Never deploy without review

If asked to violate these, push back.

---

## Pull request checklist

Before requesting review:

- [ ] Linting passes locally
- [ ] Tests pass locally
- [ ] No secrets in code
- [ ] Commit messages follow the repository convention (ground rule 8)
- [ ] Changes match the design document
- [ ] No unrelated changes included

---

## Review criteria

Reviewer checks:

- Does it match the design?
- Are the tests sufficient?
- Are there security concerns?
- Is the code maintainable?
- Does it follow coding principles?

At least one approval (4-eyes, see dear-lucy-core-governance).
Customer policy may require more; check the project AGENTS.md.

---

## Microsoft SDL practices

Implementation phase aligns with SDL practices:

- Use approved tools
- Perform static analysis
- Review code for security

https://www.microsoft.com/en-us/securityengineering/sdl/practices

## Sources

| Claim                                  | Authority                                                                         | Checked    |
|----------------------------------------|-----------------------------------------------------------------------------------|------------|
| Commit messages - conventional commits | https://www.conventionalcommits.org/en/v1.0.0/ (spec)                             | 2026-07-28 |
| 12 Factor App                          | https://12factor.net/ (Twelve-Factor App)                                         | 2026-07-28 |
| Security (OWASP)                       | https://owasp.org/www-project-top-ten/ (OWASP Top Ten)                            | 2026-07-28 |
| Microsoft SDL practices                | https://www.microsoft.com/en-us/securityengineering/sdl/practices (Microsoft SDL) | 2026-07-28 |
