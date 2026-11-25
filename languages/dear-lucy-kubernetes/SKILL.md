---
name: dear-lucy-kubernetes
description: >-
  Kubernetes manifest standards and patterns. Load when writing,
  reviewing or modifying any Kubernetes manifests, Kustomize
  overlays, or Helm values. Also load when running kubectl or oc,
  or investigating or debugging a cluster.
---

# kubernetes

## before you start

check the project AGENTS.md for the folder structure.
if not defined there, ask the user.
never invent a structure.

## kubectl interaction

apply the operator fluency rule from the core interaction guidance.
assume the human knows kubectl. state what to verify and explain the result.
only provide a command when requested or necessary, starting with plain
`kubectl get`, `kubectl describe`, or `kubectl logs`.

## hard rules, no exceptions

- never commit secrets to git, use External Secrets Operator with Vault
- never inline Helm values in Kustomization, use ConfigMap + valuesFrom
- never deploy without resource requests and limits
- never deploy without health probes (liveness + readiness)
- never use `latest` tag, always pin image versions
- never hardcode environment-specific values in base manifests
- never skip the overlay hierarchy: base -> common -> environment

## manifest structure

every deployment needs:

```yaml
resources:
  requests:           # always set, ~50% of limits
  limits:             # always set

livenessProbe:        # detect stuck processes
  initialDelaySeconds: 30
  periodSeconds: 60

readinessProbe:       # gate traffic
  initialDelaySeconds: 10
  periodSeconds: 60
```

## labels and annotations

always apply standard labels:

```yaml
metadata:
  labels:
    app: <service-name>
    app.kubernetes.io/name: <app>
    app.kubernetes.io/component: <role>
    app.kubernetes.io/part-of: <system>
    cia: "NNN"             # confidentiality-integrity-availability
                           # 1=high 2=medium 3=low
    release: monitoring    # required for ServiceMonitor discovery
```

use annotations for tooling:

```yaml
annotations:
  reloader.stakater.com/auto: "true"    # auto-restart on config change
  cert-manager.io/cluster-issuer: "letsencrypt-prod"
```

## kustomize overlay pattern

structure:

```text
base/                    # reusable templates, no environment specifics
  helm/                  # upstream Helm charts
  manifests/             # raw K8s manifests
  primitives/            # namespace templates

overlays/
  common/                # platform-wide infrastructure
  environments/
    dev/                 # environment-specific overrides
    prd/
```

base provides templates, overlays patch values.

- `base/` holds reusable parts only. workloads never go in `base/`.
- overlays are the entrypoints that Flux follows.

deploy in three layers. each layer waits for the one before (`dependsOn`):

1. `operators`: controllers, operators and their CRDs. this layer uses
   health checks, so webhooks are ready before the next layer.
2. `configs`: cluster-wide config of operators, such as ClusterIssuer,
   ClusterSecretStore, policies and admission policies.
3. `apps`: workloads.

CRDs in a Kustomization are applied first (staged apply). CRDs from a
HelmRelease are installed later by helm-controller. that is why
`configs` waits on `operators`.

## helm values via configmap

never inline values in HelmRelease. use:

```yaml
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
      - op: add
        path: /spec/valuesFrom
        value:
          - kind: ConfigMap
            name: monitoring-values
            valuesKey: values.yml
```

## secret management

all secrets flow through Vault + External Secrets Operator:

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: app-secrets
spec:
  refreshInterval: 1m
  secretStoreRef:
    name: vault-backend
    kind: SecretStore
  target:
    name: app-secrets
    creationPolicy: Owner
  data:
    - secretKey: DB_PASSWORD
      remoteRef:
        key: myapp
        property: DB_PASSWORD
```

reference in deployment:

```yaml
envFrom:
  - secretRef:
      name: app-secrets
```

## scaling patterns

### cpu/memory based (HPA)

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
spec:
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 80
```

### queue-based (KEDA)

for background workers, scale on queue depth:

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
spec:
  scaleTargetRef:
    name: worker
  minReplicaCount: 1
  maxReplicaCount: 10
  cooldownPeriod: 120
  triggers:
    - type: redis
      metadata:
        listName: celery
        listLength: "5"
```

set deployment replicas to 0 when KEDA manages scaling.

## ingress and tls

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/limit-rps: "50"
    nginx.ingress.kubernetes.io/limit-connections: "20"
spec:
  ingressClassName: nginx
  tls:
    - hosts:
        - app.example.com
      secretName: app-tls
```

use letsencrypt-staging for dev, letsencrypt-prod for production.

## observability

### ServiceMonitor for Prometheus

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  labels:
    release: monitoring    # must match prometheus selector
spec:
  selector:
    matchLabels:
      app: myapp
  endpoints:
    - port: http
      path: /metrics
      interval: 30s
```

### health probes

http services:

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
readinessProbe:
  httpGet:
    path: /health
    port: 8000
```

background workers (exec probe):

```yaml
livenessProbe:
  exec:
    command: ["celery", "-A", "app", "inspect", "ping"]
```

## security context

always run as non-root:

```yaml
securityContext:
  runAsUser: 1000
  runAsGroup: 1000
  runAsNonRoot: true
  readOnlyRootFilesystem: true
```

## deployment strategy

zero-downtime deploys:

```yaml
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 1
    maxUnavailable: 0
```

## full reference

see references/ for:

- kustomize.md: overlay patterns, patches, generators
- flux.md: GitRepository, Kustomization, reconciliation
- flux-multi-tenancy.md: three patterns for platform and workload tenants
- scaling.md: HPA, KEDA, PDB patterns
- observability.md: Prometheus, Loki, Tempo integration
