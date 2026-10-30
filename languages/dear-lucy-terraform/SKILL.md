---
name: dear-lucy-terraform
description: >-
  Terraform coding standards and principles. Load when writing,
  reviewing or modifying any Terraform code.
---

# terraform

## before you start

check the project AGENTS.md for the folder structure.
if not defined there, ask the user.
never invent a structure.

## hard rules, no exceptions

- never run terraform apply without explicit human approval
- never use terraform apply -target as a workflow
- never put secrets in .tfvars files
- never commit .tfstate files
- never hardcode provider configuration inside a module
- never create resource groups inside a module
- never reference other modules directly from a module
  the stack wires modules together

## when writing a module

every module contains:
main.tf        resources only
variables.tf   type required, description only when it adds value
outputs.tf     description only when it adds value
terraform.tf   required_version + required_providers

use "this" as identifier when there is only one resource of its type.
use snake_case for all Terraform identifiers.
do not repeat the resource type in the identifier name.
prefix boolean variables with enable_, is_, or has_.
use for_each over count for named resources.
pin required_version and all provider versions.

## when writing a stack

stacks own provider and backend configuration.
stacks create resource groups, pass them to modules.
stacks compose modules, they do not duplicate module logic.
every stack has tests/ with at minimum plan-level tests.

## when splitting stacks

split at provider dependency chains, not resource boundaries.

if a provider is configured from a resource in the same stack:
move the dependent resources to a new stack
use remote state to pass outputs between stacks

kubernetes and helm providers always go in a separate stack from azurerm.

## when a plan fails

cycle error:
split the stack at the provider boundary
never use -target to work around it

dependency ordering issue:
add explicit resource reference
use depends_on only as last resort

resource conflict:
import the existing resource or fix the naming
never use -target to skip past it

## descriptions

skip descriptions that repeat the variable name:
```hcl
# bad - adds nothing
variable "location" {
  description = "Azure region"
  type        = string
}

# good - no noise
variable "location" {
  type = string
}
```

add descriptions only when they add value:
- non-obvious behavior: "Auto-generated if empty"
- format requirements: "Format: system:serviceaccount:{ns}:{name}"
- dependencies: "Requires Standard SKU"
- valid options (when no validation): "patch, rapid, node-image, stable, none"

## prefer concrete over abstract

write for your actual use case.
do not add dynamic blocks, conditionals or merge escapes for imagined future cases.
generalize only when a second real use case forces you to.

if you catch yourself writing:
dynamic blocks nested more than one level deep
boolean flags that toggle whether a resource exists
merge() with an "extra stuff" variable
lookup() to guard nulls your own variables introduced
stop and write the concrete version instead.

## full reference

see references/ for:
- terraform-guidelines.md: full standard (structure, modules, stacks,
  variables, outputs). Read before writing a module or stack
- makefile.md: Makefile patterns, CI gate, commit gate
- opa.md: OPA Rego policies (naming, tagging, network, blast radius)
- testing.md: Terraform native tests (.tftest.hcl)
- lifecycle.md: prevent_destroy, moved, import blocks
