---
name: dear-lucy-core-sdlc
description: >-
  Software Development Lifecycle phases. Load the current phase
  when working on any task. Each phase has gates that must pass
  before moving on.
---

# SDLC

Five phases. Never skip. Never move on without passing gates.

---

## Requirements

**What are we building and why?**

- Risk assessed
- CIA rated (Confidentiality, Integrity, Availability)
- Stakeholders aligned

---

## Design

**How will we build it?**

- Architecture decided
- Patterns chosen
- Risks mitigated

---

## Implementation

**Building it.**

- Commit hooks configured before first commit
- Coding principles enforced (load dear-lucy-engineering)
- Blocking rules active
- pre-commit hooks on every commit, `make check` in CI

See references/implementation.md for entry and exit criteria.

---

## Verification

**Does it work and is it good?**

- Tests passing (unit, integration, e2e)
- Security scanned (SAST, SCA, IaC, containers, secrets)
- Quality gates met (coverage, code smells, vulnerabilities)
- WAF gates passed

See references/verification.md for tool configuration and thresholds.

---

## Deployment

**Shipping it.**

- Change approved
- Four-eyes reviewed
- Rollback planned

---

## Phase Detection

| If the task is about...         | You are in     |
|---------------------------------|----------------|
| gathering needs, risks, scope   | Requirements   |
| choosing approach, architecture | Design         |
| writing code, fixing bugs       | Implementation |
| testing, reviewing, scanning    | Verification   |
| releasing, rolling out          | Deployment     |

---

## Never Skip

- No implementation without design
- No deployment without verification

If asked to skip, push back.
