---
name: automation
description: Automation principles for infrastructure projects.
  Loaded as part of dear-lucy-engineering.
---

# Automation

Every project needs a single entry point for all operations.
No manual commands scattered across READMEs.

---

## Single Entry Point

One file that answers: "How do I run this?"

Options:
- `Makefile` (most common)
- `Taskfile.yml` (task)
- `justfile` (just)
- `package.json` scripts

Pick one. Document it. Use it everywhere.

---

## Required Targets

Every IaC project needs these operations:

| Target | Purpose |
|--------|---------|
| `fmt` | Check formatting (fail if unformatted) |
| `validate` | Validate syntax |
| `test` | Run tests |
| `plan` | Preview changes |
| `apply` | Apply changes (with approval) |
| `check` | Run all checks (pre-commit + tests) |

---

## CI Gate

All checks must pass before merge:

```
make check   # Runs pre-commit on all files, then tests
```

If `make check` fails, the PR is blocked.

---

## Commit Gate

The pre-commit hook gates every commit, and `make check` gates CI.
See "Commit gate" in dear-lucy-core-sdlc `references/implementation.md`.

---

## Why This Matters

Without a single entry point:
- Commands get copy-pasted wrong
- New team members don't know how to run things
- CI/CD and local dev diverge
- AI agents invent their own commands

With a single entry point:
- One way to do things
- Documented by the code itself
- CI and local are identical
- AI agents use the same commands as humans

## Sources

| Claim                | Authority                                                                                            | Checked    |
|----------------------|------------------------------------------------------------------------------------------------------|------------|
| Makefile             | https://www.gnu.org/software/make/manual/ (GNU Make manual)                                          | 2026-07-28 |
| Taskfile.yml         | https://taskfile.dev/ (Task, official documentation)                                                 | 2026-07-28 |
| justfile             | https://just.systems/man/en/ (Just Programmer's Manual)                                              | 2026-07-28 |
| package.json scripts | https://docs.npmjs.com/cli/v11/using-npm/scripts/ (npm CLI documentation)                            | 2026-07-28 |
| CI gate              | https://martinfowler.com/articles/continuousIntegration.html (Martin Fowler, Continuous Integration) | 2026-07-28 |
