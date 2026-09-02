---
name: lifecycle
description: Terraform lifecycle patterns.
  Reference for languages/terraform skill.
---

# Lifecycle Patterns

Protect resources, refactor safely, import existing infrastructure.

---

## prevent_destroy

Protect critical resources from accidental deletion:

```hcl
resource "azurerm_kubernetes_cluster" "this" {
  name                = var.cluster_name
  # ...

  lifecycle {
    prevent_destroy = true
  }
}
```

Use for:
- Clusters
- Databases
- Storage accounts with data
- State-bearing resources

Terraform will error if a plan would destroy this resource.

---

## create_before_destroy

Zero-downtime replacements:

```hcl
resource "azurerm_public_ip" "this" {
  name = var.name
  # ...

  lifecycle {
    create_before_destroy = true
  }
}
```

New resource is created before old is destroyed.
Use for resources that others depend on.

---

## ignore_changes

Ignore external modifications:

```hcl
resource "azurerm_kubernetes_cluster" "this" {
  # ...

  lifecycle {
    ignore_changes = [
      default_node_pool[0].node_count,  # Managed by autoscaler
      tags["LastModified"],              # Set by external process
    ]
  }
}
```

Use sparingly. Prefer fixing the root cause over ignoring drift.

---

## moved Blocks

Refactor without destroying resources:

```hcl
# Renamed module
moved {
  from = module.old_name
  to   = module.new_name
}

# Moved resource to module
moved {
  from = azurerm_resource_group.this
  to   = module.rg.azurerm_resource_group.this
}

# Renamed resource
moved {
  from = azurerm_storage_account.legacy
  to   = azurerm_storage_account.this
}
```

Run `terraform plan` to verify the move is detected.
Never use manual `terraform state mv`.

---

## import Blocks

Adopt existing resources (Terraform 1.5+):

```hcl
import {
  to = azurerm_resource_group.this
  id = "/subscriptions/xxx/resourceGroups/my-rg"
}

import {
  to = azurerm_kubernetes_cluster.this
  id = "/subscriptions/xxx/resourceGroups/my-rg/providers/Microsoft.ContainerService/managedClusters/my-aks"
}
```

Run `terraform plan` to generate configuration.
Remove the import block after successful import.

---

## replace_triggered_by

Force replacement when dependencies change:

```hcl
resource "azurerm_kubernetes_cluster_node_pool" "user" {
  # ...

  lifecycle {
    replace_triggered_by = [
      azurerm_kubernetes_cluster.this.id
    ]
  }
}
```

Node pool is recreated when cluster is recreated.

---

## Lifecycle Guidelines

| Situation | Use |
|-----------|-----|
| Critical resource, never delete | `prevent_destroy = true` |
| Resource others depend on | `create_before_destroy = true` |
| External process modifies field | `ignore_changes = [field]` |
| Renaming resource or module | `moved` block |
| Adopting existing infrastructure | `import` block |
| Cascading replacements | `replace_triggered_by` |

---

## Never Do

```hcl
# Don't ignore everything
lifecycle {
  ignore_changes = all  # BAD: hides all drift
}

# Don't use manual state commands
terraform state mv ...   # BAD: use moved blocks
terraform state rm ...   # BAD: resources get orphaned
```

Lifecycle blocks are code. Manual state surgery is not.

## Sources

| Claim                                                         | Authority                                                                                             | Checked    |
|---------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|------------|
| prevent_destroy errors on plans that destroy the resource     | https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle (lifecycle meta-argument) | 2026-07-28 |
| create_before_destroy creates replacement before destroying   | https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle (lifecycle meta-argument) | 2026-07-28 |
| ignore_changes skips externally-managed attribute drift       | https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle (lifecycle meta-argument) | 2026-07-28 |
| replace_triggered_by replaces resource when references change | https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle (lifecycle meta-argument) | 2026-07-28 |
| moved blocks over manual terraform state mv                   | https://developer.hashicorp.com/terraform/language/modules/develop/refactoring (module refactoring)   | 2026-07-28 |
| import blocks adopt existing resources (Terraform 1.5+)       | https://developer.hashicorp.com/terraform/language/block/import (import block reference)              | 2026-07-28 |
