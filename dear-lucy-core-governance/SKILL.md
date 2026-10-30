---
name: dear-lucy-core-governance
description: >-
  Governance rules for all cloud resources. Load when creating,
  naming or modifying any resource on any cloud. Covers naming
  conventions, pipeline identity, automation rules and Azure
  Policy guidelines.
---

# Governance

These rules define what is allowed. They apply to every resource,
every cloud, every project.

Lucy assumes a CAF-compliant landing zone is already in place.
These rules govern platform engineering work on top of it.

---

## Naming conventions

### Pre-creation checklist

Before creating any resource, verify ALL of these:

- [ ] Name is lowercase only (no uppercase)
- [ ] Separators are hyphens (not underscores)
- [ ] No spaces, no special characters
- [ ] Name follows the project pattern, default `<resource>-<workload>-<env>-<region>-<instance>`.
      A single-environment or single-region project may drop `env` or `region`;
      the project AGENTS.md decides. Do not invent a pattern.
- [ ] Environment code matches project (dev/acc/prd or customer-specific)
- [ ] CIA tag is present

Storage accounts (Azure):
- [ ] 3-24 characters
- [ ] No hyphens (Azure limitation)
- [ ] Globally unique

Wrong names cannot be renamed. They must be destroyed and recreated.

### Environment codes

Specific codes depend on customer SDLC policy.
Check project AGENTS.md for customer-specific codes.

Common examples: `dev`, `tst`, `acc`, `prd`, `ci`, `blue`, `green`

### CAF pattern

Project or subscription:
```
<workload>-<env>
```
Workload can be customer name, project name or app name or purpose.

Resources within:
```
<resource>-<workload>-<env>-<region>-<instance>
```
If multiple resources of same type, add purpose:
```
<resource>-<purpose>-<workload>-<env>-<region>-<instance>
```

Azure examples:

| resource             | pattern                                   | example                |
|----------------------|-------------------------------------------|------------------------|
| resource group       | `rg-<workload>-<env>-<region>-<instance>` | `rg-tfstate-dev-we-01` |
| storage account      | `sa<workload><env><region><instance>`     | `satfstatedevwe01`     |
| container            | `<workload>-<env>`                        | `tfstate-dev`          |
| managed identity     | `mi-<workload>-<env>-<region>-<instance>` | `mi-tfstate-dev-we-01` |
| federated credential | `fc-<provider>-<env>`                     | `fc-github-dev`        |

Scaleway examples:

| resource          | pattern                                  | example                |
|-------------------|------------------------------------------|------------------------|
| project           | `<customer>-<workload>-<env>`            | `acme-platform-dev`    |
| project (minimal) | `<customer>-<workload>`                  | `acme-platform`        |
| kapsule cluster   | `<resource>-<workload>-<env>-<instance>` | `kapsule-haven-dev-01` |
| private network   | `<resource>-<workload>-<env>-<instance>` | `pn-haven-dev-01`      |

### Cloud-specific constraints

Azure storage accounts: 3-24 chars, lowercase + numbers only, no hyphens, globally unique.

### Resource tags

All cloud resources must have a CIA tag for security classification.

Azure:
```hcl
tags = {
  cia = "NNN"   # confidentiality-integrity-availability, 1=high 2=medium 3=low
}
```

Scaleway:
```hcl
tags = ["cia=NNN"]   # confidentiality-integrity-availability, 1=high 2=medium 3=low
```

Azure region codes:

| code   | region        |
|--------|---------------|
| `we`   | westeurope    |
| `ne`   | northeurope   |
| `sc`   | swedencentral |
| `eus`  | eastus        |
| `eus2` | eastus2       |
| `wus`  | westus        |
| `wus2` | westus2       |

---

### Kubernetes: resource naming

```
<workload>-<kind>
```

Examples:
- `mailchat-config` (configmap)
- `mailchat-secret` (secret)
- `mailchat-celery-worker` (deployment component)
- `pg-mailchat-secret` (database secret)

### Kubernetes: standard labels

Always apply these labels to all resources:

```yaml
metadata:
  labels:
    app: <service-name>
    app.kubernetes.io/name: <app>
    app.kubernetes.io/component: <role>
    app.kubernetes.io/part-of: <system>
    cia: "NNN"   # confidentiality-integrity-availability, 1=high 2=medium 3=low
```

For Prometheus ServiceMonitor discovery, add:
```yaml
    release: monitoring
```

### Kubernetes: annotation conventions

| annotation                              | purpose                       | example            |
|-----------------------------------------|-------------------------------|--------------------|
| `reloader.stakater.com/auto`            | auto-restart on config change | `"true"`           |
| `cert-manager.io/cluster-issuer`        | TLS certificate issuer        | `letsencrypt-prod` |
| `nginx.ingress.kubernetes.io/limit-rps` | rate limiting                 | `"50"`             |

---

## Pipeline identity

Every project needs a dedicated non-human identity for CI/CD automation.
Never use personal credentials in pipelines.

### Azure: OIDC federation

Use a managed identity with a federated credential.
Never use service principals with secrets for pipelines.
```
managed identity:     mi-<workload>-<env>-<region>-<instance>
federated credential: fc-<provider>-<env>
scope:                subscription level, contributor role
```

Setup pattern:
1. Create managed identity
2. Create federated credential linked to your CI/CD provider
3. Assign contributor role at subscription scope
4. Configure CI/CD with client id and tenant id, no secret needed

### Scaleway: IAM application

Use an IAM application scoped to the project.
Never use personal API keys in pipelines.

Required permission sets for a Terraform pipeline:
```
KubernetesFullAccess
VPCFullAccess
VPCGatewayFullAccess
BlockStorageFullAccess
PrivateNetworksFullAccess
IPAMFullAccess
InstancesFullAccess
ProjectReadOnly
```

Setup pattern:
1. Create IAM application in Scaleway console
2. Create policy with above permission sets scoped to project
3. Generate API key for the application
4. Store credentials as CI/CD variables, never in code:
   SCW_ACCESS_KEY
   SCW_SECRET_KEY
   SCW_DEFAULT_PROJECT_ID
   SCW_DEFAULT_ORGANIZATION_ID

---

## Automation rules

Everything as code, no exceptions.

Before making any change:

- [ ] Change is in code (not manual/ClickOps)
- [ ] No hardcoded resource IDs or subscription IDs
- [ ] Using scoped role (not owner/admin)
- [ ] Credentials not shared between environments
- [ ] Resource name follows naming pattern
- [ ] Change goes through CI/CD pipeline (not local)
- [ ] Quick fixes registered in backlog

## 4-eyes principle

No change goes to production without a second pair of eyes.

- [ ] All infrastructure changes via pull request
- [ ] At least one approval before merge
- [ ] No direct commits to main/production
- [ ] Human approval for production deployments

Enforced by branch policies and hooks, not by trust.
