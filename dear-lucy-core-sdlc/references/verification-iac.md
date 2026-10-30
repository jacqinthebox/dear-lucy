---
name: verification-iac
description: Infrastructure as Code security scanning.
  Loaded when writing Terraform, Kubernetes manifests, or CloudFormation.
---

# IaC - Infrastructure as Code Scanning

Scan infrastructure code for misconfigurations before deployment.
Cheaper to fix in code than in production.

---

## Tools

| Tool      | Strengths                      | Best for                       |
|-----------|--------------------------------|--------------------------------|
| Checkov   | Comprehensive, multi-framework | Terraform, K8s, CloudFormation |
| tfsec     | Fast, Terraform-focused        | Terraform-only projects        |
| Trivy     | Multi-purpose, fast            | Combined dependency + IaC      |
| KICS      | Broad coverage, customizable   | Multi-cloud, compliance        |
| Terrascan | Policy as code                 | Custom policies                |

Recommended: **Checkov** for comprehensive coverage.
Add **tfsec** for Terraform-specific deep checks.

---

## Checkov setup

### CLI scan

```bash
# Scan current directory
checkov -d .

# Scan specific file
checkov -f main.tf

# Scan with specific framework
checkov -d . --framework terraform

# Output formats
checkov -d . -o json
checkov -d . -o sarif
```

### CI configuration

#### GitHub Actions

```yaml
- name: Checkov scan
  uses: bridgecrewio/checkov-action@master
  with:
    directory: .
    framework: terraform
    soft_fail: false
    output_format: sarif
```

#### GitLab CI

```yaml
checkov:
  stage: scan
  image: bridgecrew/checkov:latest
  script:
    - checkov -d . --framework terraform --output cli --output sarif --output-file-path console,results.sarif
  artifacts:
    reports:
      sast: results.sarif
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

#### Azure DevOps

```yaml
- task: Bash@3
  displayName: 'Checkov scan'
  inputs:
    targetType: 'inline'
    script: |
      pip install checkov
      checkov -d $(Build.SourcesDirectory)/terraform --output cli --output junitxml --output-file-path console,CheckovReport.xml
- task: PublishTestResults@2
  inputs:
    testResultsFormat: 'JUnit'
    testResultsFiles: '**/CheckovReport.xml'
```

---

## tfsec setup

Fast, Terraform-specific scanner.

### CLI scan

```bash
# Scan current directory
tfsec .

# Severity filter
tfsec . --minimum-severity HIGH

# Specific format
tfsec . --format json
tfsec . --format sarif
```

### CI configuration

```yaml
- name: tfsec scan
  uses: aquasecurity/tfsec-action@v1.0.0
  with:
    soft_fail: false
    additional_args: --minimum-severity HIGH
```

---

## Trivy for IaC

Trivy scans containers, dependencies, AND IaC.

```bash
# Scan IaC files
trivy config .

# Terraform only
trivy config --file-patterns "*.tf" .

# Kubernetes manifests
trivy config --file-patterns "*.yaml" ./k8s/

# Severity filter
trivy config --severity HIGH,CRITICAL .
```

### CI configuration

```yaml
- name: Trivy IaC scan
  uses: aquasecurity/trivy-action@master
  with:
    scan-type: 'config'
    scan-ref: '.'
    severity: 'CRITICAL,HIGH'
    exit-code: '1'
```

---

## Common misconfigurations

### Terraform

| Check                     | Risk                   | Fix                      |
|---------------------------|------------------------|--------------------------|
| S3 bucket public access   | Data exposure          | Block public access      |
| Security group 0.0.0.0/0  | Unrestricted access    | Limit CIDR blocks        |
| Unencrypted storage       | Data at rest exposure  | Enable encryption        |
| No logging enabled        | Audit gap              | Enable CloudTrail/logging |
| Hardcoded secrets         | Credential exposure    | Use variables/vault      |
| Default VPC               | Network isolation      | Create custom VPC        |

### Kubernetes

| Check                     | Risk                 | Fix                 |
|---------------------------|----------------------|---------------------|
| privileged: true          | Container escape     | Remove privileged   |
| runAsRoot                 | Privilege escalation | runAsNonRoot: true  |
| No resource limits        | Resource exhaustion  | Set limits/requests |
| hostNetwork: true         | Network exposure     | Remove hostNetwork  |
| No readOnlyRootFilesystem | File tampering       | Set readOnly        |
| latest tag                | Unpredictable deploys | Pin image versions |

---

## Severity mapping

| Checkov/tfsec | CVSS equivalent | Action          |
|---------------|-----------------|-----------------|
| CRITICAL      | 9.0+            | Block merge     |
| HIGH          | 7.0-8.9         | Block merge     |
| MEDIUM        | 4.0-6.9         | Review required |
| LOW           | 0.1-3.9         | Advisory        |

---

## Suppressions

### Checkov skip

Inline in Terraform:

```hcl
resource "aws_s3_bucket" "example" {
  # checkov:skip=CKV_AWS_18:Bucket is for public static website
  bucket = "my-public-bucket"
}
```

In `.checkov.yaml`:

```yaml
skip-check:
  - CKV_AWS_18  # Public bucket - static website
```

### tfsec ignore

```hcl
resource "aws_security_group_rule" "example" {
  # tfsec:ignore:aws-ec2-no-public-ingress-sgr
  cidr_blocks = ["0.0.0.0/0"]
}
```

Document justification. Review suppressions periodically.

---

## Custom policies

### Checkov custom check

```python
# custom_checks/my_check.py
from checkov.terraform.checks.resource.base_resource_check import BaseResourceCheck
from checkov.common.models.enums import CheckResult, CheckCategories

class MyCustomCheck(BaseResourceCheck):
    def __init__(self):
        name = "Ensure custom requirement is met"
        id = "CKV_CUSTOM_1"
        supported_resources = ['aws_s3_bucket']
        categories = [CheckCategories.GENERAL_SECURITY]
        super().__init__(name=name, id=id, categories=categories, supported_resources=supported_resources)

    def scan_resource_conf(self, conf):
        # Custom logic
        if conf.get("tags"):
            return CheckResult.PASSED
        return CheckResult.FAILED

check = MyCustomCheck()
```

Run with:

```bash
checkov -d . --external-checks-dir ./custom_checks
```

---

## Pre-commit integration

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/bridgecrewio/checkov
    rev: <latest>   # look up the current release, ground rule 2
    hooks:
      - id: checkov
        args: ['--framework', 'terraform']

  - repo: https://github.com/aquasecurity/tfsec
    rev: <latest>
    hooks:
      - id: tfsec
```

Catches issues before commit. Fastest feedback loop.

---

## AI behavior

When Lucy writes or modifies IaC:

### Before committing

```
Run: checkov -d . --framework terraform (or appropriate framework)
Run: tfsec . (for Terraform)

Report findings before proceeding.
```

### Critical/High findings

```
STOP. Report the finding:
- Check ID and description
- Resource and line number
- Severity
- Suggested fix from tool output

Wait for human to:
- Fix the issue
- Add suppression with justification
- Request exception (requires security lead)
```

### Medium/Low findings

```
Report in summary:
- Count by severity
- Top issues to address
- Link to scan output

Suggest: "Consider fixing these before merge"
Continue if human approves.
```

### Common patterns to flag

When writing IaC, proactively note:
- "This security group allows 0.0.0.0/0 - is this intentional?"
- "No encryption specified - should I add it?"
- "Using latest tag - should I pin a specific version?"
- "This role has admin privileges - consider least privilege"

---

## Checklist

- [ ] Checkov or tfsec in CI pipeline
- [ ] Severity thresholds defined (block on HIGH+)
- [ ] Custom policies for organization requirements
- [ ] Suppressions documented with justification
- [ ] Pre-commit hooks configured
- [ ] Scan results in PR comments
- [ ] Trend tracking for IaC issues

## Sources

| Claim                            | Authority                                                                                         | Checked    |
|----------------------------------|---------------------------------------------------------------------------------------------------|------------|
| Checkov multi-framework scanning | https://www.checkov.io/ (Checkov docs)                                                            | 2026-07-28 |
| tfsec Terraform scanning         | https://github.com/aquasecurity/tfsec (tfsec, now part of Trivy)                                  | 2026-07-28 |
| Trivy IaC scanning               | https://trivy.dev/ (Trivy)                                                                        | 2026-07-28 |
| Kubernetes misconfigurations     | https://kubernetes.io/docs/concepts/security/pod-security-standards/ (K8s Pod Security Standards) | 2026-07-28 |
| Terraform/AWS misconfigurations  | https://www.cisecurity.org/benchmark/amazon_web_services (CIS AWS Foundations Benchmark)          | 2026-07-28 |
| Severity mapping                 | https://www.first.org/cvss/v3.1/specification-document (CVSS v3.1, qualitative severity scale)    | 2026-07-28 |
