---
name: scaling
description: Autoscaling patterns with HPA, KEDA, and PDB.
  Reference for languages/kubernetes skill.
---

# Scaling Patterns

## When to Use What

| Trigger | Use | Example |
|---------|-----|---------|
| CPU/Memory | HPA | Web servers, APIs |
| Queue depth | KEDA | Background workers, consumers |
| Custom metrics | KEDA | Business metrics, request rate |
| Scheduled | KEDA Cron | Batch jobs, off-hours scaling |

## Horizontal Pod Autoscaler (HPA)

### Basic CPU-based

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: myapp
  namespace: myapp
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: myapp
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

### Memory-based

```yaml
metrics:
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### Combined CPU + Memory

```yaml
metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 80
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

HPA scales when ANY metric exceeds threshold.

## KEDA (Event-Driven)

### Redis Queue Scaler

For Celery workers or similar:

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: worker-scaler
  namespace: myapp
spec:
  scaleTargetRef:
    name: worker              # deployment name
  minReplicaCount: 1          # always have 1 ready
  maxReplicaCount: 10
  pollingInterval: 15         # check every 15s
  cooldownPeriod: 120         # wait 2min before scale down

  triggers:
    - type: redis
      metadata:
        address: redis.redis.svc.cluster.local:6379
        listName: celery      # queue name
        listLength: "5"       # 1 pod per 5 messages
        databaseIndex: "0"
```

### Scale to Zero

For cost savings on idle workloads:

```yaml
spec:
  minReplicaCount: 0          # scale to zero when idle
  idleReplicaCount: 1         # keep 1 when approaching idle

  advanced:
    horizontalPodAutoscalerConfig:
      behavior:
        scaleDown:
          stabilizationWindowSeconds: 300   # 5 min before scale to 0
```

Set deployment replicas to 0 when KEDA manages:

```yaml
# deployment.yaml
spec:
  replicas: 0    # KEDA controls this
```

### Prometheus Metrics Scaler

```yaml
triggers:
  - type: prometheus
    metadata:
      serverAddress: http://prometheus.monitoring.svc:9090
      metricName: http_requests_total
      query: sum(rate(http_requests_total{app="myapp"}[2m]))
      threshold: "100"
```

### Cron Scaler

Pre-scale before expected load:

```yaml
triggers:
  - type: cron
    metadata:
      timezone: Europe/Amsterdam
      start: 0 8 * * 1-5      # 8am weekdays
      end: 0 18 * * 1-5       # 6pm weekdays
      desiredReplicas: "5"
```

### Multiple Triggers

KEDA uses the highest replica count from all triggers:

```yaml
triggers:
  # Scale on queue depth
  - type: redis
    metadata:
      listName: celery
      listLength: "5"

  # But always have capacity during business hours
  - type: cron
    metadata:
      start: 0 9 * * 1-5
      end: 0 17 * * 1-5
      desiredReplicas: "3"
```

## Pod Disruption Budget (PDB)

Ensure availability during node maintenance:

### Minimum Available

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: myapp-pdb
  namespace: myapp
spec:
  minAvailable: 2             # always keep 2 pods
  selector:
    matchLabels:
      app: myapp
```

### Maximum Unavailable

```yaml
spec:
  maxUnavailable: 1           # only 1 pod down at a time
  selector:
    matchLabels:
      app: myapp
```

### Percentage

```yaml
spec:
  minAvailable: "50%"         # keep at least half
```

## Resource Requests and Limits

Required for HPA to work:

```yaml
resources:
  requests:
    cpu: 250m                 # HPA uses this for %
    memory: 512Mi
  limits:
    cpu: 1000m
    memory: 1Gi
```

Guidelines:
- Request = expected baseline usage
- Limit = maximum burst allowed
- Request ~50% of Limit is a good starting point

## Scaling Behavior

Fine-tune scale up/down speed:

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
spec:
  behavior:
    scaleUp:
      stabilizationWindowSeconds: 0      # scale up immediately
      policies:
        - type: Percent
          value: 100
          periodSeconds: 15              # double every 15s
        - type: Pods
          value: 4
          periodSeconds: 15              # or add 4 pods
      selectPolicy: Max                  # use whichever is higher

    scaleDown:
      stabilizationWindowSeconds: 300    # wait 5min before scale down
      policies:
        - type: Percent
          value: 10
          periodSeconds: 60              # remove 10% per minute
```

## Anti-Patterns

| Anti-Pattern | Why | Do This Instead |
|--------------|-----|-----------------|
| No minReplicas | Single point of failure | minReplicas: 2 |
| HPA without requests | HPA can't calculate % | Always set requests |
| Scale to 0 for critical services | Cold start latency | minReplicas: 1+ |
| No PDB | All pods killed at once | Add PDB |
| Same min and max | No scaling happens | Set meaningful range |
| Very short cooldown | Thrashing | cooldownPeriod: 120+ |

## Sources

| Claim                             | Authority                                                                  | Checked    |
|-----------------------------------|----------------------------------------------------------------------------|------------|
| HPA on CPU/memory utilization     | https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/ | 2026-07-28 |
| HPA requires resource requests    | https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/ | 2026-07-28 |
| Scaling behavior tuning           | https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/ | 2026-07-28 |
| ScaledObject spec fields          | https://keda.sh/docs/2.20/reference/scaledobject-spec/                     | 2026-07-28 |
| Redis list scaler                 | https://keda.sh/docs/2.12/scalers/redis-lists/                             | 2026-07-28 |
| Cron scaler pre-scaling           | https://keda.sh/docs/2.20/scalers/cron/                                    | 2026-07-28 |
| PDB minAvailable / maxUnavailable | https://kubernetes.io/docs/concepts/workloads/pods/disruptions/            | 2026-07-28 |
