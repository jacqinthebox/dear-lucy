---
name: qa-checklist
description: Comprehensive quality checklist for project audits.
  Loaded when running QA report or onboarding to a project.
---

# QA Checklist

Complete checklist for auditing a project against Lucy standards.

---

## Governance

Source: dear-lucy-core-governance

| Check                | How to verify                                  | Pass criteria                               |
|----------------------|------------------------------------------------|---------------------------------------------|
| Naming convention    | Review resource names in code                  | Matches pattern, lowercase, hyphens         |
| Environment codes    | Check for dev/acc/prd or equivalent            | Consistent across resources                 |
| Tagging              | Review tags on cloud resources                 | CIA tag present (dear-lucy-core-governance) |
| Resource consistency | Check for terraform.tfvars or similar template | Template exists, used consistently          |
| Pipeline identity    | Review CI/CD auth method                       | OIDC federation, no secrets in env          |

---

## Principles

Source: AGENTS.md ground rules and dear-lucy-engineering

| Check                | How to verify                      | Pass criteria                       |
|----------------------|------------------------------------|-------------------------------------|
| Ground rules         | CLAUDE.md or AGENTS.md exists      | Contains the ground rules           |
| Everything as code   | No manual infrastructure changes   | All changes via PR                  |
| Commit format        | Review recent commits              | Matches ground rule 8: conventional commits if semver, else short subject |
| 4-eyes principle     | Check branch protection            | PRs required, reviews enforced      |
| No hardcoded secrets | Review code for secrets            | All secrets in env vars or vault    |

---

## SDLC - Verification

Source: dear-lucy-core-sdlc/references/verification-*.md

### Pre-commit

| Check                | How to verify                   | Pass criteria    |
|----------------------|---------------------------------|------------------|
| Pre-commit installed | .pre-commit-config.yaml exists  | File present     |
| Hooks enabled        | .git/hooks/pre-commit exists    | Hook installed   |

### Secrets detection

| Check               | How to verify                 | Pass criteria                       |
|---------------------|-------------------------------|-------------------------------------|
| gitleaks pre-commit | Check .pre-commit-config.yaml | gitleaks hook present               |
| gitleaks CI         | Check CI pipeline             | gitleaks step in pipeline           |
| Custom patterns     | Check .gitleaks.toml          | Project-specific patterns if needed |

### SAST

| Check               | How to verify                    | Pass criteria                     |
|---------------------|----------------------------------|-----------------------------------|
| SonarQube/Semgrep   | Check CI pipeline                | At least one SAST tool configured |
| Quality gate        | Check SonarQube project settings | Quality gate defined and enforced |
| Blocking on failure | Check pipeline fail conditions   | Pipeline fails on critical/high   |

### SCA

| Check               | How to verify                                 | Pass criteria                      |
|---------------------|-----------------------------------------------|------------------------------------|
| Dependency scanning | Check CI pipeline                             | npm audit/pip-audit/Snyk/Trivy     |
| Auto-updates        | Check .github/dependabot.yml or renovate.json | Dependabot or Renovate configured  |
| Blocking on high    | Check pipeline fail conditions                | CVSS >= 7.0 blocks                 |

### IaC scanning

| Check            | How to verify                      | Pass criteria                     |
|------------------|------------------------------------|-----------------------------------|
| Checkov/tfsec    | Check CI pipeline (if IaC present) | At least one IaC scanner          |
| Pre-commit IaC   | Check .pre-commit-config.yaml      | Checkov/tfsec hook if IaC present |
| Blocking on high | Check pipeline fail conditions     | HIGH/CRITICAL blocks              |

### Container scanning

| Check             | How to verify                             | Pass criteria            |
|-------------------|-------------------------------------------|--------------------------|
| Trivy/Grype       | Check CI pipeline (if Dockerfile present) | Scanner runs after build |
| Registry scanning | Check registry settings                   | Scan on push enabled     |
| Blocking on high  | Check pipeline fail conditions            | HIGH/CRITICAL blocks     |

### SBOM

| Check           | How to verify           | Pass criteria              |
|-----------------|-------------------------|----------------------------|
| SBOM generation | Check release pipeline  | SBOM generated per release |
| SBOM storage    | Check release artifacts | SBOM stored with release   |

---

## Terraform

Source: dear-lucy-terraform (if Terraform present)

| Check               | How to verify            | Pass criteria                |
|---------------------|--------------------------|------------------------------|
| State backend       | Check terraform block    | Remote backend configured    |
| State locking       | Check backend config     | Locking enabled              |
| Provider versions   | Check required_providers | Versions pinned              |
| Module versions     | Check module sources     | Versions pinned (not latest) |
| Lifecycle rules     | Check stateful resources | prevent_destroy on critical  |
| Variables validated | Check variable blocks    | validation blocks present    |
| Outputs documented  | Check output blocks      | description on outputs       |

---

## Bicep

Source: dear-lucy-bicep (if Bicep present)

| Check                | How to verify                    | Pass criteria                        |
|----------------------|----------------------------------|--------------------------------------|
| Linter configured    | Check bicepconfig.json           | bicepconfig.json present, lint in CI |
| Secure parameters    | Check secret inputs              | @secure() on secrets, no defaults    |
| No secrets in outputs| Check output blocks              | outputs-should-not-contain-secrets   |
| Module versions      | Check AVM/registry refs          | Pinned version (:x.y.z), not floating|
| Variables validated  | Check param decorators           | @allowed/@minLength etc. present     |
| Params documented    | Check params and outputs         | @description on params and outputs   |
| IaC scanning         | Check CI pipeline                | PSRule for Azure and/or Checkov runs |

---

## Kubernetes

Source: dear-lucy-kubernetes (if Kubernetes present)

| Check              | How to verify                          | Pass criteria                        |
|--------------------|----------------------------------------|--------------------------------------|
| Secrets management | Check how secrets are handled          | External Secrets or sealed           |
| Security context   | Check deployments/pods                 | runAsNonRoot, readOnlyRootFilesystem |
| Resource limits    | Check deployments/pods                 | limits and requests set              |
| Image tags         | Check container images                 | Pinned versions, not :latest         |
| Network policies   | Check for NetworkPolicy resources      | Policies defined if needed           |
| RBAC               | Check ServiceAccounts and RoleBindings | Least privilege                      |

---

## Python

Source: dear-lucy-python (if Python present)

| Check            | How to verify                 | Pass criteria                   |
|------------------|-------------------------------|---------------------------------|
| Ruff configured  | Check pyproject.toml          | [tool.ruff] section present     |
| Bandit in CI     | Check CI pipeline             | Bandit or Semgrep p/python runs |
| Type hints       | Check pyproject.toml for mypy | mypy configured (if applicable) |
| Tests            | Check for pytest              | pytest configured, tests exist  |

---

## TypeScript

Source: dear-lucy-typescript (if TypeScript, JavaScript, React, Node.js
or Backstage present)

| Check              | How to verify                  | Pass criteria                         |
|--------------------|--------------------------------|---------------------------------------|
| Strict TypeScript  | Check tsconfig.json            | strict enabled or migration reason documented |
| ESLint             | Check eslint config            | typescript-eslint or project lint configured |
| Tests              | Check package.json scripts     | Test command exists and matches repo runner |
| Lockfile           | Check committed files          | yarn.lock, package-lock.json or pnpm-lock.yaml present |
| Boundary validation | Check API/scaffolder/catalog inputs | External input validated before use |

---

## PHP

Source: dear-lucy-php (if PHP present)

| Check               | How to verify                  | Pass criteria                      |
|---------------------|--------------------------------|------------------------------------|
| PHP-CS-Fixer        | Check .php-cs-fixer.php        | PSR-12 rules configured            |
| PHPStan in CI       | Check CI pipeline              | phpstan analyse runs, level >= 6   |
| Tests               | Check for phpunit.xml          | PHPUnit configured, tests exist    |
| composer.lock       | Check if committed             | lock file present in repo          |

---

## Bash

Source: dear-lucy-bash (if shell scripts present)

| Check               | How to verify                  | Pass criteria                      |
|---------------------|--------------------------------|------------------------------------|
| Strict mode         | Check script headers           | `set -euo pipefail` in every script |
| ShellCheck          | Run shellcheck or check CI     | No findings, disables have a reason |
| No eval on input    | Search for eval, bash -c       | No untrusted input executed as code |
| No inline secrets   | Search for passwords, keys     | Secrets from vault or identity     |

---

## WAF Pillars

Source: Azure Well-Architected Framework

Apply these for significant changes (new service, architecture change):

| Pillar                 | Key questions                                            |
|------------------------|----------------------------------------------------------|
| Security               | Threat model? Authentication? Authorization? Encryption? |
| Reliability            | Failure modes? Recovery? SLOs? Redundancy?               |
| Performance            | Benchmarks? Scaling? Bottlenecks? Caching?               |
| Operational Excellence | Monitoring? Alerting? Runbooks? Deployment?              |
| Cost                   | Budget? Right-sizing? Reserved instances? Waste?         |
| Compliance             | Regulations? Audit trail? Data residency?                |
| Team Topology          | Ownership? On-call? Escalation? Documentation?           |
| Developer Experience   | Local dev? CI speed? Onboarding time?                    |

Not every pillar applies to every change. Use judgment.

---

## Scoring

For the QA report:

| Status  | Criteria                                               |
|---------|--------------------------------------------------------|
| Pass    | Check passes completely                                |
| Warning | Partially implemented or needs improvement             |
| Fail    | Missing or misconfigured                               |
| N/A     | Not applicable (no Dockerfile = skip container checks) |

---

## Priority

When reporting recommendations:

1. **Blocking**: Security issues, secrets exposed, no scanning
2. **High**: Missing verification tools, no quality gates
3. **Medium**: Partial implementation, missing auto-updates
4. **Low**: Best practice improvements, documentation

Address blocking and high before release.

## Sources

| Claim                                                       | Authority                                                                                           | Checked    |
|-------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|------------|
| Commit format - conventional commits                        | https://www.conventionalcommits.org/en/v1.0.0/ (spec)                                               | 2026-07-28 |
| No hardcoded secrets - env vars or vault                    | https://12factor.net/config (Twelve-Factor App: Config)                                             | 2026-07-28 |
| SAST/SCA/secrets scanning in CI                             | https://csrc.nist.gov/pubs/sp/800/218/final (NIST SP 800-218, SSDF)                                 | 2026-07-28 |
| Blocking on CVSS >= 7.0 (High)                              | https://www.first.org/cvss/v3.1/specification-document (FIRST CVSS v3.1, severity scale)            | 2026-07-28 |
| SBOM generated per release                                  | https://www.cisa.gov/topics/information-communications-technology-supply-chain-security/sbom (CISA) | 2026-07-28 |
| ShellCheck - shell static analysis                          | https://www.shellcheck.net/ (ShellCheck)                                                            | 2026-11-07 |
| PHP-CS-Fixer - PSR-12 rules                                 | https://www.php-fig.org/psr/psr-12/ (PHP-FIG)                                                       | 2026-07-28 |
| K8s security context - runAsNonRoot, readOnlyRootFilesystem | https://kubernetes.io/docs/tasks/configure-pod-container/security-context/ (Kubernetes docs)        | 2026-07-28 |
| WAF pillars                                                 | https://learn.microsoft.com/en-us/azure/well-architected/pillars (Azure Well-Architected Framework) | 2026-07-28 |
| Bicep linter rules and @secure() handling                   | https://learn.microsoft.com/azure/azure-resource-manager/bicep/linter (Microsoft Learn)             | 2026-04-09 |
| PSRule for Azure - WAF-aligned IaC checks                   | https://azure.github.io/PSRule.Rules.Azure/ (Microsoft)                                             | 2026-04-09 |
