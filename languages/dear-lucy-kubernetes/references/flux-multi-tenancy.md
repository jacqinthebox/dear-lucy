---
name: flux-multi-tenancy
description: Flux multi-tenancy patterns for platform and workloads.
  Reference for languages/kubernetes skill.
---

# Flux Multi-Tenancy Patterns

## Rule of Thumb

- Patterns 1 and 2 are for the platform or Kubernetes team.
- Pattern 3 is for workloads.

## Pattern 1: Platform in flux-system

All Flux objects live in `flux-system`: GitRepository, Kustomization
and HelmRelease. Each HelmRelease sets `targetNamespace` to install the
chart in its own namespace.

```yaml
apiVersion: helm.toolkit.fluxcd.io/v2
kind: HelmRelease
metadata:
  name: monitoring
  namespace: flux-system
spec:
  targetNamespace: monitoring
```

- Effort: little extra work.
- Isolation: none between teams.
- Use for: the platform or Kubernetes team.

## Pattern 2: Platform per App Namespace

Each app namespace gets its own `flux-applier` ServiceAccount and all
its own Flux objects. This includes its own GitRepository that points
to the platform repo.

The platform repo has one deploy key. Reflector copies it from
`flux-system` to each app namespace. Set these annotations on the
source secret in `flux-system`:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: flux-system
  namespace: flux-system
  annotations:
    reflector.v1.k8s.emberstack.com/reflection-allowed: "true"
    reflector.v1.k8s.emberstack.com/reflection-auto-enabled: "true"
    reflector.v1.k8s.emberstack.com/reflection-auto-namespaces: "app-a,app-b"
```

- Accepted risk: a team with `admin` in its namespace can read the copied
  key. With that key it can read the whole platform repo.
- Use for: the platform or Kubernetes team.

## Pattern 3: Workloads

Each app or team has its own Git repo. Each repo has its own unique
read-only deploy key. The GitRepository and Kustomization live in the
team namespace. Flux applies them as the `flux-applier` of that
namespace.

```yaml
apiVersion: kustomize.toolkit.fluxcd.io/v1
kind: Kustomization
metadata:
  name: app-a
  namespace: app-a
spec:
  serviceAccountName: flux-applier
  sourceRef:
    kind: GitRepository
    name: app-a
```

- Isolation: real multi-tenancy.
- Use for: workloads.

## Shared Rules

### Namespace Primitive

The namespace primitive is three objects:

- Namespace
- ServiceAccount `flux-applier`
- RoleBinding from `flux-applier` to the ClusterRole `admin`

A RoleBinding keeps the rights inside the namespace. Never use a
ClusterRoleBinding for `flux-applier`.

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: flux-applier
  namespace: app-a
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: admin
subjects:
  - kind: ServiceAccount
    name: flux-applier
    namespace: app-a
```

Use the primitive for app namespaces only. `flux-system` applies the
operator namespaces, such as `cert-manager`.

### Explicit Names

Patch names with a JSON patch on `/metadata/name`. The final name is
then visible in the overlay.

```yaml
patches:
  - target:
      kind: Namespace
    patch: |-
      - op: replace
        path: /metadata/name
        value: app-a
```

## Why Cross-Namespace References Fail

With multi-tenancy on, the Flux controllers run with
`--no-cross-namespace-refs=true`. A `sourceRef` to another namespace is
then blocked. This is a controller setting. Extra RBAC does not lift it.

## AKS microsoft.flux Extension

- Multi-tenancy is on by default.
- Flux applies a Flux configuration as the `flux-applier` ServiceAccount.
  It exists only in the namespace of the Flux configuration.
- Opt out with the extension setting `multiTenancy.enforce=false`.

```bash
az k8s-extension update \
  --configuration-settings multiTenancy.enforce=false \
  -c CLUSTER_NAME -g RESOURCE_GROUP -n flux -t managedClusters
```

## Sources

Checked 2026-11-25.

- AKS multi-tenancy default, `flux-applier`, opt out:
  <https://learn.microsoft.com/azure/azure-arc/kubernetes/conceptual-gitops-flux2#multi-tenancy>
- Controller flag `--no-cross-namespace-refs`:
  <https://fluxcd.io/flux/installation/configuration/multitenancy/>
- Flux end to end flow: <https://fluxcd.io/flux/flux-e2e/>
- Multi-tenancy reference repo:
  <https://github.com/fluxcd/flux2-multi-tenancy>
