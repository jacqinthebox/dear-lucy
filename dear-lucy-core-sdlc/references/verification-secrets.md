---
name: verification-secrets
description: Secrets detection in code and commits.
  Loaded when configuring pre-commit hooks or CI pipelines.
---

# Secrets detection

Leaked credentials are the fastest path to a breach.
This check runs first, blocks everything else.

---

## Tools

| Tool           | Use case                       | Speed  |
|----------------|--------------------------------|--------|
| gitleaks       | Pre-commit + CI, comprehensive | Fast   |
| trufflehog     | Deep git history scanning      | Slower |
| detect-secrets | Yelp's baseline approach       | Fast   |
| git-secrets    | AWS-focused patterns           | Fast   |

Recommended: **gitleaks** for most projects.

---

## Pre-commit configuration

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: <latest>   # look up the current release, ground rule 2
    hooks:
      - id: gitleaks
```

Runs on every commit. Blocks commit if secrets found.

---

## CI configuration

### GitHub Actions

```yaml
- name: Secrets scan
  uses: gitleaks/gitleaks-action@v2
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

### GitLab CI

```yaml
secrets:
  stage: lint
  image: zricethezav/gitleaks:latest
  script:
    - gitleaks detect --source . --verbose
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

### Azure DevOps

```yaml
- task: Bash@3
  displayName: 'Secrets scan'
  inputs:
    targetType: 'inline'
    script: |
      docker run --rm -v $(Build.SourcesDirectory):/repo zricethezav/gitleaks:latest detect --source /repo
```

---

## Custom patterns

Add project-specific patterns in `.gitleaks.toml`:

```toml
[extend]
useDefault = true

[[rules]]
id = "internal-api-key"
description = "Internal API key pattern"
regex = '''INTERNAL_API_KEY[=:]\s*["']?([A-Za-z0-9_-]{32,})["']?'''
secretGroup = 1

[[rules]]
id = "azure-connection-string"
description = "Azure connection string"
regex = '''AccountKey=([A-Za-z0-9+/=]{86,88})'''
secretGroup = 1
```

---

## Allowlist

For false positives, add to `.gitleaks.toml`:

```toml
[allowlist]
description = "Known false positives"
paths = [
  '''test/fixtures/.*''',
  '''docs/examples/.*'''
]

[[allowlist.regexes]]
description = "Example API key in docs"
regex = '''EXAMPLE_API_KEY_DO_NOT_USE'''
```

Never allowlist real secrets. Fix the code instead.

---

## What to detect

### Always block

- AWS access keys and secret keys
- Azure service principal secrets
- GCP service account keys
- Private keys (RSA, SSH, PGP)
- Database connection strings with passwords
- API keys and tokens
- JWT secrets
- Passwords in configuration

### Common patterns

| Pattern     | Example                            |
|-------------|-----------------------------------|
| AWS         | `AKIA[0-9A-Z]{16}`                |
| Azure       | `AccountKey=...`                  |
| GitHub      | `ghp_[A-Za-z0-9]{36}`             |
| Slack       | `xox[baprs]-...`                  |
| Private key | `-----BEGIN RSA PRIVATE KEY-----` |

---

## Remediation

When a secret is found:

### 1. Do not commit

Stop. Do not push the secret to remote.

### 2. If already committed locally

```bash
# Remove from staging
git reset HEAD

# Remove secret from file
# Edit the file, remove the secret

# If committed but not pushed, amend
git commit --amend
```

### 3. If already pushed

The secret is compromised. You must:

1. **Rotate immediately** - generate new credentials
2. **Revoke the old secret** - disable in the provider
3. **Audit access** - check logs for unauthorized use
4. **Clean git history** (optional) - use BFG or git-filter-repo

```bash
# Using BFG Repo-Cleaner
bfg --delete-files secret.json
git reflog expire --expire=now --all
git gc --prune=now --aggressive
git push --force
```

Warning: Force push rewrites history. Coordinate with team.

### 4. Prevent recurrence

- Add pattern to `.gitleaks.toml`
- Use environment variables or secret manager
- Document in runbook

---

## Enforcement

| Stage      | Action               | Blocking           |
|------------|----------------------|--------------------|
| Pre-commit | gitleaks             | Yes - blocks commit |
| CI         | gitleaks             | Yes - blocks merge  |
| Scheduled  | trufflehog full scan | Alert only          |

No exceptions. Secrets in code always block.

---

## AI behavior

When Lucy detects a potential secret:

```
STOP immediately.
Do not commit.
Do not include the secret in any output.

Report:
- File and line number
- Type of secret detected
- Remediation steps

Wait for human to:
- Confirm it's a real secret or false positive
- Rotate credentials if needed
- Update allowlist if false positive
```

---

## Checklist

- [ ] gitleaks in pre-commit hooks
- [ ] gitleaks in CI pipeline
- [ ] Custom patterns for internal secrets
- [ ] Allowlist for known false positives
- [ ] Remediation runbook documented
- [ ] Scheduled full history scan (monthly)

## Sources

| Claim                            | Authority                                                                                                                              | Checked    |
|----------------------------------|----------------------------------------------------------------------------------------------------------------------------------------|------------|
| gitleaks in pre-commit and CI    | https://github.com/gitleaks/gitleaks (Gitleaks)                                                                                        | 2026-07-28 |
| trufflehog deep history scanning | https://github.com/trufflesecurity/trufflehog (TruffleHog)                                                                             | 2026-07-28 |
| Rotate immediately once pushed   | https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository (GitHub Docs) | 2026-07-28 |
| Never store secrets in code      | https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html (OWASP)                                             | 2026-07-28 |
