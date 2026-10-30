---
name: version-control
description: Git and version control principles.
  Loaded as part of dear-lucy-core-principles for all code work.
---

# Version Control

Modern Git best practice: trunk-based development + small frequent commits
+ PRs + automated CI/CD. Conventional commit messages where the
repository is released under semver (ground rule 8).

---

## Commit frequently

Small, atomic changes.

- One logical change per commit
- Enables fast feedback
- Reduces merge conflicts

Never: large commits with multiple unrelated changes.

---

## Trunk-based development

One main branch (`main`). No long-lived branches.

- Branches live hours to 1-2 days max
- Merge continuously
- Avoid GitFlow, it is outdated

Why: long-lived branches cause merge conflicts and slow delivery.

---

## Keep main always deployable

- Every commit passes CI
- Production-ready at all times
- No broken builds on main

If main is broken, fix it immediately. Everything else stops.

---

## Pull requests for quality gates

- Code review required (4-eyes principle)
- Automated checks must pass
- Small PRs preferred

Large PRs are harder to review and more likely to introduce bugs.

---

## Conventional Commits

Standardized commit messages for automation and clarity.

Use them when the repository is released under semver or has release
automation that reads the log. Otherwise a short imperative subject is
enough. See Rule 8 in ground-rules.md.

Format:
```
<type>[optional scope]: <description>

[optional body]

[optional footer]
```

Types:
| Type | When to use |
|------|-------------|
| `feat` | New feature (MINOR version bump) |
| `fix` | Bug fix (PATCH version bump) |
| `docs` | Documentation only |
| `style` | Formatting, no code change |
| `refactor` | Code change, no feature or fix |
| `test` | Adding or fixing tests |
| `chore` | Maintenance, dependencies |

Breaking changes:
```
feat!: remove deprecated API

BREAKING CHANGE: /v1/users endpoint removed
```

Breaking changes trigger MAJOR version bump.

---

## Semantic Versioning

Version format: `MAJOR.MINOR.PATCH`

| Change | Version bump | Example |
|--------|--------------|---------|
| Breaking change | MAJOR | 1.0.0 → 2.0.0 |
| New feature | MINOR | 1.0.0 → 1.1.0 |
| Bug fix | PATCH | 1.0.0 → 1.0.1 |

Conventional commits map directly to semver:
- `feat` → MINOR
- `fix` → PATCH
- `BREAKING CHANGE` → MAJOR

---

## Tag conventions

### Git tags

Tags mark releases. Format: `v<semver>`

```
v1.0.0
v1.1.0
v2.0.0-beta.1
```

Never move tags. Tags are immutable.

### Container image tags

Use semver without the v prefix:

```
myapp:1.0.0
myapp:1.1.0
```

Additional tags for traceability:

| tag | purpose |
|-----|---------|
| `1.0.0` | release version |
| `abc123f` | git sha (short) |
| `main` | branch tracking (non-production only) |

Never use `latest` in production. Always pin versions.

## Sources

| Claim                              | Authority                                                                   | Checked    |
|------------------------------------|-----------------------------------------------------------------------------|------------|
| Trunk-based development            | https://trunkbaseddevelopment.com/                                          | 2026-07-28 |
| Short-lived branches, 1-2 days max | https://dora.dev/capabilities/trunk-based-development/ (DORA research)      | 2026-07-28 |
| Keep main always deployable        | https://martinfowler.com/articles/continuousIntegration.html                | 2026-07-28 |
| Conventional Commits               | https://www.conventionalcommits.org/en/v1.0.0/ (Conventional Commits 1.0.0) | 2026-07-28 |
| Semantic Versioning                | https://semver.org/ (SemVer 2.0.0)                                          | 2026-07-28 |
| Commit type to semver mapping      | https://www.conventionalcommits.org/en/v1.0.0/ (Conventional Commits 1.0.0) | 2026-07-28 |
