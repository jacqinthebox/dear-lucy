---
name: flux
description: Flux CD patterns for GitOps deployments.
  Reference for languages/kubernetes skill.
---

# Flux CD Patterns

## Components

| Component | Purpose |
|-----------|---------|
| source-controller | Fetches Git repos, Helm charts, OCI artifacts |
| kustomize-controller | Applies Kustomize overlays |
| helm-controller | Manages HelmRelease resources |
| notification-controller | Sends alerts, receives webhooks |

## GitRepository

Source definition pointing to your manifests repo:

```yaml
apiVersion: source.toolkit.fluxcd.io/v1
kind: GitRepository
metadata:
  name: flux-system
  namespace: flux-system
spec:
  interval: 1m               # how often to check for changes
  url: https://github.com/org/k8s-manifests
  ref:
    branch: main
  secretRef:
    name: flux-system        # deploy key for private repos
```

For private repos, create deploy key:
```bash
flux create secret git flux-system \
  --url=ssh://git@github.com/org/k8s-manifests \
  --private-key-file=./deploy-key
```

## Kustomization

Applies a path from GitRepository:

```yaml
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata:
  name: platform
  namespace: flux-system
spec:
  interval: 10m              # reconciliation interval
  path: ./overlays/common    # path in repo
  prune: true                # delete removed resources
  sourceRef:
    kind: GitRepository
    name: flux-system
  timeout: 5m                # fail if not ready in 5m
  wait: true                 # wait for resources to be ready
```

## HelmRelease

Manages Helm chart installations:

```yaml
apiVersion: helm.toolkit.fluxcd.io/v2
kind: HelmRelease
metadata:
  name: monitoring
  namespace: monitoring
spec:
  interval: 10m
  releaseName: monitoring
  targetNamespace: monitoring

  chart:
    spec:
      chart: kube-prometheus-stack
      version: ">=45.0.0 <46.0.0"
      sourceRef:
        kind: HelmRepository
        name: prometheus-community
        namespace: flux-system

  valuesFrom:
    - kind: ConfigMap
      name: monitoring-values
      valuesKey: values.yml

  install:
    createNamespace: true
    remediation:
      retries: 3

  upgrade:
    remediation:
      retries: 3
```

## HelmRepository

Source for Helm charts:

```yaml
apiVersion: source.toolkit.fluxcd.io/v1
kind: HelmRepository
metadata:
  name: prometheus-community
  namespace: flux-system
spec:
  interval: 1h
  url: https://prometheus-community.github.io/helm-charts
```

## Dependencies

Order deployments with dependsOn:

```yaml
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata:
  name: apps
spec:
  dependsOn:
    - name: platform         # wait for platform first
    - name: databases        # then databases
  path: ./overlays/environments/prd/apps
```

Typical dependency chain:
1. `flux-system` (controllers)
2. `cert-manager` (TLS)
3. `platform` (ingress, monitoring, secrets)
4. `databases` (postgres, redis)
5. `apps` (application workloads)

## Health Checks

Wait for specific resources to be healthy:

```yaml
spec:
  wait: true
  timeout: 5m
  healthChecks:
    - apiVersion: apps/v1
      kind: Deployment
      name: nginx
      namespace: nginx
    - apiVersion: apps/v1
      kind: Deployment
      name: cert-manager
      namespace: cert-manager
```

## Suspend and Resume

Pause reconciliation:
```bash
flux suspend kustomization platform
```

Resume:
```bash
flux resume kustomization platform
```

Or in manifest:
```yaml
spec:
  suspend: true    # pauses reconciliation
```

## Force Reconciliation

Trigger immediate sync:
```bash
flux reconcile kustomization platform --with-source
```

## Prune Exceptions

Prevent deletion of specific resources:

```yaml
metadata:
  annotations:
    kustomize.toolkit.fluxcd.io/prune: disabled
```

Use for:
- PersistentVolumeClaims (data loss)
- Namespaces with finalizers
- Resources managed by other controllers

## Notifications

Alert on failures:

```yaml
apiVersion: notification.toolkit.fluxcd.io/v1
kind: Provider
metadata:
  name: slack
  namespace: flux-system
spec:
  type: slack
  channel: platform-alerts
  secretRef:
    name: slack-webhook

---
apiVersion: notification.toolkit.fluxcd.io/v1
kind: Alert
metadata:
  name: on-call
  namespace: flux-system
spec:
  providerRef:
    name: slack
  eventSeverity: error
  eventSources:
    - kind: Kustomization
      name: '*'
    - kind: HelmRelease
      name: '*'
```

## Debugging

Check Flux status:
```bash
flux get all
flux get kustomizations
flux get helmreleases -A
```

Check events:
```bash
flux events
kubectl events -n flux-system
```

View logs:
```bash
flux logs --kind=Kustomization --name=platform
```

Check source sync:
```bash
flux get sources git
```

## Common Issues

| Symptom | Cause | Fix |
|---------|-------|-----|
| Kustomization stuck | Health check failing | Check target deployment |
| "source not found" | GitRepository not ready | Check git credentials |
| Resources not deleted | prune: false | Set prune: true |
| Drift keeps returning | Manual cluster edits | Stop editing cluster directly |
| HelmRelease failed | Values error | Check ConfigMap exists |

## Makefile Tasks

Common operations:

```makefile
.PHONY: reconcile
reconcile:
	flux reconcile kustomization flux-system --with-source

.PHONY: status
status:
	flux get all -A

.PHONY: logs
logs:
	flux logs --all-namespaces --tail=50
```

## Sources

| Claim                                              | Authority                                                   | Checked    |
|----------------------------------------------------|-------------------------------------------------------------|------------|
| Four GitOps Toolkit controllers                    | https://fluxcd.io/flux/components/                          | 2026-07-28 |
| GitRepository source (interval, secretRef)         | https://fluxcd.io/flux/components/source/gitrepositories/   | 2026-07-28 |
| Kustomization prune, wait, healthChecks, dependsOn | https://fluxcd.io/flux/components/kustomize/kustomizations/ | 2026-07-28 |
| HelmRelease v2 valuesFrom + remediation            | https://fluxcd.io/flux/components/helm/helmreleases/        | 2026-07-28 |
| Prune exception annotation                         | https://fluxcd.io/flux/components/kustomize/kustomizations/ | 2026-07-28 |
| Alerting via Provider + Alert                      | https://fluxcd.io/flux/components/notification/providers/   | 2026-07-28 |
