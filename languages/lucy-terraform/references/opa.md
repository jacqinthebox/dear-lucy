---
name: opa
description: OPA Rego policy patterns for Terraform.
  Reference for languages/terraform skill.
---

# OPA Policies

Automated guardrails evaluated against `terraform plan` output.
Catches what code review misses.

---

## Policy Organization

```
terraform/policies/
├── naming.rego      # Resource naming conventions
├── tagging.rego     # Required tags
├── network.rego     # No overly permissive rules
├── security.rego    # Security requirements
├── blast_radius.rego # Limit changes per apply
└── destructive.rego # Flag deletions in prod
```

One file per concern. Keep focused.

---

## Running Policies

```bash
# Generate plan JSON
terraform plan -out=tfplan
terraform show -json tfplan > tfplan.json

# Evaluate policies
opa eval \
  --data terraform/policies/ \
  --input tfplan.json \
  "data.terraform.naming.deny"
```

---

## Naming Policy

```rego
package terraform.naming

deny[msg] {
    resource := input.resource_changes[_]
    resource.type == "azurerm_resource_group"
    name := resource.change.after.name
    not regex.match(`^rg-[a-z]+-[a-z]+-[a-z]+-\d+$`, name)
    msg := sprintf(
        "Resource group '%s' does not follow naming convention: rg-<workload>-<env>-<region>-<instance>",
        [name]
    )
}
```

---

## Tagging Policy

```rego
package terraform.tagging

required_tags := {"Environment", "Project", "ManagedBy"}

deny[msg] {
    resource := input.resource_changes[_]
    resource.change.after.tags != null
    tags := resource.change.after.tags
    missing := required_tags - {t | tags[t]}
    count(missing) > 0
    msg := sprintf(
        "Resource '%s' missing required tags: %v",
        [resource.address, missing]
    )
}
```

---

## Network Policy

```rego
package terraform.network

# No wildcard source addresses
deny[msg] {
    resource := input.resource_changes[_]
    resource.type == "azurerm_network_security_rule"
    resource.change.after.source_address_prefix == "*"
    resource.change.after.access == "Allow"
    msg := sprintf(
        "NSG rule '%s' allows traffic from anywhere (*). Use specific CIDR.",
        [resource.address]
    )
}
```

---

## Blast Radius Policy

```rego
package terraform.blast_radius

# Limit resources changed per apply
deny[msg] {
    changes := [r | r := input.resource_changes[_]; r.change.actions != ["no-op"]]
    count(changes) > 20
    msg := sprintf(
        "Too many resources changing (%d). Split into smaller applies.",
        [count(changes)]
    )
}
```

---

## Destructive Changes Policy

```rego
package terraform.destructive

# Flag deletions
warn[msg] {
    resource := input.resource_changes[_]
    resource.change.actions[_] == "delete"
    msg := sprintf(
        "Resource '%s' will be DELETED. Verify this is intentional.",
        [resource.address]
    )
}
```

---

## CI Integration

```yaml
# In pipeline
- name: Policy Check
  run: |
    terraform show -json tfplan > tfplan.json
    opa eval --fail-defined \
      --data terraform/policies/ \
      --input tfplan.json \
      "data.terraform[_].deny[_]"
```

`--fail-defined` exits non-zero if any deny rule matches.

---

## Guidelines

- Write clear deny messages that help fix the issue
- Include resource name/type in messages
- Don't be so strict that legitimate work is blocked
- Use `warn` for informational, `deny` for blocking
- Parameterize environment-specific values via policy data

## Sources

| Claim                                              | Authority                                                                            | Checked    |
|----------------------------------------------------|--------------------------------------------------------------------------------------|------------|
| Evaluate Rego policies against Terraform plan JSON | https://www.openpolicyagent.org/docs/terraform (OPA Terraform tutorial)              | 2026-07-28 |
| terraform show -json tfplan produces the plan JSON | https://developer.hashicorp.com/terraform/cli/commands/show (show command reference) | 2026-07-28 |
| resource_changes structure of plan JSON            | https://developer.hashicorp.com/terraform/internals/json-format (JSON output format) | 2026-07-28 |
| opa eval --fail-defined exits non-zero on matches  | https://www.openpolicyagent.org/docs/cli (OPA CLI reference)                         | 2026-07-28 |
| OPA policy checks as CI pipeline gate              | https://www.openpolicyagent.org/docs/cicd (OPA in CI/CD pipelines)                   | 2026-07-28 |
