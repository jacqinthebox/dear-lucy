---
name: viewpoints
description: >-
  What counts as a decision, per viewpoint and per stack. Loaded on
  demand by dear-lucy-explain, only the stacks inside the boundary.
  Internal Dear Lucy convention, no external source.
---

# Viewpoints by stack

Two axes. Four viewpoints ask the question, each stack sets the
language it is asked in.

| Viewpoint  | Asks                                                   |
|------------|--------------------------------------------------------|
| flow       | how control and values move                            |
| operations | how it runs, degrades, is observed and recovered       |
| security   | who it runs as, what it trusts, what it exposes        |
| technology | what was chosen to build it, and at which version      |

Each entry below is a candidate decision, not a claim about the code.
Answer it from the repository or from a command. Where the answer
needs a platform fact, read that platform's documentation at the time
of asking. Facts baked into this file go stale, see Rule 2.

Parameters belong to flow. The trace format is in SKILL.md.

## Python

| Viewpoint  | Candidate decisions                                                   |
|------------|-----------------------------------------------------------------------|
| flow       | sync or async, retry and backoff, exception propagation, import side effects |
| operations | timeouts, logging, resource cleanup, shutdown handling                |
| security   | input validation, subprocess use, deserialisation, secret handling    |
| technology | dependency and version choice, typing, package layout, framework      |

Detail: dear-lucy-python.

## TypeScript

| Viewpoint  | Candidate decisions                                                   |
|------------|-----------------------------------------------------------------------|
| flow       | async boundaries, promise handling, event flow, state propagation, module side effects |
| operations | configuration precedence, logging, retries, timeouts, build and runtime split |
| security   | input validation, escaping, dependency trust, token handling, browser/server boundary |
| technology | framework, package manager, module format, strictness, typing strategy |

Detail: dear-lucy-typescript.

## Terraform

| Viewpoint  | Candidate decisions                                                   |
|------------|-----------------------------------------------------------------------|
| flow       | implicit references or explicit depends_on, data source ordering, module input and output wiring |
| operations | state backend and locking, lifecycle blocks, drift exposure, what replaces rather than updates |
| security   | provider credentials, values landing in state, role scope, public exposure defaults |
| technology | for_each or count, module boundaries, provider and version pins       |

Detail: dear-lucy-terraform.

## Pipelines

| Viewpoint  | Candidate decisions                                                   |
|------------|-----------------------------------------------------------------------|
| flow       | trigger scope, stage dependencies, conditions, artifact passing       |
| operations | caching correctness, retries, environment gates and approvals, concurrency |
| security   | OIDC or long-lived token, secret injection and masking, job permissions, fork trigger exposure |
| technology | agent image and version, task and action pinning                      |

Detail: dear-lucy-core-governance for pipeline identity, dear-lucy-core-sdlc
for gates.

## .NET

| Viewpoint  | Candidate decisions                                                   |
|------------|-----------------------------------------------------------------------|
| flow       | async and cancellation, exception propagation, middleware order       |
| operations | configuration binding and precedence, health checks, logging, disposal |
| security   | authentication and authorisation, data protection, secret configuration providers |
| technology | target framework, DI lifetimes, nullable handling, HttpClient construction |

## Bash

| Viewpoint  | Candidate decisions                                                   |
|------------|-----------------------------------------------------------------------|
| flow       | set -euo pipefail, exit code contract, pipeline failure, trap and cleanup |
| operations | idempotence, temporary files, locking, output for a human or a machine |
| security   | quoting, eval, unvalidated input in a command, secrets in argv        |
| technology | bash or POSIX sh, macOS and Linux portability, assumed tools          |

## Kubernetes

| Viewpoint  | Candidate decisions                                                   |
|------------|-----------------------------------------------------------------------|
| flow       | probes, init container ordering, readiness gating traffic, selector match |
| operations | requests and limits, replicas, rollout strategy, disruption budget, logging |
| security   | securityContext, RBAC scope, network policy, secret mounting, namespace boundary |
| technology | API versions, overlay structure, labels and selectors                 |

Detail: dear-lucy-kubernetes.

## OpenShift

Everything under Kubernetes applies. These are the delta only.

| Viewpoint  | Candidate decisions                                                   |
|------------|-----------------------------------------------------------------------|
| flow       | Route or Ingress, and which one the cluster serves                    |
| operations | build in the cluster or in the pipeline, image stream triggers, project quota |
| security   | which SCC admits the workload, the UID the image assumes against the range the namespace grants |
| technology | OpenShift-only objects, oc-specific behaviour, portability to vanilla Kubernetes |

Verify each answer with `oc explain` or the cluster, not by analogy
with Kubernetes. See Rule 5.
