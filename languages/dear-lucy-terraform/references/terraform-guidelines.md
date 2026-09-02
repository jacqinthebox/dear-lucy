---
name: terraform-guidelines
description: Comprehensive Terraform coding standards and best practices.
  Loaded as part of dear-lucy-terraform when writing or reviewing
  Terraform code.
---

# Terraform Clean Coding & Best Practices

## Project Structure

```
project/
├── Makefile                          # Workflow automation
├── scripts/                          # Setup and utility scripts
├── terraform/
│   ├── configs/                      # Per-deployment configuration
│   │   ├── <stack>-<env>.tfvars      # Variable values
│   │   ├── <stack>-<env>.tfbackend   # Backend configuration
│   │   └── <stack>-<env>.yml         # Pipeline parameters
│   ├── modules/                      # Reusable, composable modules
│   │   └── <module>/
│   │       ├── main.tf
│   │       ├── variables.tf
│   │       └── outputs.tf
│   ├── stacks/                       # Deployable units that compose modules
│   │   └── <stack>/
│   │       ├── main.tf
│   │       ├── variables.tf
│   │       ├── outputs.tf
│   │       └── tests/
│   ├── policies/                     # OPA Rego policies
│   │   └── *.rego
│   └── pipelines/                    # CI/CD templates
│       └── *.yml
```

### Key Concepts

| Concept | Purpose | Example |
|---|---|---|
| **Module** | Reusable building block for a single concern | `modules/aks`, `modules/vnet` |
| **Stack** | Deployable unit that composes one or more modules | `stacks/aks`, `stacks/aro` |
| **Config** | A specific deployment instance of a stack | `configs/aks-dev.tfvars` |
| **Policy** | OPA guardrails evaluated against plan output | `policies/naming.rego` |

---

## Prefer Concrete Over Abstract

> **Solve for what you know, not what you imagine.**

Write Terraform for your actual use cases, not a generic SDK that could handle anyone's. If you have one flux configuration with a known post-build pattern, write that. Don't add dynamic blocks, conditional creation, merge maps, and lookup chains "in case someone needs it later."

Generalize when a second real use case forces you to - not before.

### Signs You've Over-Generalized

- A module is just a variable-for-variable pass-through of the underlying resource
- Dynamic blocks nest more than one level deep
- You need `lookup` to guard against nulls your own variable structure introduced
- Boolean flags toggle whether a resource exists at all
- `merge` combines a hardcoded map with an arbitrary "extra stuff" variable

### Example: Over-Engineered

```hcl
# BAD: 3 levels of dynamic nesting, conditional creation, merge escape hatches
dynamic "kustomizations" {
  for_each = { for k in var.kustomizations : k.name => k }
  content {
    name = kustomizations.value.name
    path = kustomizations.value.path
    # ...

    dynamic "post_build" {
      for_each = kustomizations.value.post_build != null ? [kustomizations.value.post_build] : []
      content {
        substitute = lookup(post_build.value, "substitute", null)

        dynamic "substitute_from" {
          for_each = lookup(post_build.value, "substitute_from", [])
          content {
            kind     = substitute_from.value.kind
            name     = substitute_from.value.name
            optional = substitute_from.value.optional
          }
        }
      }
    }
  }
}

resource "kubernetes_config_map_v1" "post_build_cluster_configmap" {
  count = var.create_post_build_configmap ? 1 : 0
  # ...
  data = merge(
    { TENANT_ID = data.azurerm_client_config.this.tenant_id },
    var.post_build_substitutions
  )
}
```

### Example: Concrete and Clear

```hcl
# GOOD: post_build is the same for every kustomization - no need for dynamic
# The configmap is always created - no need for a toggle
dynamic "kustomizations" {
  for_each = { for k in var.kustomizations : k.name => k }
  content {
    name                       = kustomizations.value.name
    path                       = kustomizations.value.path
    garbage_collection_enabled = kustomizations.value.garbage_collection_enabled
    recreating_enabled         = kustomizations.value.recreating_enabled
    sync_interval_in_seconds   = kustomizations.value.sync_interval_in_seconds
    depends_on                 = kustomizations.value.depends_on_kustomizations

    post_build {
      substitute_from {
        kind = "ConfigMap"
        name = "postbuild-cluster-configmap"
      }
    }
  }
}

resource "kubernetes_config_map_v1" "post_build_cluster_configmap" {
  metadata {
    name      = "postbuild-cluster-configmap"
    namespace = var.namespace
  }

  data = {
    TENANT_ID      = data.azurerm_client_config.this.tenant_id
    KEY_VAULT_NAME = "kv-${var.suffix}"
    ESO_CLIENT_ID  = var.enable_eso_identity ? module.eso_identity[0].client_id : ""
  }
}
```

A module that does one concrete thing clearly is more valuable than a module that can theoretically do everything but requires a manual to configure.

---

## Split Stacks at Provider Dependency Chains

> **If a provider is configured from a resource in the same stack, you will get cycles. Split there.**

A stack should contain resources that share the same provider dependency chain. The moment you add a provider (like `kubernetes` or `helm`) that is *configured from the output of a resource* in that same stack (like an AKS cluster), you've created a circular dependency that cannot be resolved within a single state.

### Why Cycles Happen

```
azurerm_kubernetes_cluster → outputs host, CA cert
    ↓
provider "kubernetes" { host = module.aks.host }
    ↓
kubernetes_config_map_v1 → transitive dependency back to VNet/AKS
    ↓
CYCLE
```

The Kubernetes provider depends on AKS existing. AKS depends on the VNet. Any `kubernetes_*` resource with a transitive destroy dependency back into the VNet or AKS graph creates an unresolvable cycle. No amount of `-target`, `depends_on`, or refactoring within the stack fixes this - it's structural.

### The Rule

**Split stacks where providers are configured from resources, not at resource boundaries.**

```
stacks/aks/          → azurerm only (VNet, AKS, VMs, identities)
stacks/aks-gitops/   → kubernetes + helm + azurerm (Flux, configmaps, Helm releases)
```

Everything that only needs `azurerm` can live together - VNets, AKS, VMs, identities, subnets. No cycles because they all use the same provider configured at the provider level.

The `kubernetes` and `helm` providers both go in the gitops stack because they share the same dependency chain - both configured from AKS outputs via remote state:

```hcl
# stacks/aks-gitops/main.tf - no cycle, providers configured from remote state

data "terraform_remote_state" "aks" {
  backend = "azurerm"
  config  = { ... }
}

provider "kubernetes" {
  host                   = data.terraform_remote_state.aks.outputs.host
  cluster_ca_certificate = data.terraform_remote_state.aks.outputs.cluster_ca_certificate
}

provider "helm" {
  kubernetes {
    host                   = data.terraform_remote_state.aks.outputs.host
    cluster_ca_certificate = data.terraform_remote_state.aks.outputs.cluster_ca_certificate
  }
}
```

### What Belongs Together

| Same stack? | Why |
|---|---|
| AKS + VNet + VMs + identities | All `azurerm`, no cross-provider dependency |
| Kubernetes + Helm resources | Same provider dependency chain (both need AKS outputs) |
| AKS + Kubernetes resources | **No** - Kubernetes provider is configured from AKS outputs in the same state |
| AKS + Flux (azurerm-only) | OK if using `azurerm_kubernetes_flux_configuration` without `kubernetes_*` resources |

### Pipeline Sequencing

Two stacks doesn't mean two PRs or two deployments. The pipeline runs them in order:

```yaml
steps:
  - terraform apply -chdir=stacks/aks
  - terraform apply -chdir=stacks/aks-gitops
```

Same PR, same review, same trigger - just no cycle.

---

## Never Apply Around a Broken Design

> **If you need `-target` to get your code to apply, the code is broken - fix the code, not the apply.**

`terraform apply -target` exists for rare surgical recovery, not as a workflow. When a plan fails with a cycle error, dependency issue, or resource conflict, that is Terraform telling you the design is wrong. Targeted applies silence the symptom while fragmenting your state and hiding the root cause.

### What Goes Wrong

1. **State divergence.** Targeted applies only process the named resources. Everything else in the stack is ignored - meaning the state drifts from what a full plan expects. The next full `apply` may produce unexpected changes, destroy-and-recreate cycles, or new errors.

2. **Hidden design flaws.** Cycle errors mean your modules have circular dependencies. `-target` lets you pretend they don't. The next person to run a clean `terraform apply` will hit the same cycle.

3. **Irreversible damage.** Each targeted apply is a partial mutation of real infrastructure. Four targeted applies means four opportunities for resources to be created in an inconsistent order, with missing references, wrong network attachments, or broken IAM bindings.

4. **Unreproducible state.** The only way to recreate the current state is to replay the same sequence of targeted applies in the same order. That is not infrastructure as code - that is a shell history.

### The Rule

```
# NEVER
terraform apply -target=module.vnet
terraform apply -target=module.vm -target=module.windows_dc
terraform apply -target=module.windows_dc          # retry after fixing
terraform apply -target=module.vm -target=module.windows_dc  # add IPs

# ALWAYS
# 1. Fix the cycle error in the code
# 2. Run a clean terraform plan with no -target flags
# 3. Review the full plan
# 4. Apply through the pipeline with approval
```

### If a Plan Fails

- **Cycle error:** You have a circular dependency between modules or resources. Refactor - usually by moving a resource to a different module or breaking the dependency with an explicit input variable instead of a cross-module reference.
- **Dependency ordering issue:** Add an explicit reference so Terraform can infer the order, or in rare cases use `depends_on`. Do not use `-target` to manually sequence applies.
- **Resource conflict:** The resource already exists or has a naming collision. Import it or fix the naming - do not skip past it with `-target`.

### AI Agents and Automation

AI agents and automated tooling must **never** run `terraform apply` without explicit human approval. This is non-negotiable. An agent that runs four targeted applies to work around a design flaw has caused four times the damage, not solved one problem.

If an automated process encounters a plan failure, it must:
1. Stop
2. Report the error
3. Wait for a human to decide the path forward

---

## Modules

Modules are **reusable, single-purpose building blocks**. They know nothing about where or how they're deployed.

### File Layout

Every module must contain at minimum:

```
modules/<name>/
├── main.tf           # Resources
├── variables.tf      # Inputs
├── outputs.tf        # Outputs
└── terraform.tf      # (optional) Provider version constraints if module-specific
```

### Design Rules

```hcl
# DO: Keep modules focused on a single resource group / concern
# modules/vnet/ manages VNet + subnets + NSGs
# modules/aks/ manages AKS cluster + node pools

# DO: Accept all environment-varying values as variables
variable "resource_group_name" {
  type        = string
  description = "Name of the resource group to deploy into."
}

# DON'T: Hardcode provider configuration inside a module
# DON'T: Hardcode resource group names, locations, or naming prefixes
# DON'T: Reference other modules directly - let the stack wire them together
```

### Variable Conventions

```hcl
# Every variable gets type + description
variable "vnet_address_space" {
  type        = list(string)
  description = "Address space for the virtual network."
}

# Use validation blocks for constrained inputs
variable "sku_tier" {
  type        = string
  description = "SKU tier for the AKS cluster."

  validation {
    condition     = contains(["Free", "Standard", "Premium"], var.sku_tier)
    error_message = "SKU tier must be Free, Standard, or Premium."
  }
}

# Mark sensitive inputs
variable "client_secret" {
  type        = string
  description = "Service principal client secret."
  sensitive   = true
}

# Prefix booleans with enable_, is_, or has_
variable "enable_monitoring" {
  type        = bool
  description = "Whether to enable Azure Monitor integration."
  default     = false
}

# Use sensible defaults only for genuinely optional, non-environment-specific values
# Leave environment-specific values without defaults - force the config to provide them
```

### Output Conventions

```hcl
# Always include a description
output "cluster_id" {
  description = "The resource ID of the AKS cluster."
  value       = azurerm_kubernetes_cluster.this.id
}

# Only expose values that stacks or other consumers actually need
# Mark sensitive outputs
output "kube_config" {
  description = "Raw kubeconfig for the AKS cluster."
  value       = azurerm_kubernetes_cluster.this.kube_config_raw
  sensitive   = true
}
```

### Module Nesting

Nesting modules is allowed (e.g., `modules/authorization/federated_identity/`) but limit depth to **two levels**. If you need deeper nesting, consider flattening or splitting the module.

---

## Stacks

Stacks are **deployable units** that compose modules into a working system. A stack is what you run `terraform apply` against.

### File Layout

```
stacks/<name>/
├── main.tf           # Module calls and glue resources
├── variables.tf      # All inputs (fed from configs)
├── outputs.tf        # Values surfaced after deploy
└── tests/            # Terraform-native or integration tests
    └── *.tftest.hcl
```

### Design Rules

```hcl
# Stacks compose modules - they are the wiring layer
module "vnet" {
  source = "../../modules/vnet"

  resource_group_name = azurerm_resource_group.this.name
  location            = var.location
  vnet_name           = "${var.name_prefix}-vnet"
  address_space       = var.vnet_address_space
  subnets             = var.subnets

  tags = local.common_tags
}

module "aks" {
  source = "../../modules/aks"

  resource_group_name = azurerm_resource_group.this.name
  location            = var.location
  cluster_name        = "${var.name_prefix}-aks"
  vnet_subnet_id      = module.vnet.subnet_ids["aks"]
  # ...

  tags = local.common_tags
}
```

```hcl
# DO: Create the resource group in the stack, not in modules
resource "azurerm_resource_group" "this" {
  name     = "${var.name_prefix}-rg"
  location = var.location
  tags     = local.common_tags
}

# DO: Define provider and backend configuration in the stack
terraform {
  required_version = ">= 1.5.0"

  backend "azurerm" {}    # Configured via .tfbackend config file

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

provider "azurerm" {
  features {}
}
```

```hcl
# DO: Use locals for shared values across module calls
locals {
  common_tags = {
    Environment = var.environment
    Project     = var.project
    ManagedBy   = "terraform"
    Stack       = var.stack_name
  }
}

# DON'T: Duplicate resource logic that belongs in a module
# DON'T: Have a stack call dozens of unrelated modules - split into separate stacks
```

### Stack Variables

Stack variables mirror what the configs provide. Keep them well-organized:

```hcl
# variables.tf - ordered by category

# --- Identity & Naming ---
variable "name_prefix" {
  type        = string
  description = "Prefix for all resource names."
}

variable "environment" {
  type        = string
  description = "Deployment environment identifier."
}

# --- Location ---
variable "location" {
  type        = string
  description = "Azure region for deployment."
}

# --- Networking ---
variable "vnet_address_space" {
  type        = list(string)
  description = "Address space for the VNet."
}

# --- Cluster ---
variable "kubernetes_version" {
  type        = string
  description = "Kubernetes version for AKS."
}
```

---

## Configs

Configs are **per-deployment parameter sets**. Each deployment of a stack gets a triplet of files.

### Naming Convention

```
configs/<stack>-<identifier>.tfvars       # Variable values
configs/<stack>-<identifier>.tfbackend    # Remote state backend config
configs/<stack>-<identifier>.yml          # Pipeline parameters (CI/CD)
```

Examples: `aks-dev.tfvars`, `aro-sub01.tfbackend`, `gitops-sub01.yml`

### Usage

```bash
# Initialize with backend config
terraform -chdir=terraform/stacks/aks init \
  -backend-config=../../configs/aks-dev.tfbackend

# Plan with variable config
terraform -chdir=terraform/stacks/aks plan \
  -var-file=../../configs/aks-dev.tfvars \
  -out=aks-dev.tfplan

# Apply the reviewed plan
terraform -chdir=terraform/stacks/aks apply aks-dev.tfplan
```

### Rules

```hcl
# configs/aks-dev.tfvars

# DO: Provide all required variables - no guessing
name_prefix        = "myapp-dev"
environment        = "dev"
location           = "eastus"
kubernetes_version = "1.28"

# DO: Keep config files minimal - only values that differ per deployment
# DON'T: Put secrets in tfvars - use Key Vault or pipeline secrets
# DON'T: Commit .tfbackend files with storage account keys (use MSI or SAS)
```

```hcl
# configs/aks-dev.tfbackend

resource_group_name  = "tfstate-rg"
storage_account_name = "myapptfstate"
container_name       = "tfstate"
key                  = "aks-dev.tfstate"
```

### Config Completeness

Every stack deployment must have **all three files** unless the stack doesn't use a CI pipeline (in which case the `.yml` can be omitted). The `.tfbackend` is required for any remote state.

---

## Tests

Tests live inside each stack at `stacks/<name>/tests/`.

### Terraform Native Tests (.tftest.hcl)

```hcl
# stacks/aks/tests/validation.tftest.hcl

# Unit test - validate plan without deploying
run "validates_cluster_name" {
  command = plan

  variables {
    name_prefix        = "test"
    environment        = "dev"
    location           = "eastus"
    kubernetes_version = "1.28"
    # ...
  }

  assert {
    condition     = azurerm_kubernetes_cluster.this.name == "test-aks"
    error_message = "Cluster name should follow naming convention."
  }
}

# Integration test - deploy and verify
run "deploys_successfully" {
  command = apply

  variables {
    name_prefix = "tftest-${run.id}"
    environment = "test"
    location    = "eastus"
    # ...
  }

  assert {
    condition     = output.cluster_id != ""
    error_message = "Cluster ID should not be empty after deployment."
  }
}
```

### Test Guidelines

- **Every stack should have at least `plan`-level tests** validating naming, structure, and variable constraints.
- Use `command = plan` for fast, cost-free validation tests.
- Use `command = apply` sparingly - only for critical integration scenarios.
- Test names should describe *what is being validated*, not *how*.
- Use ephemeral naming (`tftest-${run.id}`) in integration tests to avoid conflicts.
- Run tests in CI on every PR: `terraform test -chdir=terraform/stacks/aks`.

---

## OPA Policies

Policies in `terraform/policies/` provide automated guardrails evaluated against `terraform plan` output.

### Organizing Policies

| Policy File | Purpose |
|---|---|
| `naming.rego` | Enforce naming conventions across all resources |
| `tagging.rego` | Require mandatory tags (Environment, Project, ManagedBy) |
| `network.rego` | Prevent overly permissive NSG/firewall rules |
| `aks_security.rego` | AKS-specific security requirements |
| `blast_radius.rego` | Limit number of resources changed in a single apply |
| `destructive.rego` | Flag or block resource deletions in prod |

### Policy Guidelines

```rego
# naming.rego
package terraform.naming

# DO: Write clear deny messages that help the developer fix the issue
deny[msg] {
    resource := input.resource_changes[_]
    resource.type == "azurerm_resource_group"
    name := resource.change.after.name
    not regex.match(`^[a-z]+-[a-z]+-rg$`, name)
    msg := sprintf(
        "Resource group '%s' does not follow naming convention: <project>-<env>-rg",
        [name]
    )
}

# DO: Keep policies focused - one file per concern
# DO: Include the resource name/type in deny messages for easy debugging
# DON'T: Write policies so strict they block legitimate work
# DON'T: Hardcode environment-specific values - parameterize via policy data
```

### Running Policies

```bash
# Generate plan JSON
terraform plan -out=tfplan
terraform show -json tfplan > tfplan.json

# Evaluate policies
opa eval --data terraform/policies/ --input tfplan.json "data.terraform.naming.deny"
opa eval --data terraform/policies/ --input tfplan.json "data.terraform.tagging.deny"
```

---

## Naming Conventions

### Terraform Identifiers (in .tf files)

```hcl
# snake_case for all Terraform names
resource "azurerm_kubernetes_cluster" "this" {}     # good
resource "azurerm_kubernetes_cluster" "my-aks" {}   # bad - use underscores

# Use "this" when there's only one resource of a type in a module
resource "azurerm_virtual_network" "this" {}        # good - unambiguous

# Use descriptive names when there are multiple
resource "azurerm_subnet" "aks" {}
resource "azurerm_subnet" "appgw" {}

# Don't repeat the resource type in the name
resource "azurerm_kubernetes_cluster" "aks_cluster" {}  # bad - redundant
```

### Azure Resource Names (cloud-side)

```hcl
# Use hyphens, match your naming.rego policy
locals {
  name_prefix = "${var.project}-${var.environment}"
}

# Examples:
# myapp-dev-rg
# myapp-dev-aks
# myapp-dev-vnet
```

### File and Directory Names

- **Modules**: `snake_case` (e.g., `azure_monitor_workspace`, `log_analytics`)
- **Stacks**: `kebab-case` (e.g., `gitops-bootstrap`, `gitops-bootstrap-crc`)
- **Configs**: `<stack>-<identifier>` pattern (e.g., `aks-dev`, `aro-sub01`)

Pick one convention and document it. If mixing (as above), make the rule explicit: modules use snake_case because they map to Terraform identifiers; stacks and configs use kebab-case because they map to deployment names.

---

## Variables and Locals

```hcl
# Use locals to reduce repetition across module calls
locals {
  common_tags = {
    Environment = var.environment
    Project     = var.project
    ManagedBy   = "terraform"
  }
  name_prefix = "${var.project}-${var.environment}"
}

# Use for_each over count when resources need stable identities
resource "azurerm_subnet" "this" {
  for_each = var.subnets

  name                 = each.key
  resource_group_name  = var.resource_group_name
  virtual_network_name = azurerm_virtual_network.this.name
  address_prefixes     = [each.value.address_prefix]
}

# Use count only for simple on/off toggles
resource "azurerm_monitor_diagnostic_setting" "this" {
  count = var.enable_monitoring ? 1 : 0
  # ...
}
```

---

## Formatting and Style

```hcl
# Run terraform fmt before every commit

# Align = signs within a block
resource "azurerm_kubernetes_cluster" "this" {
  name                = "${var.name_prefix}-aks"
  location            = var.location
  resource_group_name = var.resource_group_name
  dns_prefix          = var.dns_prefix
  kubernetes_version  = var.kubernetes_version

  default_node_pool {
    name       = "system"
    node_count = var.system_node_count
    vm_size    = var.system_vm_size
  }

  tags = var.tags
}
```

**Argument ordering within a resource block:**
1. `count` / `for_each`
2. Identity arguments (`name`, `location`, `resource_group_name`)
3. Configuration arguments
4. Nested blocks
5. `depends_on`
6. `lifecycle`
7. `tags`

---

## State Management

```hcl
# Backend is configured per-config via .tfbackend files
terraform {
  backend "azurerm" {}   # Partial config - filled by -backend-config flag
}
```

**Rules:**
- One state file per config (stack + deployment combination).
- State key in `.tfbackend` must match the config name (e.g., `aks-dev.tfstate`).
- Always enable encryption (Azure Storage encrypts at rest by default).
- Use storage account access controls - never store keys in `.tfbackend` files.
- Never commit `.tfstate` files.

---

## Version Constraints

```hcl
# In every stack's terraform.tf
terraform {
  required_version = ">= 1.5.0, < 2.0.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
    azuread = {
      source  = "hashicorp/azuread"
      version = "~> 2.0"
    }
  }
}
```

- Pin `required_version` and all provider versions.
- Use `~>` for patch-level flexibility.
- Modules may optionally have their own `terraform.tf` if they require specific provider features.

---

## Security

```hcl
# Never put secrets in .tf or .tfvars files
# Use Azure Key Vault + data sources
data "azurerm_key_vault_secret" "db_password" {
  name         = "db-password"
  key_vault_id = var.key_vault_id
}

# Avoid wildcard / overly permissive rules
# Bad:
resource "azurerm_network_security_rule" "allow_all" {
  source_address_prefix = "*"           # flagged by network.rego
  # ...
}

# Good:
resource "azurerm_network_security_rule" "allow_internal" {
  source_address_prefix = "10.0.0.0/8"
  # ...
}

# Protect critical resources
resource "azurerm_kubernetes_cluster" "this" {
  # ...
  lifecycle {
    prevent_destroy = true
  }
}
```

**Checklist:**
- No secrets in code or configs - use Key Vault or pipeline secrets.
- Least-privilege managed identities over service principal secrets.
- `network.rego` catches overly permissive NSG rules.
- `tagging.rego` enforces mandatory tags on all resources.
- `destructive.rego` flags resource deletions in sensitive configs.
- `prevent_destroy` on clusters, databases, and state-bearing resources.

---

## CI/CD Workflow

### Pipeline Flow

```
PR opened
  -> terraform fmt -check
  -> terraform validate
  -> terraform plan -out=tfplan
  -> OPA policy evaluation against plan JSON
  -> Plan output posted to PR comment

Merge to main
  -> terraform apply tfplan (with approval gate for prod configs)
```

### Makefile Targets

Keep the `Makefile` as the single entry point for both local dev and CI:

```makefile
# Usage: make plan CONFIG=aks-dev
plan:
	terraform -chdir=terraform/stacks/$(STACK) init \
		-backend-config=../../configs/$(CONFIG).tfbackend
	terraform -chdir=terraform/stacks/$(STACK) plan \
		-var-file=../../configs/$(CONFIG).tfvars \
		-out=$(CONFIG).tfplan

apply:
	terraform -chdir=terraform/stacks/$(STACK) apply $(CONFIG).tfplan

test:
	terraform -chdir=terraform/stacks/$(STACK) test

policy-check:
	terraform show -json $(CONFIG).tfplan > $(CONFIG).json
	opa eval --data terraform/policies/ --input $(CONFIG).json "data.terraform"
```

### Pre-Commit

Enforce in CI and recommend locally:
- `terraform fmt -check`
- `terraform validate`
- `tflint`
- `checkov` or `tfsec` for security scanning
- OPA policy evaluation

---

## Lifecycle and Safety

```hcl
# Protect critical resources from accidental deletion
lifecycle {
  prevent_destroy = true
}

# Use create_before_destroy for zero-downtime replacements
lifecycle {
  create_before_destroy = true
}

# Use moved blocks for refactoring - never manual state surgery
moved {
  from = module.old_name
  to   = module.new_name
}

# Use import blocks (Terraform 1.5+) for adopting existing resources
import {
  to = azurerm_resource_group.this
  id = "/subscriptions/.../resourceGroups/myapp-dev-rg"
}
```

---

## Common Anti-Patterns

| Anti-Pattern | Better Approach |
|---|---|
| Module that creates its own resource group | Stack creates the RG, passes it to modules |
| Hardcoded values in modules | Variables with validation |
| `depends_on` everywhere | Let Terraform infer from resource references |
| One giant stack with everything | Smaller stacks with clear boundaries |
| Duplicating module logic across stacks | Extract into a shared module |
| Secrets in `.tfvars` | Key Vault data sources or pipeline secrets |
| Running `apply -auto-approve` in prod | Plan file + approval gate |
| No tests | At minimum `plan`-level tests per stack |
| No OPA policies | Guardrails catch what code review misses |
| Nested dynamic blocks for static patterns | Write the concrete block directly |
| Boolean toggle for resource that always exists | Remove the conditional |
| `merge` with "extra stuff" variable | Define the known data explicitly |
| AKS + Kubernetes resources in one stack | Split at the provider dependency chain |
| `terraform apply -target` to work around errors | Fix the design flaw causing the error |
| Multiple targeted applies to build up state | One clean `apply` that works end-to-end |
| AI agent running `apply` without approval | Stop, report, wait for human decision |

---

## Summary Checklist

- [ ] Modules: single-purpose, `main.tf` / `variables.tf` / `outputs.tf`, no hardcoded values
- [ ] Stacks: compose modules, own their provider/backend config, contain tests
- [ ] Configs: triplet of `.tfvars` / `.tfbackend` / `.yml` per deployment
- [ ] Tests: at least `plan`-level `.tftest.hcl` per stack
- [ ] Policies: OPA Rego covering naming, tagging, network, security, blast radius
- [ ] Concrete over abstract: no premature generalization, no framework-building
- [ ] Split stacks at provider dependency chains, not at resource boundaries
- [ ] Never `-target` around broken designs - fix the code, apply clean
- [ ] No manual `terraform apply` - pipeline only, with human approval
- [ ] Every variable has `type`, `description`, and validation where useful
- [ ] Every output has a `description`
- [ ] `snake_case` for Terraform identifiers, `kebab-case` for cloud resource names
- [ ] `for_each` over `count` for named resources
- [ ] No secrets in code - Key Vault or pipeline secrets only
- [ ] `prevent_destroy` on critical resources
- [ ] `terraform fmt` and `terraform validate` enforced in CI
- [ ] Pinned Terraform and provider versions
- [ ] Makefile as single entry point for plan/apply/test/policy-check

## Sources

| Claim                                                             | Authority                                                                                                | Checked    |
|-------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------|------------|
| Standard module layout (main.tf, variables.tf, outputs.tf)        | https://developer.hashicorp.com/terraform/language/modules/develop/structure (standard module structure) | 2026-07-28 |
| terraform.tf holds the terraform block, not versions.tf           | https://developer.hashicorp.com/terraform/language/style (style guide, file names)                       | 2026-07-29 |
| snake_case names, variable type + description, output description | https://developer.hashicorp.com/terraform/language/style (Terraform style guide)                         | 2026-07-28 |
| -target only for exceptional situations, not routine use          | https://developer.hashicorp.com/terraform/cli/commands/apply (resource targeting)                        | 2026-07-28 |
| Partial backend configuration via -backend-config                 | https://developer.hashicorp.com/terraform/language/backend (partial configuration)                       | 2026-07-28 |
| Native tests in .tftest.hcl with plan/apply run blocks            | https://developer.hashicorp.com/terraform/language/tests (Terraform test framework)                      | 2026-07-28 |
| moved blocks for refactoring, never state mv                      | https://developer.hashicorp.com/terraform/language/block/moved (moved block reference)                   | 2026-07-28 |
| import blocks for adopting resources (Terraform 1.5+)             | https://developer.hashicorp.com/terraform/language/block/import (import block reference)                 | 2026-07-28 |
| for_each over count for distinct instances                        | https://developer.hashicorp.com/terraform/language/meta-arguments/count (count vs for_each)              | 2026-07-28 |
