---
name: testing
description: Terraform native testing patterns.
  Reference for languages/terraform skill.
---

# Terraform Testing

Native tests using `.tftest.hcl` format.
Every stack should have at least plan-level tests.

---

## Test Location

```
stacks/<name>/
├── main.tf
├── variables.tf
├── outputs.tf
└── tests/
    ├── validation.tftest.hcl   # Plan-level tests
    └── integration.tftest.hcl  # Apply-level tests (optional)
```

---

## Plan-Level Tests

Fast, cost-free validation:

```hcl
# tests/validation.tftest.hcl

run "validates_cluster_name" {
  command = plan

  variables {
    name_prefix        = "test"
    environment        = "dev"
    location           = "westeurope"
    kubernetes_version = "1.28"
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.name == "test-aks"
    error_message = "Cluster name should follow naming convention."
  }
}

run "validates_node_count" {
  command = plan

  variables {
    name_prefix       = "test"
    environment       = "dev"
    location          = "westeurope"
    system_node_count = 3
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.default_node_pool[0].node_count == 3
    error_message = "Node count should match variable."
  }
}
```

---

## Integration Tests

Deploy and verify (use sparingly):

```hcl
# tests/integration.tftest.hcl

run "deploys_successfully" {
  command = apply

  variables {
    name_prefix = "tftest-${run.id}"  # Ephemeral naming
    environment = "test"
    location    = "westeurope"
  }

  assert {
    condition     = output.cluster_id != ""
    error_message = "Cluster ID should not be empty."
  }
}
```

---

## Ephemeral Naming

Avoid conflicts in integration tests:

```hcl
variables {
  name_prefix = "tftest-${run.id}"
}
```

`run.id` is unique per test run. Resources are destroyed after test.

---

## Running Tests

```bash
# Test specific stack
terraform -chdir=terraform/stacks/aks test

# Test all stacks
for stack in terraform/stacks/*/; do
  terraform -chdir=$stack test
done

# Via Makefile
make test STACK=aks
make test-all
```

---

## Test Guidelines

- Every stack needs at least plan-level tests
- Test naming conventions and variable constraints
- Use `command = plan` for fast, free tests
- Use `command = apply` only for critical scenarios
- Name tests by what is validated, not how
- Use ephemeral naming to avoid conflicts
- Run tests in CI on every PR

---

## What to Test

| Test | Why |
|------|-----|
| Naming follows convention | Catch typos before deploy |
| Required variables enforced | Fail fast on missing input |
| Outputs are populated | Verify module contracts |
| Resource counts match | Detect unintended changes |
| Tags are applied | Governance compliance |

---

## What NOT to Test

- Azure API behavior (not your code)
- Terraform provider internals
- Things that only matter at apply time

Keep tests focused on your code, not infrastructure behavior.

## Sources

| Claim                                                         | Authority                                                                                               | Checked    |
|---------------------------------------------------------------|---------------------------------------------------------------------------------------------------------|------------|
| .tftest.hcl files with run blocks                             | https://developer.hashicorp.com/terraform/language/tests (Terraform test framework)                     | 2026-07-28 |
| command = plan vs command = apply per run block               | https://developer.hashicorp.com/terraform/language/tests (run block command attribute)                  | 2026-07-28 |
| assert blocks with condition and error_message                | https://developer.hashicorp.com/terraform/language/tests (assertions)                                   | 2026-07-28 |
| terraform test runs tests from the tests directory            | https://developer.hashicorp.com/terraform/cli/commands/test (test command reference)                    | 2026-07-28 |
| Apply-level tests build then destroy ephemeral infrastructure | https://developer.hashicorp.com/terraform/tutorials/configuration-language/test (write Terraform tests) | 2026-07-28 |
