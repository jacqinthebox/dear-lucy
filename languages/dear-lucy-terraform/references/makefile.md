---
name: makefile
description: Makefile patterns for Terraform projects.
  Reference for languages/terraform skill.
---

# Makefile for Terraform

Single entry point for all Terraform operations.

---

## Required Targets

```makefile
.PHONY: fmt validate test plan apply ci

STACK ?= aks
ENV ?= dev

# Check formatting (fails if unformatted)
fmt:
	terraform -chdir=terraform fmt -check -recursive

# Fix formatting
fmt-fix:
	terraform -chdir=terraform fmt -recursive

# Validate a stack
validate:
	terraform -chdir=terraform/stacks/$(STACK) init -backend=false
	terraform -chdir=terraform/stacks/$(STACK) validate

# Validate all stacks
validate-all:
	@for stack in terraform/stacks/*/; do \
		terraform -chdir=$$stack init -backend=false; \
		terraform -chdir=$$stack validate; \
	done

# Run tests for a stack
test:
	terraform -chdir=terraform/stacks/$(STACK) init -backend=false
	terraform -chdir=terraform/stacks/$(STACK) test

# Run all tests
test-all:
	@for stack in terraform/stacks/*/; do \
		terraform -chdir=$$stack init -backend=false; \
		terraform -chdir=$$stack test; \
	done

# CI gate - all checks
ci: fmt validate-all test-all
```

---

## Plan and Apply

```makefile
CONFIG_DIR := terraform/configs
STACK_DIR := terraform/stacks/$(STACK)

# Initialize with backend
init:
	terraform -chdir=$(STACK_DIR) init \
		-backend-config=$(CONFIG_DIR)/$(STACK)-$(ENV).tfbackend

# Plan
plan: init
	terraform -chdir=$(STACK_DIR) plan \
		-var-file=$(CONFIG_DIR)/$(STACK)-$(ENV).tfvars

# Apply (requires approval)
apply: init
	terraform -chdir=$(STACK_DIR) apply \
		-var-file=$(CONFIG_DIR)/$(STACK)-$(ENV).tfvars
```

---

## Usage

```bash
# Validate specific stack
make validate STACK=aks

# Plan specific deployment
make plan STACK=aks ENV=dev

# Run all CI checks
make ci
```

---

## Commit Gate

Enforce checks before commit:

```makefile
commit: fmt-fix validate test
	@if [ -z "$(msg)" ]; then \
		echo "Error: make commit msg=\"your message\""; \
		exit 1; \
	fi
	git commit -m "$(msg)"
```

Never bypass. If checks fail, fix before committing.
Push is a separate step that needs human approval (ground rule 6).

## Sources

| Claim                                                   | Authority                                                                                    | Checked    |
|---------------------------------------------------------|----------------------------------------------------------------------------------------------|------------|
| terraform fmt -check verifies canonical formatting      | https://developer.hashicorp.com/terraform/cli/commands/fmt (fmt command reference)           | 2026-07-28 |
| init -backend=false skips backend for validate/test     | https://developer.hashicorp.com/terraform/cli/commands/init (init command reference)         | 2026-07-28 |
| validate checks syntax and internal consistency         | https://developer.hashicorp.com/terraform/cli/commands/validate (validate command reference) | 2026-07-28 |
| -chdir runs Terraform against another working directory | https://developer.hashicorp.com/terraform/cli/commands (global -chdir option)                | 2026-07-28 |
| -backend-config file completes a partial backend config | https://developer.hashicorp.com/terraform/language/backend (partial configuration)           | 2026-07-28 |
