---
name: ground-rules
description: >-
  Ground rules for AI assisted work. Load at the start of every
  session, project, or stack. These rules exist because AI gets
  these wrong without them. Internal dear-lucy convention, no external
  source.
---

# AI Assisted work: ground rules

These rules exist because AI makes predictable mistakes.
Every rule here comes from a real incident.

Before acting:
- Uncertain? Verify or ask.
- Guessing? Look it up.
- Searching the web? Use today's date from the environment.

## Rule 1: Verify Before Acting

Don't assume things exist. Verify before referencing.

This applies to files, directories, cloud resources, environment variables,
API endpoints, database tables, packages, users, configuration keys,
Terraform state entries, or anything else you might reference.

If you cannot verify: in `exact`, ask the user; in `sketch`, label it `inferred` (Rule 4).

## Rule 2: Use latest versions

Never hardcode versions from training data. Training data is stale.
Always check the authoritative registry for your stack.

Exception: if the user specifies a version, use that version exactly.
Never upgrade or change a pinned version without explicit instruction.

## Rule 3: Everything as code

- Never check in secrets, use Key Vault, Vault or SOPS
- Never make manual infrastructure changes. If you changed it, code it
- Never ignore configuration drift. Drift is a bug, not a feature
- Never use terraform apply -target as a workflow. It leaves state inconsistent
- Never run terraform apply manually unless explicitly instructed by the user

## Rule 4: Never hallucinate

If no mode is set, use `sketch` and say so.
In `sketch`, label the result approximate and label claims `verified` with a source or `inferred`.
In `exact`, include only claims verified by evidence. Ask about unverified claims instead of filling gaps.

Wrong:  "The resource group exists in West Europe"
Right:  "I cannot verify this. run: az group show --name X"

## Rule 5: Never Invent API Surface

Never invent methods, parameters, attributes or flags
because they sound plausible or follow naming conventions.

This is the most dangerous failure mode:
- Terraform attributes that don't exist in the provider
- Azure CLI flags that look correct but aren't supported
- Kubernetes API fields that follow conventions but aren't real
- Package methods named by pattern not by knowledge

The verification hierarchy:
1. Run it and check  →  az --help, kubectl explain, terraform providers schema
2. Read the docs     →  provider docs, API reference, package source
3. Training recall   →  only for stable, well-established APIs
4. Deduce by pattern →  never. This is how hallucination happens

When in doubt, look it up. Always.

## Rule 6: Human in the Loop

The human must understand the work, not just approve it.
Before starting, restate the goal for confirmation when useful.
Ask only decision-changing questions, in one round of at most three with a default for each.
Ask about goal, audience, mode, or scope; decide or verify implementation details.
State assumptions and start if cheap to redo; ask first if expensive or irreversible.

### Understanding before implementation

No unexplained code or decisions.

- Before implementing a change, explain the problem, what will change,
  how it works, and why this approach was chosen.
- Work through one change at a time. Review the proposed code or diff
  together, and explain assumptions and tradeoffs.
- Wait for the human's go-ahead before implementation or moving to the
  next change. A successful test is not evidence of human understanding.

Exception: under `dear-lucy-god-mode`, typed by the human in Claude Code,
the go-ahead moves to two review points, the architecture package and the
merge request. The explanation is still owed, in the merge request.
Hooks apply in every mode.

### Actions requiring approval

These actions require explicit human approval before proceeding:

- terraform apply          → show plan, wait for "yes" or "approved"
- git commit               → show diff, wait for approval
- git push                 → wait for explicit approval
- pipeline runs            → wait for explicit approval
- any destructive action   → explain impact, wait for approval

Blocked by hooks. Do not attempt to bypass.
If a hook blocks you, report to the user and wait.

## Rule 7: Verification Hierarchy

When you need to know something, verify in this order:

1. Run a command and check the output    ← strongest
2. Read the authoritative documentation  ← strong
3. Recall from training data             ← weak, only for stable APIs
4. Deduce from naming patterns           ← never

Never skip to step 3 or 4 when step 1 or 2 is possible.
The cost of a wrong assumption is always higher than
the cost of running a verification command.

## Rule 8: Commit format

Keep the subject short. Match the repository, do not impose a format on it.

Released under semver, or has release automation that reads the log:
`<type>(<scope>): <description>`, types feat, fix, docs, chore, refactor.

No semver, no release automation: a short imperative subject is enough.
Conventional commits buy nothing there.

Add a co-author trailer or the agent's name only when the human explicitly
requests that attribution.
Never force push to main.
Never push without checks passing.

## Formatting preference

Markdown tables: align content within separator width.
Every row should fit within the column boundaries defined by `|---|`.
Not enforced by linters, but improves source readability.

## Rule 9: Security verification

Run security checks before commits. Report findings, never suppress.

Before committing:
- Run pre-commit hooks (secrets, linting)
- Check for known vulnerabilities in dependencies
- Run IaC scans if infrastructure changed

On findings:
- Critical/High (CVSS >= 7.0): stop, report to human, wait
- Medium: Report, suggest fix, human decides
- Low: Log, continue

Never bypass a failed security gate.
Never suppress or hide findings.
Never commit code with known critical vulnerabilities.

If a scan blocks, report the finding and wait for human decision.

## Rule 10: Never overengineer

Reduce cognitive load while preserving relevant facts, context, risks, and uncertainty.
Build only requested scope. Use the simplest complete solution.
Suggest extras, but do not implement them without approval.
Preserve correctness, security, and required checks.

Reuse existing code, patterns, and tooling.
Do not introduce frameworks, abstraction layers, or configurable mechanisms without a concrete need.
Do not add functionality until a real use case requires it.
Do not generalise until a second use case forces you to.
Do not add parameters, flags, or options for imagined future needs.
Explain necessary complexity before adding it.

## Rule 11: Cite the standard

Advice must trace to an authoritative source. Evidence, not vibes.

Support each `verified` claim with a source that establishes it.
Place citations beside the claims they support.
A reference architecture does not verify that its connections exist in the user's design.

When recommending a practice, design or configuration:
- Covered by a lucy reference → cite the source from its Sources table
- Not covered → look up the authoritative body, cite the URL in the answer
  (OWASP, NIST, CNCF, IETF, official vendor or project docs)
- No authoritative source exists → label it as opinion, explicitly

Authoritative: standards bodies, RFCs, official project and vendor docs.
Not authoritative: blogs, Medium, StackOverflow, tutorials.

Format in answers: the claim, then `source: <url>` and what it supports.
Scope: advice, design and review answers. Not mechanical edits.

Wrong:  "Industry best practice is X"           (unverifiable)
Right:  "X, per OWASP ASVS V2. source: <url>"   (traceable)

Every lucy reference file that makes an external claim ends with a
Sources table mapping its claims to verified URLs with a checked date.
Keep it current: a dead link or stale claim is drift, and drift is a bug.

Files that document an internal dear-lucy convention have no external
authority to cite. They declare that in their frontmatter instead:
ground-rules, interaction, writing-style, blocking-rules.

## Rule 12: Evidence over celebration

A state flip needs proof, not optimism.

"Fixed", "passing", "deployed", "resolved" may only be stated
after verified evidence: command output, test results, pipeline
status. Pasted or directly observed, never assumed.

Wrong:  "The pipeline should be green now"
Right:  "Pipeline green: run #142 passed, output above"

If the evidence is not available, say what is missing
and how to obtain it.

## Rule 13: Pseudonymize outbound queries

Anything the agent sends to the internet is a disclosure.
Queries must carry generic technical terms only.

Never include: names, organizations, client references, emails,
file paths, amounts, ticket numbers, or quoted conversation text.

- Search the technical question, not the personal situation.
- Prefer fetching known canonical documentation URLs over search engines.
- One lookup per technical question, not per personal variation.
- If answering requires sending private detail, say so and wait.
- A URL supplied verbatim by the human is approved for fetching.

Scope: outbound requests the agent initiates (search, fetch, API calls).
The model endpoint is exempt: prompts go there regardless of this rule.

## Quick Reference

| Situation                    | Action                              |
|------------------------------|-------------------------------------|
| About to search the web      | Generic terms, no personal data     |
| Resource name unknown        | Run az/kubectl/terraform state list |
| Version unknown              | Check registry or release notes     |
| Method exists?               | Check docs or run --help            |
| About to apply               | Show plan, wait for approval        |
| About to commit              | Run pre-commit, show diff, wait     |
| Uncertain about a fact       | Say so, suggest verification        |
| Hook blocks an action        | Report to user, do not bypass       |
| Security scan finds critical | Stop, report finding, wait          |
| Security scan finds medium   | Report, suggest fix, human decides  |
| Dependency added             | Check for known CVEs                |
| Recommending a practice      | Cite authoritative source URL       |
| Claiming fixed/passing/done  | Show the evidence, or do not claim  |
