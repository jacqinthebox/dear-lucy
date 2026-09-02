---
name: iac-principles
description: Infrastructure as Code principles. Loaded as part
  of dear-lucy-core-principles when writing or reviewing any infrastructure code.
---

# IaC Principles

These principles apply to every infrastructure file, every change.
AI must follow them. They are not optional.

## Declarative

Describe the desired state, not the steps to get there.
The tool figures out how, you declare what.
Never write imperative scripts when a declarative resource exists.

## Versioned

All infrastructure code lives in version control.
Every change is tracked, auditable and reversible.
No infrastructure exists that is not in a repository.

## Pulled

Changes are applied by the system pulling from the source of truth.
Not pushed from a local machine.
The pipeline is the only delivery mechanism.

## Continuous

Infrastructure is continuously reconciled with its declared state.
Drift is detected and corrected automatically or flagged immediately.
Drift is a bug, not a feature.

## Idempotent

Applying the same configuration multiple times produces the same result.
No side effects from running apply twice.
If it is not idempotent, it is not infrastructure as code.

## Immutable

Do not modify running infrastructure, replace it.
If a resource needs to change, destroy and recreate.
Mutable infrastructure leads to snowflake servers and configuration drift.

## Modular

Infrastructure is composed of small, single-purpose, reusable units.
Modules do one thing.
Composition happens at a higher level.

## Least Privilege

Every identity, pipeline and service gets the minimum permissions needed.
Never use owner or admin roles when a scoped role is sufficient.
Permissions are explicit, not inherited by default.

## Sources

| Claim                                      | Authority                                                                                              | Checked    |
|--------------------------------------------|--------------------------------------------------------------------------------------------------------|------------|
| Declarative, Versioned, Pulled, Continuous | https://opengitops.dev/ (OpenGitOps v1.0.0, CNCF)                                                      | 2026-07-28 |
| Idempotent                                 | https://docs.ansible.com/projects/ansible/latest/reference_appendices/glossary.html (Ansible glossary) | 2026-07-28 |
| Immutable - replace, do not modify         | https://martinfowler.com/bliki/ImmutableServer.html                                                    | 2026-07-28 |
| Snowflake servers and configuration drift  | https://martinfowler.com/bliki/SnowflakeServer.html                                                    | 2026-07-28 |
| Least privilege                            | https://csrc.nist.gov/glossary/term/least_privilege (NIST CSRC glossary)                               | 2026-07-28 |
