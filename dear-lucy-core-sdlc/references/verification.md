---
name: verification
description: Verification phase practices and quality gates.
  Loaded when reviewing, scanning, or validating changes before deployment.
---

# Verification phase

Does it work and is it good? Security scanned, quality checked, tests passing.

Anchored to Microsoft Security Development Lifecycle (SDL).
https://www.microsoft.com/en-us/securityengineering/sdl/practices

---

## Entry criteria

Before verification begins:

- Implementation complete
- All code committed
- Unit tests passing
- Linting gates passing

If these are not met, go back to Implementation phase.

---

## Exit criteria

Before moving to Deployment:

- All security scans passing
- Quality gates met
- No critical or high vulnerabilities
- Test coverage thresholds met
- Code review approved (4-eyes)

---

## Tool categories

| Category   | Purpose                    | Tools                       | Reference                  |
|------------|----------------------------|-----------------------------|----------------------------|
| SAST       | Static code analysis       | SonarQube, Semgrep, CodeQL  | verification-sast.md       |
| SCA        | Dependency vulnerabilities | Snyk, Dependabot, npm audit | verification-sca.md        |
| IaC        | Infrastructure security    | Checkov, tfsec, trivy fs    | verification-iac.md        |
| Containers | Image vulnerabilities      | Trivy, Grype                | verification-containers.md |
| Secrets    | Leaked credentials         | gitleaks, trufflehog        | verification-secrets.md    |

---

## Quality gates

### Blocking (merge blocked)

These findings block the pipeline. No exceptions.

- Critical vulnerabilities (CVSS >= 9.0)
- High vulnerabilities in production code (CVSS >= 7.0)
- Secrets detected in code
- Security hotspots not reviewed
- Test coverage below threshold

### Warning (merge allowed, review required)

These require acknowledgment but don't block.

- Medium vulnerabilities (CVSS 4.0-6.9)
- Code smells above threshold
- Duplicated code above threshold
- Missing documentation

### Informational (logged only)

- Low vulnerabilities
- Minor code style issues
- Suggestions for improvement

---

## Thresholds

Define per-project in pipeline configuration. Sensible defaults:

| Metric                   | Blocking | Warning |
|--------------------------|----------|---------|
| Critical vulnerabilities | > 0      | -       |
| High vulnerabilities     | > 0      | -       |
| Medium vulnerabilities   | -        | > 5     |
| Test coverage            | < 70%    | < 80%   |
| Duplicated lines         | > 10%    | > 5%    |
| Code smells              | > 50     | > 20    |
| Technical debt ratio     | > 10%    | > 5%    |

Adjust thresholds for legacy codebases. Never disable entirely.

---

## Pipeline integration

### Shift left order

Run fastest checks first. Fail fast.

```
1. Secrets detection     (seconds)
2. Linting               (seconds)
3. Unit tests            (seconds-minutes)
4. SAST                  (minutes)
5. SCA                   (minutes)
6. IaC scanning          (seconds)
7. Container scanning    (minutes)
8. Integration tests     (minutes)
```

### Parallel execution

Independent scans run in parallel:

```yaml
stages:
  - lint          # fast, sequential
  - test          # unit tests
  - scan          # SAST, SCA, IaC, containers in parallel
  - verify        # integration tests
```

### Caching

Cache dependencies and scan databases:

- SonarQube scanner cache
- Trivy vulnerability database
- npm/pip caches

---

## Break glass

Emergency bypass for critical production fixes.

Requirements:
- Incident ticket linked
- Security lead approval
- Time-boxed (fix scanned within 24h)
- Documented in post-incident review

Never disable scanning permanently. Never bypass for convenience.

---

## Reporting

### Per-commit

- Pass/fail status in PR
- Summary of findings
- Links to detailed reports

### Per-release

- Full vulnerability report
- SBOM (Software Bill of Materials)
- Compliance evidence

### Trending

- Vulnerability count over time
- Technical debt trend
- Coverage trend

---

## SDL alignment

Microsoft SDL verification practices:

| SDL Practice             | Lucy Implementation             |
|--------------------------|----------------------------------|
| Perform static analysis  | SAST (verification-sast.md)      |
| Perform dynamic analysis | Integration tests, DAST          |
| Fuzz testing             | Where applicable                 |
| Review attack surface    | IaC scanning, container scanning |
| Use approved tools       | Tool references in this folder   |

---

## AI behavior during verification

When Lucy (or any AI assistant) is working, these rules apply.

### Awareness triggers

| Trigger                       | Lucy should...                 |
|-------------------------------|---------------------------------|
| Code written, about to commit | Run pre-commit hooks            |
| PR ready for review           | Suggest verification checklist  |
| Dependency added              | Check for known CVEs            |
| IaC changed                   | Run `checkov` or `tfsec`        |
| Container image referenced    | Note image scanning requirement |

### What AI can do autonomously

```
CAN run (non-destructive, fast):
  - Pre-commit hooks
  - Linting with auto-fix
  - Local SAST scans
  - Dependency checks (npm audit, pip-audit)
  - IaC scans (checkov, tfsec)

SHOULD suggest:
  - "Run make check before committing"
  - "This dependency has CVE-XXXX (CVSS 8.1)"
  - "Checkov flagged insecure configuration"
  - "Consider adding tests for this change"

MUST escalate to human:
  - Any blocking finding (critical/high)
  - Any security gate failure
  - Any scan that cannot complete
  - Uncertainty about severity

NEVER:
  - Bypass a failed security gate
  - Suppress or hide findings
  - Commit despite blocking issues
  - Disable scans to make pipeline pass
```

### Reporting findings

When AI finds a security issue:

1. State the finding clearly
2. Include severity (CVSS if available)
3. Explain the risk in plain language
4. Suggest remediation if known
5. Wait for human decision on blocking issues

Example:
```
Found: CVE-2024-1234 in lodash@4.17.20
Severity: High (CVSS 7.5)
Risk: Prototype pollution allowing remote code execution
Fix: Upgrade to lodash@4.17.21

This is a blocking finding. Please decide:
- Upgrade the dependency
- Accept the risk (requires justification)
- Investigate further
```

### Phase transitions

Before moving from Implementation to Verification:
- Remind human to run `make check` or equivalent
- List any known issues from local scans

Before moving from Verification to Deployment:
- Confirm all scans passed
- Summarize any accepted risks
- Note any warnings that were acknowledged

---

## Checklist

- [ ] All tool categories configured
- [ ] Quality gates defined
- [ ] Thresholds set per project
- [ ] Pipeline runs scans in parallel
- [ ] Break glass procedure documented
- [ ] Reports accessible to team
- [ ] Trends monitored

## Sources

| Claim                         | Authority                                                                                      | Checked    |
|-------------------------------|------------------------------------------------------------------------------------------------|------------|
| Anchored to Microsoft SDL     | https://www.microsoft.com/en-us/securityengineering/sdl/practices (Microsoft SDL)              | 2026-07-28 |
| CVSS severity thresholds      | https://www.first.org/cvss/v3.1/specification-document (CVSS v3.1, qualitative severity scale) | 2026-07-28 |
| Shift left, scan every commit | https://csrc.nist.gov/projects/ssdf (NIST SP 800-218, SSDF v1.1)                               | 2026-07-28 |
| Secrets in code block merge   | https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html (OWASP)     | 2026-07-28 |
| SBOM per release              | https://www.cisa.gov/sbom (CISA SBOM)                                                          | 2026-07-28 |
