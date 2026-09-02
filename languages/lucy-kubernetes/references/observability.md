---
name: observability
description: Observability patterns with Prometheus, Loki, and Tempo.
  Reference for languages/kubernetes skill.
---

# Observability Patterns

## Three Pillars

| Pillar | Tool | Purpose |
|--------|------|---------|
| Metrics | Prometheus | Numeric time-series (CPU, requests, errors) |
| Logs | Loki | Text output from applications |
| Traces | Tempo | Request flow across services |

## Prometheus Metrics

### ServiceMonitor

Auto-discover and scrape services:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: myapp
  namespace: myapp
  labels:
    release: monitoring       # REQUIRED for discovery
spec:
  selector:
    matchLabels:
      app: myapp              # must match service labels
  namespaceSelector:
    matchNames:
      - myapp
  endpoints:
    - port: http              # port name from Service
      path: /metrics
      interval: 30s
```

### Service Labels for Discovery

Your service MUST have matching labels:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: myapp
  labels:
    app: myapp
    release: monitoring       # kube-prometheus-stack requires this
spec:
  selector:
    app: myapp
  ports:
    - name: http
      port: 80
      targetPort: 8000
```

### PodMonitor

For pods without a service:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PodMonitor
metadata:
  name: myapp-workers
  labels:
    release: monitoring
spec:
  selector:
    matchLabels:
      app: myapp-worker
  podMetricsEndpoints:
    - port: metrics
      path: /metrics
      interval: 30s
```

## PrometheusRule (Alerts)

> **Note**: This is a pattern to follow. Alerts are not yet implemented
> in the current infrastructure. Use this as a template when adding alerts.

Define alerting rules:

```yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: myapp-alerts
  namespace: myapp
  labels:
    release: monitoring
spec:
  groups:
    - name: myapp
      rules:
        # Alert when deployment has no ready pods
        - alert: MyAppDown
          expr: kube_deployment_status_replicas_available{deployment="myapp"} == 0
          for: 1m
          labels:
            severity: critical
          annotations:
            summary: "MyApp is down"
            description: "MyApp has no available replicas for 1 minute"

        # Alert on high error rate
        - alert: MyAppHighErrorRate
          expr: |
            sum(rate(http_requests_total{app="myapp",status=~"5.."}[5m]))
            /
            sum(rate(http_requests_total{app="myapp"}[5m])) > 0.05
          for: 5m
          labels:
            severity: warning
          annotations:
            summary: "High error rate on MyApp"
            description: "Error rate is {{ $value | humanizePercentage }}"

        # Alert on high memory before OOM
        - alert: MyAppHighMemory
          expr: |
            container_memory_usage_bytes{container="myapp"}
            /
            container_spec_memory_limit_bytes{container="myapp"} > 0.9
          for: 5m
          labels:
            severity: warning

        # Alert on pod restarts
        - alert: MyAppPodRestarted
          expr: increase(kube_pod_container_status_restarts_total{namespace="myapp"}[10m]) > 0
          labels:
            severity: warning
```

## Health Probes

### HTTP Probe

For services with HTTP endpoints:

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 30     # wait for startup
  periodSeconds: 60           # check every minute
  timeoutSeconds: 5
  failureThreshold: 3         # 3 failures = restart

readinessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 10
  periodSeconds: 60
  timeoutSeconds: 5
  failureThreshold: 3         # 3 failures = stop traffic
```

### Startup Probe

For slow-starting applications:

```yaml
startupProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 10
  periodSeconds: 10
  failureThreshold: 30        # 30 * 10s = 5 min to start
```

### Exec Probe

For non-HTTP services (workers, consumers):

```yaml
livenessProbe:
  exec:
    command:
      - celery
      - -A
      - config
      - inspect
      - ping
      - --timeout
      - "10"
  initialDelaySeconds: 30
  periodSeconds: 60
  timeoutSeconds: 15
  failureThreshold: 3
```

### TCP Probe

For TCP services:

```yaml
livenessProbe:
  tcpSocket:
    port: 5432
  initialDelaySeconds: 15
  periodSeconds: 20
```

## Logging with Loki

### Application Logging Best Practices

Log as JSON for structured queries:

```json
{"level":"info","msg":"Request processed","method":"GET","path":"/api/users","duration_ms":45}
```

### Query Logs

```logql
{namespace="myapp"} |= "error"
{app="myapp"} | json | level="error"
{namespace="myapp"} | json | duration_ms > 1000
```

## Tracing with Tempo

### OpenTelemetry Configuration

Configure app to send traces:

```yaml
env:
  - name: OTEL_EXPORTER_OTLP_ENDPOINT
    value: "http://tempo.monitoring.svc.cluster.local:4317"
  - name: OTEL_SERVICE_NAME
    value: "myapp"
  - name: OTEL_TRACES_SAMPLER
    value: "parentbased_traceidratio"
  - name: OTEL_TRACES_SAMPLER_ARG
    value: "0.1"    # sample 10% of traces
```

### Trace Propagation

Ensure trace context is propagated across services:

```yaml
env:
  - name: OTEL_PROPAGATORS
    value: "tracecontext,baggage"
```

## Grafana Dashboards

### ConfigMap Dashboard

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: myapp-dashboard
  namespace: monitoring
  labels:
    grafana_dashboard: "1"    # auto-import
data:
  myapp.json: |
    {
      "title": "MyApp",
      "panels": [...]
    }
```

## Checklist

For every service, ensure:

- [ ] ServiceMonitor created with `release: monitoring` label
- [ ] Service has matching labels for ServiceMonitor selector
- [ ] `/metrics` endpoint exposed
- [ ] Liveness probe configured
- [ ] Readiness probe configured
- [ ] PrometheusRule for critical alerts
- [ ] Logs output as JSON
- [ ] Traces configured (if distributed system)

## Sources

| Claim                                 | Authority                                                                                             | Checked    |
|---------------------------------------|-------------------------------------------------------------------------------------------------------|------------|
| ServiceMonitor / PodMonitor discovery | https://prometheus-operator.dev/docs/getting-started/design/                                          | 2026-07-28 |
| PrometheusRule alert groups           | https://prometheus-operator.dev/docs/getting-started/design/                                          | 2026-07-28 |
| kube-prometheus-stack release label   | https://github.com/prometheus-community/helm-charts/blob/main/charts/kube-prometheus-stack/README.md  | 2026-07-28 |
| Liveness, readiness, startup probes   | https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/ | 2026-07-28 |
| LogQL json parsing and filters        | https://grafana.com/docs/loki/latest/query/log_queries/                                               | 2026-07-28 |
| OTEL sampler and propagator env vars  | https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/                     | 2026-07-28 |
| OTLP gRPC endpoint on port 4317       | https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/                              | 2026-07-28 |
