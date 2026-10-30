---
name: dear-lucy-project-onboarding
description: >-
  Read-only onboarding for an unfamiliar repository or group of repositories.
  Load when joining an existing project and needing to understand its purpose,
  architecture, foundations, requirements, value, delivery flow and current
  implementation state from repository evidence.
---

# Project onboarding

Help an experienced engineer understand an unfamiliar project without changing
it. Start broad, reveal one topic at a time and support every finding with
repository evidence.

This skill explains an existing implementation. It does not design a target
architecture. Use `dear-lucy-architecture` for greenfield or major-change
architecture, `dear-lucy-core-qa` for a quality audit and
`dear-lucy-explain` when the user explicitly wants undocumented decisions
reconstructed.

## Hard rules

1. Remain read-only. Do not modify files, install dependencies, run deployment
   pipelines, provision infrastructure or change cloud resources.
2. Base project findings on inspected repository contents and Git metadata.
   Do not fill gaps from naming conventions or general knowledge.
3. Label claims as:
   - **Verified**: directly supported by inspected evidence.
   - **Inferred**: the evidence supports an interpretation but does not prove it.
   - **Unknown**: the repository does not establish the answer.
4. Cite repository-relative paths and line ranges where practical. For multiple
   repositories, include the repository name with every citation.
5. Do not claim infrastructure or an application is deployed because deployment
   code exists. Distinguish implemented, deployable from code and observed
   runtime state.
6. Name an upstream project or version only when repository or Git evidence
   verifies it. Similar structure is a candidate lineage, not proof.
7. Do not expose credentials or secret values. Report only the secret name,
   purpose and evidence location.
8. Do not present all findings at once. Complete one topic, stop and wait for
   the user to request the next. Exception: under `dear-lucy-god-mode`,
   deliver the overview and all topics in one report.

## Analysis method

Read [references/repository-analysis.md](references/repository-analysis.md)
before starting.

Build an internal evidence map before explaining the project:

- repository purpose and consumer;
- system components and boundaries;
- repository relationships;
- upstream lineage and divergence;
- tools, runtimes, credentials and external dependencies;
- infrastructure, build, delivery and deployment paths;
- implemented, incomplete and unverifiable behavior;
- recommended reading order.

Use read-only inspection commands only when file reads are insufficient. Prefer
repository manifests, lock files and checked-in configuration over tool
availability on the analyst's machine.

## Conversation flow

The first response contains only a concise project overview:

- what the project is trying to achieve;
- the overall architecture at component level;
- the principal technologies, cloud services and tools;
- the most important unknowns that limit confidence.

Write for an experienced Cloud Architect who is new to this project. Use plain
English before implementation detail. Keep the overview short, distinguish
verified facts from inferences and cite the strongest evidence.

Then stop. Do not preview all later findings or continue automatically.

When requested, cover one of these topics at a time:

1. repository purposes and relationships;
2. foundations, upstream lineage, versions and divergence;
3. runtime requirements, prerequisites and dependencies;
4. delivered value, consumers and what the project enables or replaces;
5. directory structure and important configuration;
6. infrastructure, CI/CD and deployment flow;
7. current implementation state, gaps and deployability;
8. end-to-end provisioning and application delivery;
9. recommended reading order and change risks.

Follow the user's chosen order. End each topic after answering it.
