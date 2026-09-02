---
name: verification-containers
description: Container image security scanning.
  Loaded when building Docker images or configuring container registries.
---

# Container Image Scanning

Scan container images for vulnerabilities before deployment.
Images contain OS packages, language dependencies, and application code.

---

## Tools

| Tool           | Strengths                          | Best for             |
|----------------|------------------------------------|----------------------|
| Trivy          | Fast, comprehensive, multi-purpose | General use, CI      |
| Grype          | Fast, Anchore ecosystem            | Anchore users        |
| Clair          | Registry integration               | Harbor, Quay         |
| Snyk Container | Fix advice, monitoring             | Enterprise           |
| Docker Scout   | Docker native                      | Docker Desktop users |

Recommended: **Trivy** for most projects. Fast, accurate, well-maintained.

---

## Trivy setup

### CLI scan

```bash
# Scan image
trivy image nginx:latest

# Severity filter
trivy image --severity HIGH,CRITICAL nginx:latest

# Exit with error on findings
trivy image --exit-code 1 --severity HIGH,CRITICAL nginx:latest

# Scan before push
trivy image --exit-code 1 myregistry/myapp:v1.0.0

# Scan local image
docker build -t myapp:test .
trivy image myapp:test
```

### Output formats

```bash
# Table (default)
trivy image nginx:latest

# JSON for processing
trivy image -f json -o results.json nginx:latest

# SARIF for GitHub/GitLab
trivy image -f sarif -o results.sarif nginx:latest

# SBOM generation
trivy image -f spdx-json -o sbom.json nginx:latest
```

### CI configuration

#### GitHub Actions

```yaml
- name: Build image
  run: docker build -t myapp:${{ github.sha }} .

- name: Trivy scan
  uses: aquasecurity/trivy-action@master
  with:
    image-ref: 'myapp:${{ github.sha }}'
    format: 'sarif'
    output: 'trivy-results.sarif'
    severity: 'CRITICAL,HIGH'
    exit-code: '1'

- name: Upload SARIF
  uses: github/codeql-action/upload-sarif@v2
  with:
    sarif_file: 'trivy-results.sarif'
```

#### GitLab CI

```yaml
container_scan:
  stage: scan
  image: aquasec/trivy:latest
  script:
    - trivy image
      --exit-code 1
      --severity HIGH,CRITICAL
      --format json
      --output trivy-report.json
      $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
  artifacts:
    reports:
      container_scanning: trivy-report.json
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

#### Azure DevOps

```yaml
- task: trivy@1
  inputs:
    image: '$(containerRegistry)/$(imageRepository):$(tag)'
    severities: 'HIGH,CRITICAL'
    exitCode: '1'
```

---

## Grype setup

Anchore's standalone scanner. Fast and accurate.

### CLI scan

```bash
# Scan image
grype nginx:latest

# Fail on severity
grype nginx:latest --fail-on high

# JSON output
grype nginx:latest -o json > results.json
```

### CI configuration

```yaml
- name: Grype scan
  uses: anchore/scan-action@v3
  with:
    image: 'myapp:${{ github.sha }}'
    fail-build: true
    severity-cutoff: high
```

---

## What to scan

### Vulnerability sources

| Layer            | Contains     | Examples               |
|------------------|--------------|------------------------|
| Base OS          | OS packages  | Alpine apk, Debian apt |
| Language runtime | Runtime deps | Node.js, Python, Java  |
| App dependencies | Libraries    | npm, pip, Maven        |
| Application      | Your code    | Built artifacts        |

All layers can have vulnerabilities. Scan the full image.

### Scan timing

| When       | What                    | Blocking |
|------------|-------------------------|----------|
| Build time | Built image before push | Yes      |
| Registry   | On push to registry     | Yes      |
| Scheduled  | All deployed images     | Alert    |
| Runtime    | Continuous monitoring   | Alert    |

Build-time scanning catches issues earliest. Registry scanning prevents deployment. Runtime monitoring catches new CVEs.

---

## Base image selection

### Minimize attack surface

| Base        | Size   | Packages | Security            |
|-------------|--------|----------|---------------------|
| scratch     | 0      | None     | Best (for Go, Rust) |
| distroless  | Small  | Minimal  | Excellent           |
| Alpine      | ~5MB   | Minimal  | Good                |
| Debian slim | ~80MB  | Reduced  | Good                |
| Ubuntu      | ~100MB | Full     | More patches needed |

Prefer: `distroless` > `alpine` > `slim` variants.

### Keep updated

```dockerfile
# Pin major.minor, not patch
FROM node:20-alpine

# Or use digest for reproducibility
FROM node@sha256:abc123...
```

Update base images weekly. Automate with Dependabot/Renovate.

---

## Dockerfile best practices

Security-focused Dockerfile patterns:

```dockerfile
# Use specific version
FROM node:20.10-alpine

# Create non-root user
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Copy only needed files
COPY --chown=appuser:appgroup package*.json ./
RUN npm ci --only=production

COPY --chown=appuser:appgroup . .

# Run as non-root
USER appuser

# Use COPY, not ADD (unless extracting archives)
COPY app.js ./

# No secrets in image
# Never: COPY .env ./
# Instead: mount at runtime

# Read-only filesystem compatible
RUN mkdir -p /app/tmp && chown appuser:appgroup /app/tmp

# Health check
HEALTHCHECK --interval=30s --timeout=3s \
  CMD wget --quiet --tries=1 --spider http://localhost:3000/health || exit 1
```

---

## Multi-stage builds

Reduce final image size and attack surface:

```dockerfile
# Build stage - has build tools
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage - minimal
FROM node:20-alpine AS production
WORKDIR /app

# Non-root user
RUN addgroup -S app && adduser -S app -G app

# Only production deps
COPY package*.json ./
RUN npm ci --only=production && npm cache clean --force

# Only built artifacts
COPY --from=builder /app/dist ./dist

USER app
CMD ["node", "dist/index.js"]
```

Build stage vulnerabilities don't reach production.

---

## Severity and action

| CVSS    | Severity | Action                     |
|---------|----------|----------------------------|
| 9.0+    | Critical | Block deployment           |
| 7.0-8.9 | High     | Block deployment           |
| 4.0-6.9 | Medium   | Review, fix in sprint      |
| 0.1-3.9 | Low      | Track, fix when convenient |

### Fixable vs unfixable

```bash
# Show only fixable vulnerabilities
trivy image --ignore-unfixed nginx:latest
```

Prioritize fixable issues. Track unfixable in risk register.

---

## Handling findings

### Option 1: Update base image

```dockerfile
# Before
FROM node:18-alpine

# After - newer patch
FROM node:18.19-alpine
```

Most vulnerabilities fixed by updating base.

### Option 2: Update packages

```dockerfile
# Update specific package in Alpine
RUN apk upgrade --no-cache libcurl
```

### Option 3: Remove unnecessary packages

```dockerfile
# Remove package not needed at runtime
RUN apk del git curl wget
```

### Option 4: Accept risk

Document in `.trivyignore`:

```
# CVE-2024-1234: Not exploitable in our context
# Approved by: security-team
# Review date: 2024-03-01
CVE-2024-1234
```

Requires security lead approval. Set review date.

---

## Registry scanning

### Harbor

Built-in Trivy scanner:

```yaml
# Harbor configuration
scanner:
  type: trivy
  threshold: high
  prevent_vulnerable_images: true
```

### AWS ECR

Enable scan on push:

```hcl
resource "aws_ecr_repository" "app" {
  name = "myapp"

  image_scanning_configuration {
    scan_on_push = true
  }
}
```

### Azure ACR

```hcl
resource "azurerm_container_registry" "acr" {
  name                = "myacr"
  sku                 = "Premium"

  # Defender for Containers provides scanning
}
```

---

## AI behavior

When Lucy works with container images:

### When building images

```
After docker build, before push:
  Run: trivy image --severity HIGH,CRITICAL <image>

Report findings before proceeding.
```

### When writing Dockerfiles

Proactively note:
- "Using root user - should I add non-root user?"
- "Using :latest tag - should I pin a version?"
- "ADD used - COPY is safer unless extracting archives"
- "Secrets in Dockerfile - these will be in the image layer"

### Critical/High findings

```
STOP. Report the finding:
- CVE ID
- Package and version
- Fixed version (if available)
- CVSS score

Wait for human to:
- Update base image
- Update package
- Accept risk with justification
```

### Medium/Low findings

```
Report in summary:
- Count by severity
- Most impactful issues
- Quick wins (easy fixes)

Suggest: "Consider fixing before deployment"
Continue if human approves.
```

### On new image referenced

```
When a new base image is introduced:
- Note the image and tag
- Suggest: "Run trivy image <image> to check for vulnerabilities"
- If using :latest: "Consider pinning to specific version"
```

---

## SBOM for containers

Generate SBOM for each released image:

```bash
# With Trivy
trivy image -f spdx-json -o sbom.json myapp:v1.0.0

# With Syft
syft myapp:v1.0.0 -o spdx-json > sbom.json
```

Store with release artifacts. Required for compliance (NIST, EU CRA).

---

## Checklist

- [ ] Trivy or Grype in CI pipeline
- [ ] Scan before push (build-time)
- [ ] Registry scanning enabled
- [ ] Block on HIGH/CRITICAL
- [ ] Non-root user in Dockerfile
- [ ] Multi-stage builds used
- [ ] Base images pinned to version
- [ ] Base image updates automated
- [ ] SBOM generated per release
- [ ] `.trivyignore` for accepted risks
- [ ] Scheduled scans for deployed images

## Sources

| Claim                                         | Authority                                                                                      | Checked    |
|-----------------------------------------------|------------------------------------------------------------------------------------------------|------------|
| Trivy image scanning                          | https://trivy.dev/docs/latest/guide/target/container_image/ (Trivy docs)                       | 2026-07-28 |
| Grype image scanning                          | https://github.com/anchore/grype (Anchore Grype)                                               | 2026-07-28 |
| Scan full image, minimal base images          | https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-190.pdf (NIST SP 800-190)    | 2026-07-28 |
| Dockerfile best practices (non-root, pinning) | https://docs.docker.com/build/building/best-practices/ (Docker docs)                           | 2026-07-28 |
| Multi-stage builds                            | https://docs.docker.com/build/building/multi-stage/ (Docker docs)                              | 2026-07-28 |
| CVSS severity and action thresholds           | https://www.first.org/cvss/v3.1/specification-document (CVSS v3.1, qualitative severity scale) | 2026-07-28 |
| SBOM per released image                       | https://www.cisa.gov/sbom (CISA SBOM)                                                          | 2026-07-28 |
