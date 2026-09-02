---
name: kustomize
description: Kustomize patterns for overlay-based configuration.
  Reference for languages/kubernetes skill.
---

# Kustomize Patterns

## Directory Structure

```
base/
  helm/                    # Helm chart references
    monitoring/
      kustomization.yaml
  manifests/               # Raw K8s manifests
    myapp/
      deployment.yaml
      service.yaml
      kustomization.yaml
  primitives/              # Reusable templates
    namespace/
      namespace.yml
      kustomization.yaml

overlays/
  common/                  # Platform-wide (all environments)
    monitoring/
      kustomization.yaml
      values.yml
  environments/
    dev/
      myapp/
        kustomization.yaml
        values.yml
    prd/
      myapp/
        kustomization.yaml
        values.yml
```

## Base Kustomization

Minimal, no environment specifics:

```yaml
# base/manifests/myapp/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

resources:
  - deployment.yaml
  - service.yaml
```

## Overlay Kustomization

Patches base for specific environment:

```yaml
# overlays/environments/dev/myapp/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

resources:
  - ../../../../base/manifests/myapp
  - ../../../../base/primitives/namespace

configMapGenerator:
  - name: myapp-config
    namespace: myapp
    files:
      - values.yml
    options:
      disableNameSuffixHash: true

patches:
  - target:
      kind: Namespace
    patch: |-
      - op: replace
        path: /metadata/name
        value: myapp
```

## ConfigMap Generator

Generate ConfigMaps from files:

```yaml
configMapGenerator:
  - name: myapp-values
    namespace: myapp
    files:
      - values.yml           # key = filename
    options:
      disableNameSuffixHash: true   # stable name for Flux
```

From literals:

```yaml
configMapGenerator:
  - name: myapp-config
    literals:
      - LOG_LEVEL=info
      - ENVIRONMENT=production
```

## Patches

### Strategic Merge Patch

For simple field updates:

```yaml
patches:
  - patch: |-
      apiVersion: apps/v1
      kind: Deployment
      metadata:
        name: myapp
      spec:
        replicas: 3
```

### JSON Patch

For precise operations:

```yaml
patches:
  - target:
      kind: Deployment
      name: myapp
    patch: |-
      - op: replace
        path: /spec/replicas
        value: 3
      - op: add
        path: /spec/template/spec/containers/0/env/-
        value:
          name: NEW_VAR
          value: "new-value"
```

### Target Selectors

```yaml
patches:
  - target:
      kind: Deployment
      name: myapp
      namespace: myapp
    patch: ...

  # All deployments
  - target:
      kind: Deployment
    patch: ...

  # By label
  - target:
      kind: Service
      labelSelector: "app=myapp"
    patch: ...
```

## Namespace Scoping

Apply namespace to all resources:

```yaml
namespace: myapp

resources:
  - deployment.yaml
  - service.yaml
```

## Image Transformer

Override image tags:

```yaml
images:
  - name: myregistry/myapp
    newTag: v1.2.3

  - name: nginx
    newName: my-registry/nginx
    newTag: "1.25"
```

## Label Transformer

Add labels to all resources:

```yaml
commonLabels:
  app: myapp
  environment: production
```

## Annotation Transformer

Add annotations to all resources:

```yaml
commonAnnotations:
  reloader.stakater.com/auto: "true"
```

## HelmRelease Integration

For Flux, use ConfigMap as values source:

```yaml
# kustomization.yaml
resources:
  - ../../../base/operators/flux/helm-release

configMapGenerator:
  - name: monitoring-values
    namespace: monitoring
    files:
      - values.yml
    options:
      disableNameSuffixHash: true

patches:
  - target:
      kind: HelmRelease
    patch: |-
      - op: replace
        path: /metadata/name
        value: monitoring
      - op: replace
        path: /metadata/namespace
        value: monitoring
      - op: replace
        path: /spec/releaseName
        value: monitoring
      - op: replace
        path: /spec/targetNamespace
        value: monitoring
      - op: add
        path: /spec/valuesFrom
        value:
          - kind: ConfigMap
            name: monitoring-values
            valuesKey: values.yml
```

## Anti-Patterns

| Anti-Pattern | Do This Instead |
|--------------|-----------------|
| Inline Helm values in HelmRelease | ConfigMap + valuesFrom |
| Environment values in base | Put in overlay |
| Hardcoded namespaces in base | Use namespace transformer |
| Hash suffix on ConfigMaps for Flux | `disableNameSuffixHash: true` |
| Deep relative paths | Keep overlay depth <= 4 levels |

## Sources

| Claim                                  | Authority                                                                                | Checked    |
|----------------------------------------|------------------------------------------------------------------------------------------|------------|
| Base and overlay layering              | https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/                | 2026-07-28 |
| configMapGenerator                     | https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/configmapgenerator | 2026-07-28 |
| Stable names via disableNameSuffixHash | https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/generatoroptions/  | 2026-07-28 |
| Patches with target selectors          | https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/patches            | 2026-07-28 |
| Image transformer (newName, newTag)    | https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/images/            | 2026-07-28 |
| commonLabels / commonAnnotations       | https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/commonlabels       | 2026-07-28 |
| Helm values via ConfigMap + valuesFrom | https://fluxcd.io/flux/components/helm/helmreleases/                                     | 2026-07-28 |
