---
name: dear-lucy-python
description: >-
  Python coding standards. Load when writing or reviewing Python code.
---

# Python

These rules apply to all Python code. Security rules are non-negotiable.
Everything else is guidance for developer happiness within guardrails.

---

## hard rules

Never commit secrets or credentials to code.
Never use `eval()`, `exec()`, `pickle`, or `yaml.load()` with untrusted input.
Never use `shell=True` in subprocess without input validation.
Never ignore Bandit high-severity findings (CVSS >= 7.0).

---

## style

See dear-lucy-core-principles/references/linting.md for Python style.
Ruff handles formatting. PEP 8 is the baseline.

---

## tooling

### Ruff (linting + formatting)

```toml
# pyproject.toml
[tool.ruff]
line-length = 88
target-version = "<py3XX>"   # the project's minimum Python version

[tool.ruff.lint]
select = ["E", "F", "I", "B", "C4", "UP"]
```

### Bandit (security)

```toml
# pyproject.toml
[tool.bandit]
exclude_dirs = ["tests", "venv"]
skips = []
```

### mypy (optional, gradual typing)

```toml
# pyproject.toml
[tool.mypy]
python_version = "<3.XX>"   # same minimum as ruff target-version
warn_return_any = true
warn_unused_ignores = true
```

### pytest

```toml
# pyproject.toml
[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --cov=src"
```

---

## project layout

### src layout (libraries, CLIs, FastAPI)

```
myproject/
├── pyproject.toml
├── src/
│   └── mypackage/
│       ├── __init__.py
│       └── main.py
├── tests/
│   └── test_main.py
└── README.md
```

### flat layout (simple scripts)

```
myproject/
├── pyproject.toml
├── mypackage/
│   ├── __init__.py
│   └── main.py
├── tests/
│   └── test_main.py
└── README.md
```

### Django layout (use Django conventions)

```
myproject/
├── manage.py
├── myproject/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── myapp/
│   ├── __init__.py
│   ├── models.py
│   ├── views.py
│   └── tests.py
└── requirements.txt
```

Django uses its own layout. Do not force src layout on Django projects.

---

## dependencies

### pip

```bash
# Install
pip install -r requirements.txt

# Freeze
pip freeze > requirements.txt

# Development
pip install -r requirements-dev.txt
```

Pin versions in requirements.txt:
```
requests==<latest>   # look up the current release, ground rule 2
pydantic==<latest>
```

### uv (recommended)

```bash
# Install
uv sync

# Add dependency
uv add requests

# Lock
uv lock
```

uv.lock is the source of truth. Commit it.

---

## full reference

See references/security.md for Python security patterns.
