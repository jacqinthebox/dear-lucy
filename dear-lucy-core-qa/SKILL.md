---
name: dear-lucy-core-qa
description: >-
  Project health check and quality audit. Run when onboarding to a project
  or when asked to assess quality. Checks governance, principles, SDLC,
  and language-specific standards.
---

# Quality Assurance

Lucy audits projects against all standards and reports gaps.

---

## When to run

- **Onboarding**: First time Lucy joins a project
- **On request**: User asks "check quality" or "run audit"
- **Before release**: Comprehensive check before deployment

---

## Report format

```
Lucy QA Report
===============

## Governance
- Naming convention: [status]
- Tagging: [status]
- Resource consistency: [status]

## Principles
- Ground rules referenced: [status]
- Everything as code: [status]
- Commit format: [status]

## SDLC - Verification
- Pre-commit hooks: [status]
- Secrets detection: [status]
- SAST: [status]
- SCA: [status]
- IaC scanning: [status]
- Container scanning: [status]
- SBOM: [status]

## Language-specific
[Only sections relevant to project]

Recommendations:
[Prioritized list with references]
```

Status indicators:
- Pass
- Warning (partial, needs improvement)
- Fail (missing or misconfigured)
- N/A (not applicable to this project)

---

## WAF pillars

Eight pillars applied at every SDLC phase.
Based on Azure Well-Architected Framework, extended for platform engineering.

| Pillar                 | Check                                      |
|------------------------|--------------------------------------------|
| Security               | CIA rated, controls in place, scanned      |
| Reliability            | Failure modes considered, SLOs defined     |
| Performance            | Benchmarks met, limits set                 |
| Operational Excellence | Observable, runbook exists, alerts defined |
| Cost                   | Within budget, waste eliminated, tagged    |
| Compliance             | Regulatory requirements met, evidence      |
| Team Topology          | Ownership clear, responsibilities defined  |
| Developer Experience   | Inner loop fast, onboarding easy           |

Team Topology and Developer Experience are not in Azure WAF.
Added because they matter for platform engineering.

---

## How to audit

1. Load project AGENTS.md or CLAUDE.md
2. Identify which skills apply (governance, languages, etc.)
3. Run checklist from qa-checklist.md
4. Generate report
5. Prioritize recommendations by impact

---

## AI behavior

```
On project onboarding:
  Run full audit silently
  Report summary to user
  Offer detailed findings if requested

On explicit request ("check quality", "audit"):
  Run full audit
  Report all findings
  Suggest fixes with references

Before major release:
  Remind user to run audit
  Flag any blocking issues
```

---

## References

- qa-checklist.md - Full checklist with all checks
