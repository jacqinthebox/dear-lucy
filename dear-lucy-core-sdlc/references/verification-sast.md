---
name: verification-sast
description: Static Application Security Testing and code quality analysis.
  Loaded when configuring SonarQube, Semgrep, or code quality gates.
---

# SAST - Static Application Security Testing

Analyze source code for vulnerabilities, code smells, and quality issues.
Runs after secrets detection, before deployment.

---

## Tools

| Tool                      | Strengths                         | Best for                        |
|---------------------------|-----------------------------------|---------------------------------|
| SonarQube/SonarCloud      | Comprehensive, quality + security | Enterprise, full visibility     |
| Semgrep                   | Fast, customizable rules          | Security-focused, CI            |
| CodeQL                    | Deep analysis, GitHub native      | GitHub repos, security research |
| Bandit                    | Python security                   | Python projects                 |
| ESLint + security plugins | JavaScript/TypeScript             | Frontend, Node.js               |

Recommended: **SonarQube** for quality + security combined.
Add **Semgrep** for security-specific rules.

---

## SonarQube setup

### Quality gate definition

Define what blocks a merge:

| Metric                         | Blocking threshold |
|--------------------------------|--------------------|
| New bugs                       | > 0                |
| New vulnerabilities            | > 0                |
| New security hotspots reviewed | < 100%             |
| New code coverage              | < 70%              |
| New duplicated lines           | > 3%               |
| New maintainability rating     | Worse than A       |
| New reliability rating         | Worse than A       |
| New security rating            | Worse than A       |

### Project configuration

```properties
# sonar-project.properties
sonar.projectKey=my-project
sonar.projectName=My Project
sonar.sources=src
sonar.tests=tests
sonar.exclusions=**/node_modules/**,**/vendor/**
sonar.coverage.exclusions=**/tests/**,**/*.spec.ts
sonar.javascript.lcov.reportPaths=coverage/lcov.info
sonar.python.coverage.reportPaths=coverage.xml
```

### CI configuration

#### GitHub Actions

```yaml
- name: SonarQube Scan
  uses: SonarSource/sonarqube-scan-action@master
  env:
    SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
    SONAR_HOST_URL: ${{ secrets.SONAR_HOST_URL }}

- name: SonarQube Quality Gate
  uses: SonarSource/sonarqube-quality-gate-action@master
  timeout-minutes: 5
  env:
    SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

#### GitLab CI

```yaml
sonarqube:
  stage: scan
  image: sonarsource/sonar-scanner-cli:latest
  variables:
    SONAR_USER_HOME: "${CI_PROJECT_DIR}/.sonar"
    GIT_DEPTH: "0"
  cache:
    key: "${CI_JOB_NAME}"
    paths:
      - .sonar/cache
  script:
    - sonar-scanner
      -Dsonar.projectKey=${CI_PROJECT_NAME}
      -Dsonar.qualitygate.wait=true
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

#### Azure DevOps

```yaml
- task: SonarQubePrepare@5
  inputs:
    SonarQube: 'SonarQubeConnection'
    scannerMode: 'CLI'
    configMode: 'file'

- task: SonarQubeAnalyze@5

- task: SonarQubePublish@5
  inputs:
    pollingTimeoutSec: '300'
```

---

## Semgrep setup

Fast, security-focused scanning with custom rules.

### CI configuration

```yaml
semgrep:
  stage: scan
  image: returntocorp/semgrep
  script:
    - semgrep ci --config auto --config p/security-audit
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

### Custom rules

```yaml
# .semgrep/rules.yaml
rules:
  - id: no-hardcoded-credentials
    patterns:
      - pattern: password = "..."
      - pattern: api_key = "..."
    message: Hardcoded credentials detected
    severity: ERROR
    languages: [python, javascript, typescript]

  - id: sql-injection
    patterns:
      - pattern: cursor.execute(f"...")
    message: Potential SQL injection
    severity: ERROR
    languages: [python]
```

### Rule packs

| Pack               | Focus               |
|--------------------|---------------------|
| `p/security-audit` | OWASP Top 10        |
| `p/secrets`        | Leaked secrets      |
| `p/ci`             | CI-optimized rules  |
| `p/python`         | Python-specific     |
| `p/typescript`     | TypeScript-specific |

---

## Security hotspots

SonarQube marks code that needs human review:

- Cryptography usage
- Authentication logic
- Input validation
- SQL queries
- File operations

**Hotspots must be reviewed** before quality gate passes.

Mark as:
- **Safe** - reviewed, no issue
- **Fixed** - issue addressed
- **Acknowledged** - accepted risk with justification

Never mark as Safe without actual review.

---

## Quality metrics

### Code smells

Maintainability issues that make code harder to understand:

- Long methods
- Complex conditionals
- Duplicate code
- Dead code
- Inconsistent naming

Not security issues, but increase risk of introducing bugs.

### Technical debt

Time estimate to fix all code smells.
Track trend over time. Debt should decrease, not grow.

### Coverage

Percentage of code exercised by tests.
Minimum 70% for new code. Aim for 80%+.

---

## Severity mapping

| SonarQube | CVSS equivalent   | Action          |
|-----------|-------------------|-----------------|
| Blocker   | Critical (9.0+)   | Block merge     |
| Critical  | High (7.0-8.9)    | Block merge     |
| Major     | Medium (4.0-6.9)  | Review required |
| Minor     | Low (0.1-3.9)     | Advisory        |
| Info      | -                 | Logged only     |

---

## False positives

### In SonarQube

Mark as "Won't Fix" with justification.
Or add inline comment:

```java
// NOSONAR: False positive - input is validated upstream
String query = buildQuery(userInput);
```

### In Semgrep

Add inline ignore:

```python
# nosemgrep: sql-injection
cursor.execute(query)  # Safe: query is parameterized
```

Document why. Review periodically.

---

## AI behavior

When Lucy encounters SAST findings:

### Blocking findings (Blocker/Critical)

```
STOP. Report the finding:
- Rule ID and description
- File and line number
- Severity
- Suggested fix if available

Wait for human to:
- Fix the issue
- Mark as false positive with justification
- Request exception (requires security lead)
```

### Non-blocking findings (Major/Minor)

```
Report in summary:
- Count by severity
- Top issues to address
- Link to full report

Suggest: "Consider fixing these before merge"
Continue if human approves.
```

### Quality gate failure

```
Report gate status:
- Which metrics failed
- Current vs required values
- Trend (improving or worsening)

Do not bypass. Wait for:
- Code fixes
- Threshold adjustment (requires justification)
- Exception approval
```

---

## Integration with IDE

Shift further left - catch issues while coding:

- **SonarLint** - IDE plugin, real-time feedback
- **Semgrep VSCode** - Rule matching as you type

Configure to match CI rules. No surprises at commit time.

---

## Checklist

- [ ] SonarQube project configured
- [ ] Quality gate defined with blocking thresholds
- [ ] CI pipeline runs analysis on every MR/PR
- [ ] Quality gate blocks merge on failure
- [ ] Semgrep added for security-specific rules
- [ ] Custom rules for project-specific patterns
- [ ] IDE plugins configured for developers
- [ ] Hotspot review process documented
- [ ] False positive handling documented

## Sources

| Claim                           | Authority                                                                                                                                                   | Checked    |
|---------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|------------|
| SonarQube quality gates         | https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates (SonarQube Server docs) | 2026-07-28 |
| Security hotspots reviewed 100% | https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates (Sonar way gate)        | 2026-07-28 |
| Semgrep security rules          | https://github.com/semgrep/semgrep (Semgrep Community Edition)                                                                                              | 2026-07-28 |
| Semgrep rule packs              | https://semgrep.dev/explore (Semgrep Registry)                                                                                                              | 2026-10-30 |
| Static analysis as SDL practice | https://www.microsoft.com/en-us/securityengineering/sdl/practices (Microsoft SDL)                                                                           | 2026-07-28 |
| CVSS severity mapping           | https://www.first.org/cvss/v3.1/specification-document (CVSS v3.1, qualitative severity scale)                                                              | 2026-07-28 |
