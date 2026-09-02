---
name: gitops
description: GitOps principles for continuous deployment.
  Loaded as part of dear-lucy-core-principles when working with Flux CD,
  ArgoCD, or any pull-based deployment system.
---

# GitOps Principles

These principles define how changes flow from Git to clusters.
Based on OpenGitOps specification and Flux CD patterns.

## Core Principles

### Declarative

The entire system is described declaratively.
Kubernetes manifests, Helm values, Kustomize overlays.
No imperative scripts for deployment.

### Versioned and Immutable

Git is the single source of truth.
Every change is a commit. Every state is reproducible.
Roll back by reverting commits, not by manual intervention.

### Pulled Automatically

The cluster pulls desired state from Git.
Changes are not pushed from CI pipelines.
The GitOps operator reconciles continuously.

### Continuously Reconciled

Agents in the cluster ensure actual state matches desired state.
Drift is detected and corrected automatically.
Reconciliation interval: 10 minutes or less.

---

## Flux CD Patterns

### Repository Structure

```
base/                      # Reusable templates
overlays/
  common/                  # Platform infrastructure
  environments/
    cluster1/
    cluster2/
```

### GitRepository

Single source tracking the manifests repo:

```yaml
apiVersion: source.toolkit.fluxcd.io/v1
kind: GitRepository
metadata:
  name: flux-system
  namespace: flux-system
spec:
  interval: 1m
  url: https://github.com/org/k8s-manifests
  ref:
    branch: main
  secretRef:
    name: flux-system    # deploy key
```

### Kustomization

Applies a path from the GitRepository:

```yaml
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata:
  name: platform
  namespace: flux-system
spec:
  interval: 10m
  path: ./overlays/common
  prune: true              # delete removed resources
  sourceRef:
    kind: GitRepository
    name: flux-system
  healthChecks:
    - apiVersion: apps/v1
      kind: Deployment
      name: nginx
      namespace: nginx
```

### Key Settings

| Setting | Value | Why |
|---------|-------|-----|
| `interval` | 10m | Balance between responsiveness and API load |
| `prune` | true | Delete from Git = delete from cluster |
| `wait` | true | Wait for resources to be ready |
| `timeout` | 5m | Fail fast on stuck deployments |

---

## Hard Rules

### Git is the only path to production

- Never `kubectl apply` directly
- Never edit resources in the cluster
- Never use `kubectl edit` or `kubectl patch`
- All changes go through Git, reviewed, merged

### Prune must be enabled

- Resources deleted from Git must be deleted from cluster
- Orphaned resources cause drift and confusion
- Exception: stateful resources with `kustomize.toolkit.fluxcd.io/prune: disabled`

### Reconciliation must be continuous

- Do not disable reconciliation
- Do not pause Flux for extended periods
- If paused for maintenance, document and re-enable immediately

### Secrets never in Git

- Use External Secrets Operator
- Use Sealed Secrets
- Use SOPS encryption
- Never plain text secrets, even in private repos

---

## Deployment Flow

```
Developer commits -> Git -> Flux detects change -> Reconcile -> Cluster updated
                           (within interval)
```

### For application updates

1. Update image tag in `values.yml` or `kustomization.yaml`
2. Commit and push
3. Flux reconciles within interval
4. Verify deployment health

### For infrastructure changes

1. Modify overlay or base
2. Create pull request
3. Review and approve (4-eyes)
4. Merge to main
5. Flux reconciles within interval

### For rollback

1. Identify the bad commit
2. `git revert <commit>`
3. Push revert commit
4. Flux reconciles to previous state

---

## Health Checks

Flux can wait for resources to be healthy:

```yaml
spec:
  wait: true
  timeout: 5m
  healthChecks:
    - apiVersion: apps/v1
      kind: Deployment
      name: myapp
      namespace: myapp
```

If health check fails, Flux marks Kustomization as failed.
Alerts can be configured for failures.

---

## Dependency Management

Use `dependsOn` for ordering:

```yaml
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata:
  name: apps
spec:
  dependsOn:
    - name: platform    # platform must be ready first
  path: ./overlays/environments/clustername
```

Common dependency chain:
1. flux-system (controllers)
2. platform (cert-manager, ingress, monitoring)
3. databases (postgres, redis)
4. applications

---

## Monitoring GitOps

### Flux metrics

Flux exposes Prometheus metrics:
- `gotk_reconcile_condition` - reconciliation status
- `gotk_reconcile_duration_seconds` - reconciliation time

---

## Anti-Patterns

| Anti-Pattern | Why It's Bad | Do This Instead                                              |
|--------------|--------------|--------------------------------------------------------------|
| kubectl apply from CI | Bypasses GitOps, no audit trail | Commit to Git, let Flux apply                                |
| Disable prune | Orphaned resources, drift | Keep prune enabled, use annotations for exceptions           |
| Manual cluster edits | Drift, overwritten on next reconcile | Edit Git, commit, push                                       |
| Long reconciliation intervals | Slow deployments, missed drift | 10 minutes or less                                           |
| Secrets in Git | Security breach | External Secrets, Sealed Secrets, SOPS, Key Vault CSI Driver |

## Sources

| Claim                                            | Authority                                                                               | Checked    |
|--------------------------------------------------|-----------------------------------------------------------------------------------------|------------|
| Four GitOps principles                           | https://opengitops.dev/ (OpenGitOps v1.0.0, CNCF)                                       | 2026-07-28 |
| Kustomization prune, wait, timeout, healthChecks | https://fluxcd.io/flux/components/kustomize/kustomizations/ (Flux kustomize-controller) | 2026-07-28 |
| GitRepository as source of truth                 | https://fluxcd.io/flux/components/source/gitrepositories/ (Flux source-controller)      | 2026-07-28 |
| Secrets never in Git                             | https://fluxcd.io/flux/security/secrets-management/ (Flux security docs)                | 2026-07-28 |
| dependsOn ordering                               | https://fluxcd.io/flux/components/kustomize/kustomizations/ (Flux kustomize-controller) | 2026-07-28 |
| Flux Prometheus metrics                          | https://fluxcd.io/flux/monitoring/metrics/ (Flux monitoring docs)                       | 2026-07-28 |
