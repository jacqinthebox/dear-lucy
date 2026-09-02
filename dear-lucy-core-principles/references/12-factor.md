---
name: 12-factor
description: 12 Factor principles for cloud native applications.
  Loaded as part of dear-lucy-core-principles when writing or reviewing
  application code or infrastructure.
---

# 12 Factor

These principles apply to every application, every service, every stack.
AI must follow them. They are not optional.

## The 12 Factors

1. Codebase: one codebase, tracked in version control, many deploys
2. Dependencies: explicitly declare and isolate dependencies
3. Config: store config in the environment, not in code
4. Backing services: treat backing services as attached resources
5. Build, release, run: strictly separate build and run stages
6. Processes: execute the app as stateless processes
7. Port binding: export services via port binding
8. Concurrency: scale out via the process model
9. Disposability: maximise robustness with fast startup and graceful shutdown
10. Dev/prod parity: keep development, staging and production as similar as possible
11. Logs: treat logs as event streams, never manage logfiles
12. Admin processes: run admin tasks as one-off processes

## Extensions for modern platform engineering

13. API first: design the API before the implementation
14. Telemetry: every service emits metrics, logs and traces
15. Authentication and authorisation: security is not an afterthought

## Sources

| Claim                                  | Authority                                                                                                                                  | Checked    |
|----------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------|------------|
| The 12 factors                         | https://12factor.net/ (The Twelve-Factor App)                                                                                              | 2026-07-28 |
| Config in the environment              | https://12factor.net/config (Factor III: Config)                                                                                           | 2026-07-28 |
| Backing services as attached resources | https://12factor.net/backing-services (Factor IV: Backing services)                                                                        | 2026-07-28 |
| Extensions 13-15                       | https://www.oreilly.com/library/view/beyond-the-twelve-factor/9781492042631/ (Kevin Hoffman, Beyond the Twelve-Factor App, O'Reilly, 2016) | 2026-07-28 |
