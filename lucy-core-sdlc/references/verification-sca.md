---
name: verification-sca
description: Software Composition Analysis for dependency vulnerabilities.
  Loaded when managing dependencies or configuring vulnerability scanning.
---

# SCA - Software Composition Analysis

Scan dependencies for known vulnerabilities.
Most breaches exploit known CVEs in outdated libraries.

---

## Tools

| Tool                   | Strengths                  | Best for                   |
|------------------------|----------------------------|----------------------------|
| Snyk                   | Comprehensive, fix PRs     | Enterprise, multi-language |
| Dependabot             | GitHub native, auto-PRs    | GitHub repos               |
| Renovate               | Highly configurable        | Self-hosted, GitLab        |
| npm audit              | Built-in, fast             | Node.js projects           |
| pip-audit              | Python-focused             | Python projects            |
| OWASP Dependency-Check | Open source, comprehensive | Any project                |
| Trivy                  | Fast, multi-purpose        | Containers + dependencies  |

Recommended: **Dependabot/Renovate** for auto-updates + **Snyk** or **Trivy** for scanning.

---

## Vulnerability databases

Tools pull from:

- **NVD** - National Vulnerability Database (NIST)
- **GitHub Advisory Database** - GitHub-curated
- **OSV** - Open Source Vulnerabilities
- **Snyk Vulnerability DB** - Snyk-curated

CVSS scores from NVD are the standard for severity.

---

## npm audit

Built into npm. Fast, free, always available.

### Check vulnerabilities

```bash
npm audit
```

### Fix automatically

```bash
npm audit fix
```

### CI configuration

```yaml
- name: npm audit
  run: npm audit --audit-level=high
```

`--audit-level=high` fails on high/critical only.

---

## pip-audit

Python equivalent of npm audit.

### Install and run

```bash
pip install pip-audit
pip-audit
```

### CI configuration

```yaml
- name: pip-audit
  run: |
    pip install pip-audit
    pip-audit --strict --vulnerability-service osv
```

---

## Snyk

Commercial tool with free tier. Comprehensive.

### CLI scan

```bash
snyk test
```

### CI configuration

```yaml
- name: Snyk scan
  uses: snyk/actions/node@master
  env:
    SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
  with:
    args: --severity-threshold=high
```

### Monitor for new vulnerabilities

```bash
snyk monitor
```

Alerts when new CVEs affect your dependencies.

---

## Dependabot (GitHub)

Automatic PR creation for vulnerable dependencies.

### Configuration

```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: "npm"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10
    groups:
      production:
        patterns:
          - "*"
        exclude-patterns:
          - "@types/*"
          - "*-types"

  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
```

### Security updates

Dependabot automatically creates PRs for security vulnerabilities.
These should be prioritized over regular updates.

---

## Renovate (GitLab/Self-hosted)

More configurable than Dependabot.

### Configuration

```json
// renovate.json
{
  "$schema": "https://docs.renovatebot.com/renovate-schema.json",
  "extends": ["config:base", ":semanticCommits"],
  "vulnerabilityAlerts": {
    "enabled": true,
    "labels": ["security"]
  },
  "packageRules": [
    {
      "matchUpdateTypes": ["patch", "minor"],
      "automerge": true
    },
    {
      "matchUpdateTypes": ["major"],
      "automerge": false
    }
  ]
}
```

---

## OWASP Dependency-Check

Open source, no vendor lock-in.

### CI configuration

```yaml
dependency-check:
  stage: scan
  image: owasp/dependency-check:latest
  script:
    - /usr/share/dependency-check/bin/dependency-check.sh
      --project "My Project"
      --scan .
      --format HTML
      --format JSON
      --failOnCVSS 7
  artifacts:
    paths:
      - dependency-check-report.html
```

`--failOnCVSS 7` blocks on high/critical.

---

## Trivy for dependencies

Trivy scans containers AND dependencies.

```bash
# Scan filesystem for vulnerabilities
trivy fs --severity HIGH,CRITICAL .

# Scan specific lockfile
trivy fs --scanners vuln package-lock.json
```

### CI configuration

```yaml
- name: Trivy scan
  uses: aquasecurity/trivy-action@master
  with:
    scan-type: 'fs'
    scan-ref: '.'
    severity: 'CRITICAL,HIGH'
    exit-code: '1'
```

---

## SBOM generation

Software Bill of Materials - list all dependencies.
Required for compliance (NIST, FDA, EU CRA).

### Generate with Trivy

```bash
trivy fs --format spdx-json -o sbom.json .
```

### Generate with Syft

```bash
syft . -o spdx-json > sbom.json
```

Store SBOM with each release for traceability.

---

## Severity and action

| CVSS    | Severity | Action                       |
|---------|----------|------------------------------|
| 9.0+    | Critical | Block merge, fix immediately |
| 7.0-8.9 | High     | Block merge, fix within sprint |
| 4.0-6.9 | Medium   | Warn, fix within month       |
| 0.1-3.9 | Low      | Log, fix when convenient     |

### Exploitability context

Not all CVEs are equally urgent:

- **EPSS score** - Exploit Prediction Scoring System
- **KEV** - CISA Known Exploited Vulnerabilities
- **Reachability** - Is the vulnerable code path used?

Prioritize: KEV > High EPSS > Reachable > Everything else

---

## Handling vulnerabilities

### Option 1: Upgrade

Best option. Update to patched version.

```bash
npm update vulnerable-package
pip install --upgrade vulnerable-package
```

### Option 2: Override/Patch

If upgrade not possible, force resolution:

```json
// package.json
{
  "overrides": {
    "vulnerable-package": "2.0.1"
  }
}
```

### Option 3: Accept risk

Document justification:
- Vulnerable code path not used
- Mitigating controls in place
- Upgrade blocked by compatibility

Requires security lead approval.

---

## AI behavior

When Lucy adds or updates a dependency:

### Before adding

```
Check: Is this dependency necessary?
Check: Is it actively maintained?
Check: Are there known vulnerabilities?

Report findings before proceeding.
```

### When vulnerability found

```
Report:
- Package name and version
- CVE ID
- CVSS score and severity
- Fixed version (if available)
- Exploitability context (KEV, EPSS)

If Critical/High (CVSS >= 7.0):
  STOP. Wait for human decision.

If Medium/Low:
  Report in summary. Continue if approved.
```

### Suggesting updates

```
When Dependabot/Renovate creates PR:
- Summarize the vulnerability
- Note breaking changes risk
- Suggest: "Review and merge if tests pass"
```

---

## Checklist

- [ ] npm audit / pip-audit in CI
- [ ] Snyk or Trivy for comprehensive scanning
- [ ] Dependabot/Renovate for auto-updates
- [ ] CVSS >= 7.0 blocks merge
- [ ] SBOM generated per release
- [ ] Vulnerability monitoring enabled
- [ ] Upgrade policy documented
- [ ] Risk acceptance process defined

## Sources

| Claim                                | Authority                                                                                                           | Checked    |
|--------------------------------------|---------------------------------------------------------------------------------------------------------------------|------------|
| NVD CVSS scores as severity standard | https://nvd.nist.gov/vuln-metrics/cvss (NVD, NIST)                                                                  | 2026-07-28 |
| CVSS severity and action thresholds  | https://www.first.org/cvss/v3.1/specification-document (CVSS v3.1, qualitative severity scale)                      | 2026-07-28 |
| EPSS exploit prediction              | https://www.first.org/epss/ (FIRST EPSS)                                                                            | 2026-07-28 |
| KEV known exploited vulnerabilities  | https://www.cisa.gov/known-exploited-vulnerabilities-catalog (CISA KEV)                                             | 2026-07-28 |
| npm audit CI gating                  | https://docs.npmjs.com/cli/v11/commands/npm-audit/ (npm docs)                                                       | 2026-07-28 |
| pip-audit scanning                   | https://github.com/pypa/pip-audit (PyPA)                                                                            | 2026-07-28 |
| Dependabot auto-updates              | https://docs.github.com/en/code-security/concepts/supply-chain-security/about-the-dependabot-yml-file (GitHub Docs) | 2026-07-28 |
| SBOM required for compliance         | https://www.cisa.gov/sbom (CISA SBOM)                                                                               | 2026-07-28 |
