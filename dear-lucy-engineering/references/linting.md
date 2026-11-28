---
name: linting
description: Linting and formatting standards.
  Loaded as part of dear-lucy-engineering.
---

# Linting and formatting

Code style enforcement through automated tooling.
No manual formatting debates. Tools decide.

---

## Principle

Format on save. Lint on commit. Fail on CI.

If the tool can fix it automatically, it should.
If it cannot, the developer fixes it before commit.

---

## Cross-editor configuration

EditorConfig for consistent basics across all editors.

```ini
# .editorconfig
root = true

[*]
indent_style = space
indent_size = 2
end_of_line = lf
charset = utf-8
trim_trailing_whitespace = true
insert_final_newline = true

[*.py]
indent_size = 4

[*.md]
trim_trailing_whitespace = false
```

https://editorconfig.org

---

## Language-specific tools

| language | formatter | linter |
|----------|-----------|--------|
| Python | Ruff | Ruff |
| JavaScript/TypeScript | Prettier | ESLint |
| Go | gofmt | go vet, staticcheck |
| Terraform | terraform fmt | tflint, checkov |
| Shell | shfmt | ShellCheck |
| YAML | prettier | yamllint |
| Markdown | prettier | markdownlint |
| Dockerfile | - | hadolint |

---

## Python

Ruff for both linting and formatting. Replaces Black, isort, flake8.

```toml
# pyproject.toml
[tool.ruff]
line-length = 88
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "C4", "UP"]
```

PEP 8 is the baseline.
https://peps.python.org/pep-0008/

---

## Terraform

terraform fmt is non-negotiable.
tflint for provider-specific rules.
checkov for security scanning.

```makefile
fmt:
	terraform fmt -check -recursive

lint:
	tflint --recursive
	checkov -d .
```

---

## Git hooks

pre-commit framework for consistent hook management.

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: <latest>   # look up the current release, ground rule 2
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: <latest>
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
```

https://pre-commit.com

### Hook repos per stack

Hook ids are verified against each repo's `.pre-commit-hooks.yaml`
(checked 2026-11-28). The repo lives at `https://github.com/<repo>`.

- All: `pre-commit/pre-commit-hooks` with `trailing-whitespace`,
  `end-of-file-fixer`, `check-yaml` and `check-added-large-files`
- All: `gitleaks/gitleaks` with `gitleaks`
- Terraform: `antonbabenko/pre-commit-terraform` with `terraform_fmt` and
  `terraform_tflint`. These call the local `terraform` and `tflint`.
- Terraform: `bridgecrewio/checkov` with `checkov`. It builds its own
  Python environment.
- Bash: `shellcheck-py/shellcheck-py` with `shellcheck`
- Bash: `scop/pre-commit-shfmt` with `shfmt`
- Python: `astral-sh/ruff-pre-commit` with `ruff-check` and `ruff-format`

### Setup

Set it up only inside a git repository. Not every folder is one. Check
first with `git rev-parse --is-inside-work-tree`.

- No `.pre-commit-config.yaml`: offer to write one for the repo's stack,
  with versions looked up and pinned.
- Config present but no `.git/hooks/pre-commit`: say so and offer to run
  `pre-commit install`.

---

## Makefile integration

Single entry point for all linting.

```makefile
lint: fmt-check lint-code lint-security

fmt-check:
	terraform fmt -check -recursive
	ruff format --check .

lint-code:
	tflint --recursive
	ruff check .

lint-security:
	checkov -d .
	trivy fs .
```

---

## CI enforcement

Linting runs in CI. Failures block merge.

```yaml
lint:
  stage: validate
  script:
    - make check
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

Never skip linting in CI. No exceptions.

## Sources

| Claim                                       | Authority                                                  | Checked    |
|---------------------------------------------|------------------------------------------------------------|------------|
| EditorConfig for cross-editor configuration | https://editorconfig.org/                                  | 2026-07-28 |
| PEP 8 as Python baseline                    | https://peps.python.org/pep-0008/ (PEP 8)                  | 2026-07-28 |
| Ruff replaces Black, isort, flake8          | https://docs.astral.sh/ruff/ (Ruff docs, Astral)           | 2026-07-28 |
| terraform fmt canonical formatting          | https://developer.hashicorp.com/terraform/cli/commands/fmt | 2026-07-28 |
| pre-commit for Git hook management          | https://pre-commit.com/                                    | 2026-07-28 |
| golint deprecated, use go vet + staticcheck | https://github.com/golang/lint (README, archived 2021)     | 2026-11-07 |
| staticcheck runs alongside go vet           | https://staticcheck.dev/docs/                              | 2026-11-07 |
