# Repository analysis

Use this checklist to assemble evidence. It is an investigation guide, not a
required response template.

## Establish scope

- Identify every repository supplied by the user.
- Read repository instructions before other project documentation.
- Record the repository root, current revision, branch and available Git
  history without changing them.
- If a referenced repository is unavailable, mark it unknown rather than
  reconstructing it from references.

## Discover intent and value

Inspect:

- README files and project documentation;
- manifests and package metadata;
- examples, entry points and exposed interfaces;
- ownership, support and operational documentation;
- issue templates or roadmap files when present.

Determine the problem, consumer, delivered capability, replaced process or
system, and consequence of removal. A README claim verifies documented intent,
not necessarily implemented behavior. Confirm implementation separately.

## Map architecture and repository relationships

Trace:

- components, interfaces and data flows;
- platform and workload boundaries;
- shared libraries, IaC modules and generated artifacts;
- module sources, package dependencies and container images;
- pipeline triggers, artifact publication and downstream deployment;
- cross-repository paths, URLs, repository names and version references.

Classify each relationship as declared, implemented, inferred or unknown.
Shared naming alone does not prove a dependency.

## Establish foundations and lineage

Check evidence in this order:

1. explicit attribution, template metadata or upstream documentation;
2. Git remotes, forks, tags, merge history and common ancestors;
3. dependency or generator metadata with an exact project and version;
4. distinctive structural similarity.

Only the first three can verify lineage. Structural similarity can identify a
candidate for further verification but must remain **Inferred**.

For a verified upstream, identify:

- upstream project and exact version, tag or commit when available;
- the evidence tying this repository to it;
- files or commits added, removed or changed locally;
- whether upstream updates appear to be merged, copied or no longer tracked.

Do not estimate a version from file appearance. If no reproducible comparison
base exists, say divergence cannot be measured from the repository.

## Establish requirements

Inspect version and dependency declarations before documentation prose:

- runtime and tool version files;
- lock files and package manifests;
- Terraform and provider constraints;
- container base images and image tags or digests;
- pipeline runner images and installed tools;
- environment variable and secret name references;
- cloud identities, permissions and service connections;
- external APIs, registries, state stores and artifact repositories;
- network, DNS, certificate and bootstrap prerequisites.

Separate requirements to inspect code, validate it, build artifacts, provision
infrastructure and deploy workloads. Do not expose secret values.

## Trace infrastructure and delivery

Start at pipeline triggers and supported entry points, then follow:

1. validation and security gates;
2. artifact or image build;
3. publication and versioning;
4. infrastructure planning and provisioning;
5. environment promotion or reconciliation;
6. application deployment;
7. post-deployment verification and rollback.

Identify what is automated, manual, external or undocumented. A pipeline file
proves configuration exists, not that it has run successfully.

## Assess current state

Use four separate states:

- **Implemented**: working logic or configuration exists in the repository.
- **Deployable from code**: the complete code path and declared prerequisites
  are present, subject to external credentials and services.
- **Incomplete or experimental**: placeholders, disabled paths, TODOs,
  examples, inconsistent environments or missing dependencies limit use.
- **Unknown at runtime**: repository evidence cannot establish whether the
  system is currently deployed, healthy or used.

Look for tests, generated plans, release tags and retained validation evidence,
but do not equate their presence with a current passing result.

## Prepare the reading path

Recommend the smallest sequence that explains the system:

1. intent and system boundaries;
2. orchestration or primary entry point;
3. shared configuration and dependency declarations;
4. infrastructure composition;
5. workload deployment;
6. validation and operational behavior.

Explain why each path matters and what question it answers. Highlight generated
files, sensitive areas, ownership boundaries and coupling that should be
understood before changes.

## Evidence discipline

Prefer the strongest evidence available:

1. executable configuration, manifests and source;
2. lock files, generated metadata and Git history;
3. tests and retained validation output;
4. repository documentation;
5. structural inference.

When sources conflict, report the conflict. Do not silently choose the source
that creates the cleanest explanation.
