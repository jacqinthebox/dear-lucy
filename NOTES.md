# NOTES.md

Every design decision in Lucy traces to evidence.
This file maps decisions to sources.
If a decision has no source, it is marked as an assumption to be validated.

---

## How to use Lucy

### Project setup
Every project repo has an AGENTS.md that tells the agent which skills to load:
```markdown
# My Project

Load skills:
- dear-lucy-core-governance
- dear-lucy-core-principles
- dear-lucy-terraform

Environment codes: dev, acc, prd
```

`init.sh` runs its `main` function in a subshell. It returns failures without
changing the caller's working directory or shell options when sourced in Bash.
The caller's own errexit setting still applies to a failing source command.
File writes and hook installation failures are checked explicitly; missing or
invalid stack selections fail instead of silently choosing a configuration.
Setup inside a Git working tree targets the Git root, including `.git` files.
Non-Git directories are supported as workspace roots: Lucy instructions are
created there, while repository-specific pre-commit configuration is skipped.
Both `AGENTS.md` and `CLAUDE.md` receive references to the actual installation
directory, preserving existing project instructions. `AGENTS.md` gets a plain
`See <path>` pointer; `CLAUDE.md` gets an `@<path>` import, because Claude Code
expands imports into context and does not follow a plain pointer. An import
outside the project asks for approval once per project.
Git repositories receive idempotent sections in `.git/info/exclude`, never
`.gitignore`, for local AI instructions, tool state and `local-docs/`. The
latter is the default location for disposable agent working documents, not
required project documentation. Setup also adds JetBrains and macOS patterns.
Existing entries are preserved; repeated initialization does not add duplicate
patterns or section headings.
Already tracked AI files are reported. Only at a terminal does setup offer
`git rm --cached` (default No), and it never commits; scripted runs stay
report-only. Non-Git directories get no exclude, because the exclude file lives
in Git metadata.

| Claim                                   | Source                                  | Checked    |
|-----------------------------------------|-----------------------------------------|------------|
| CLAUDE.md `@path` imports load content  | https://code.claude.com/docs/en/memory  | 2026-10-30 |
| External imports need one-time approval | https://code.claude.com/docs/en/memory  | 2026-10-30 |

### Cross-agent installation

Global instructions are symlinked to the canonical `AGENTS.md` for Pi, Copilot
CLI and Codex. Skills go into the existing Claude/Copilot directories and the
shared `~/.agents/skills` location for Pi and Codex. Existing personal files and
conflicting symlinks are never replaced; warnings identify incomplete integration.
Codex and Copilot profile directory overrides are respected. Instruction
overrides are reported, not changed. These are local project design decisions.
`install.sh --uninstall` removes only `dear-lucy-*` and instruction symlinks
that point into the checkout, and the opencode marker block. Hooks are
installed by hand, so uninstall leaves them and `settings.json` alone.

Regression tests use Bash and Git, with a pre-commit stub and isolated home.
`make test` and the setup pre-commit hook exercise the same tests without new
test dependencies or modifications to personal agent configuration.

| Claim                              | Source                                                                                                      | Checked    |
|------------------------------------|-------------------------------------------------------------------------------------------------------------|------------|
| Codex global and project guidance  | https://developers.openai.com/codex/guides/agents-md/                                                          | 2026-09-08 |
| Codex shared user skill directory  | https://developers.openai.com/codex/skills/                                                                   | 2026-09-08 |
| Pi instruction discovery           | https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/README.md#context-files                    | 2026-09-08 |
| Pi shared skill discovery          | https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/skills.md#locations                    | 2026-09-08 |
| Copilot global and project guidance| https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions                | 2026-09-08 |

### Skill loading
Agent reads SKILL.md files first (short, essential rules).
References load on demand when the agent needs detail.

### Repository sync

`dear-lucy-repo-sync` handles requests to update repositories and explain the
incoming changes. This is one repeatable procedure in the current conversation,
not a separate worker. A Markdown skill is sufficient; no new agent, script
or dependency is needed. Existing installer discovery links the new skill.

The skill preserves current branches and local work. It uses configured
upstreams and fast-forward-only pulls, with rebase, autostash and recursive
submodule updates disabled. Dirty working trees and incomplete Git operations
are skipped. Errors remain visible; independent repositories can still update.
These safety choices are local project conventions.

Before/after HEAD IDs delimit the change report. The agent reads incoming
diffs rather than treating commit messages as evidence of behavior. It reports
partial review, local-ahead states and blocked updates explicitly. Sync does
not execute incoming project code or create report files by default.

Decision: user request, October 22, 2026.

| Claim                              | Source                            | Checked    |
|------------------------------------|-----------------------------------|------------|
| Pull options and upstream behavior | https://git-scm.com/docs/git-pull  | 2026-10-22 |
| Comparing two commits and paths    | https://git-scm.com/docs/git-diff  | 2026-10-22 |

### Flow
```
User: "Create a storage account for tfstate"

Agent loads: dear-lucy-core-governance/SKILL.md
Agent sees:  naming pattern, lowercase, hyphens
Agent produces: satfstatedevwe01

User: "Add lifecycle protection"

Agent loads: dear-lucy-terraform/references/lifecycle.md
Agent sees:  prevent_destroy pattern
Agent applies it
```

### In Claude Code
Add skills to `.claude/skills/` or reference them via MCP.
The SKILL.md frontmatter (name, description) tells Claude when to load each skill.

### Key principle
- SKILL.md = always loaded, short, blocking rules
- references/ = loaded on demand, detailed patterns

### Model selection

Which model for which task (validated by LLM council, March 2026):

| Task                                         | Best pick                 |
|----------------------------------------------|---------------------------|
| Architecture decision, security review       | Opus 4.6                  |
| Daily coding with governance awareness       | Sonnet 4.6 or GPT-5.4     |
| Multi-file IaC refactor with tests           | GPT-5.3-Codex or GPT-5.1  |
| Quick bug fix, config tweak, rename          | Haiku 4.5 or GPT-5.4 mini |
| Pipeline debugging, log analysis             | GPT-5.1 or Sonnet 4.6     |
| Documentation, runbooks, explanations        | GPT-5.4 or Gemini 3 Pro   |
| QA audit against Lucy standards             | Opus 4.6 or Gemini 3 Pro  |

### Council findings

LLM council evaluated Lucy (March 2026). All models rated 4-5/5.

What the council agrees on:
- Lucy works. No model said the framework gets in the way.
- Checklists matter. Easier to follow than prose rules.
- Enforcement beats advisory. Hooks are where the real safety comes from.
- Each model knows its lane. No model claimed to be best at everything.

Key quotes:
- GPT-5.1: "The more you encode as machine-checkable hooks, the better I perform"
- Gemini 3 Pro: "Lucy and I will fight you every step of the way on quick and dirty"
- Haiku 4.5: "I can apply explicit rules; I miss the spirit of implicit ones"

Cross-model support achieved via:
- `.github/copilot-instructions.md` with inline blocking rules
- `.github/instructions/*.instructions.md` per-topic files
- `GEMINI.md` with same blocking rules
- Checklist format instead of prose

These four are generated from
`dear-lucy-core-principles/references/blocking-rules.md` by `sync-agents.sh`.
Hand-maintained copies drifted: they lagged two ground rules behind and
grew a third, competing naming pattern. Generation plus a `make check-sync`
commit gate is what keeps inline copies honest.

---

## Theoretical foundation

### Context Engineering
The performance of LLMs is determined by the quality of context
provided at inference time, not model size alone.

Survey of Context Engineering for LLMs (2025)
https://arxiv.org/abs/2507.13334

Agentic Context Engineering: ACE (ICLR 2026)
https://arxiv.org/abs/2510.04618

Effective Context Engineering for AI Agents, Anthropic
https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

### Agent Skills format

Why skills, not one big file:
Curated skills raise pass rate by 16.2 percentage points.
Focused skills with 2-3 modules outperform comprehensive documentation.

SkillsBench (2026)
https://arxiv.org/abs/2602.12670v1

Why human authored:
Self-generated skills provide no benefit on average.
Models cannot reliably author the procedural knowledge
they benefit from consuming.

SkillsBench (2026)
https://arxiv.org/abs/2602.12670v1

Evaluating AGENTS.md (2026)
https://arxiv.org/abs/2602.11988
Developer-provided context files outperform LLM-generated ones.

Why progressive disclosure:
Context must be treated as a finite resource with diminishing
marginal returns. Every token depletes the attention budget.

Effective Context Engineering, Anthropic
https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

Agent Skills specification
https://agentskills.io/specification

Why minimal AGENTS.md:
Unnecessary requirements from context files make tasks harder.
Context files increase inference cost by over 20%.

Evaluating AGENTS.md (2026)
https://arxiv.org/abs/2602.11988

Why .agents/skills/ and .claude/skills/:
Cross-client skill discovery convention.

Agent Skills client implementation
https://agentskills.io/client-implementation/adding-skills-support

GSD changelog confirms .claude/skills/ path
https://github.com/gsd-build/get-shit-done/releases

Why SLM compatible:
Moderately sized SLMs of 12B-30B parameters benefit
substantially from the Agent Skills approach.

Agent Skill Framework + SLMs (2026)
https://arxiv.org/abs/2602.16653

### Agent profiles (custom agents)

Why agents in addition to skills:
A skill is knowledge loaded into the main context and runs sequentially there.
An agent is a separate worker with its own context window and tools, invoked
explicitly or delegated to. Agents earn their keep when work should run in
isolation or fan out in parallel, keeping the main conversation focused.

GitHub Copilot CLI custom agents
https://docs.github.com/en/copilot/how-tos/use-copilot-agents/use-copilot-cli#use-custom-agents

Why these three (dear-lucy-qa, dear-lucy-architecture, dear-lucy-onboarding):
Each wraps an existing dear-lucy skill that is itself an orchestration or a
paced, multi-step engagement rather than a single inline procedure:
- dear-lucy-qa audits a repo or a multi-repo workspace; the fan-out (one
  auditor per repo, aggregated) is the reason it is an agent, not a skill.
- dear-lucy-architecture and dear-lucy-onboarding are gated, one-topic-at-a-time
  engagements that benefit from a dedicated, isolated context.

A fourth agent, dear-lucy-azure-diagram, is not a skill wrapper: it turns a
design or statement of work into a draw.io diagram (.drawio XML with official
Azure mscae/ icons), either a solution architecture or an ERD. It checks
connections against the supplied design and service documentation.
Reference architectures may fill gaps only in sketch mode.
Each added node or connection is labeled
"from reference architecture, not confirmed" and cites its source.
In exact mode, it asks the human about unconfirmed connections or decisions.
It does not fill gaps from reference architectures or assumptions.
This applies ground rule 11 (cite the standard) and 5 (never invent API
surface - fall back to a labelled box when a shape id is unverified).
It is a producer, distinct from dear-lucy-architecture which facilitates method.

Reason: a reference architecture does not confirm a connection in the
assignment's design. Unlabeled fills made diagrams appear more certain than
the evidence allowed.

Decision: user request, November 1, 2026

Interaction decision: "let's ..." is an invitation to think together, not an
instruction. Act only on an explicit request. Reason: an agent wrote and pushed
a PR description after "let's now prep the PR". Internal dear-lucy convention
based on observed interaction friction, 2026-11-18.

### Evidence, scope, and interaction rules

Rule 4 defines sketch and exact modes and requires verified or inferred claim labels.
Rule 6 limits clarification to one round of up to three decision-changing questions.
Rule 10 limits implementation to requested scope and leaves extras as suggestions.
Rule 11 requires sources that establish verified claims.
The interaction reference defines concise answer shapes and points question policy to Rule 6.

Reason: vague summaries did not tell the agent how to handle uncertainty,
clarifying questions, scope, or answer length.

Decision: user request, November 1, 2026

### Framework maintainer skill

Move the dear-lucy maintenance and language-skill procedures from AGENTS.md
into an on-demand skill. Keep only a load pointer in AGENTS.md.
Add the skill to the AGENTS.md and README.md discovery tables.

Reason: these procedures apply only when changing dear-lucy itself.
Loading them in every project adds irrelevant instruction context.

Decision: user request, November 1, 2026

A fifth agent, dear-lucy-terraform-build, wraps the dear-lucy-terraform skill
for standards but adds what a skill cannot do inline: it discovers the right
Azure Verified Module (AVM) on the Terraform registry, pins its latest
published version (ground rule 2, never hardcode a version from training),
reads the module's real inputs/outputs (ground rule 5, never invent API
surface), and scaffolds a root main.tf, a reusable module, or a composition
stack to dear-lucy-terraform and dear-lucy-core-governance standards. When no
AVM exists it composes from the azurerm provider directly and says so. It
builds; dear-lucy-architecture chooses the architecture and dear-lucy-azure-
diagram draws it.

A sixth agent, dear-lucy-coder, is a polyglot coder: it writes or changes code
in any language dear-lucy covers (Terraform, Bicep, Kubernetes, Python,
TypeScript/JavaScript, PHP, and Bash). It owns dispatch, not standards - it
identifies the language, loads the matching dear-lucy-<language> skill plus
dear-lucy-core-principles (and dear-lucy-core-governance for cloud resources),
and codes to it. DRY: it adds no new standard. Bicep got a new language skill
(dear-lucy-bicep) so the coder can cite a standard; Bash got its own skill
(dear-lucy-bash) in 2026-11. It writes code; dear-lucy-terraform-build
scaffolds Terraform from an AVM specifically, and dear-lucy-qa audits
existing code.

Naming convention: all custom agents carry the -agent suffix
(dear-lucy-qa-agent, dear-lucy-architecture-agent, dear-lucy-onboarding-agent,
dear-lucy-azure-diagram-agent, dear-lucy-terraform-build-agent,
dear-lucy-coder-agent). The suffix disambiguates an agent from the skill it may
wrap (dear-lucy-qa-agent vs the dear-lucy-core-qa skill) and makes agent
invocation unambiguous. The filename stem and the `name:` frontmatter must
match for clean `/agent <name>` invocation.

DRY: agent bodies do not restate skill content. Each loads its source skill
(dear-lucy-core-qa, dear-lucy-architecture, dear-lucy-project-onboarding) as the
single source of truth and adds only orchestration, pacing and boundaries.

Why one generated file per runtime, not one shared file:
The first version symlinked one Copilot-format file into ~/.copilot/agents,
~/.config/opencode/agents and ~/.claude/agents. `opencode agent list` showed it
loading, and Claude Code listed it too, but loading is not working:
- Claude Code ignores `disable-model-invocation` and `userInvocable`; they are
  not subagent fields. Nothing kept the agents explicit-only.
- Copilot spells the key `user-invocable`; `userInvocable` was ignored there too.
- A Claude Code subagent returns one report to the main session and cannot
  ask the user anything, so the paced agents (onboarding, architecture) could
  not pace. Run as the session agent (`claude --agent`) they can.
- opencode passes unknown frontmatter keys to the model provider as model
  options, so keys meant for another runtime are not harmless there.
- Read-only was prose only: no file restricted tools.
Each source in agents/source/ declares two neutral keys, `access`
(read-only | write) and `interaction` (paced | task). sync-agents.sh maps them
to each runtime's own fields and writes agents/{claude,opencode,copilot}/;
install.sh links each into its home. `make check-sync` fails a commit when a
generated file was edited by hand, and tests/setup.sh checks the opencode
keys and the read-only restrictions.

Claude Code subagents
https://code.claude.com/docs/en/sub-agents
opencode agents
https://opencode.ai/docs/agents/
Copilot custom agents configuration
https://docs.github.com/en/copilot/reference/custom-agents-configuration

Why explicit invocation:
An auditor, an architecture facilitator and a read-only onboarder should run
when the human asks, not be auto-delegated mid-task. Matches ground rule 6.
Copilot has a field for it (`disable-model-invocation: true`). Claude Code
and opencode do not; there the description says "Use only when the user
explicitly asks", and paced agents are opencode `mode: primary`, which the
model does not delegate to.

Why Copilot task agents set disable-model-invocation: false:
In Copilot the flag hides the agent from the model entirely, so "use
dear-lucy-coder-agent" failed and the main agent did the work itself
(smoke test, Copilot CLI 1.0.105). Task agents need delegation to work at
all; paced agents keep the flag and run via /agent.

Why the Copilot read-only allowlist names `skill`:
Copilot drops unrecognised tool names silently, and its docs list no alias
for loading skills. A run logs the tool as `skill(...)`; with
`tools: [read, search, execute, web, agent, skill]` the onboarding agent
still loads its skill and has no file-creation tool (smoke test, Copilot
CLI 1.0.105).

Why Copilot needs ~/dear-lucy trusted:
Skills are symlinked from ~/.copilot/skills into ~/dear-lucy, and Copilot
checks the resolved path. `--add-dir ~/.copilot/skills` did not allow
reading the reference files; `--add-dir ~/dear-lucy` did.

### Enforcement layer

Why hooks + Makefile, not just AGENTS.md:
Human approvals and interrupts, how production agents remain
controllable during risky or long-horizon actions.

Awesome Context Engineering (2026)
https://github.com/Meirtz/Awesome-Context-Engineering

Building Effective Agents, Anthropic
https://www.anthropic.com/engineering/building-effective-agents

Why blocking rules, not advisory rules:
Real incident: AI ran terraform apply manually without approval,
corrupting state and bypassing change management.
Advisory rules are ignored when AI optimises for task completion.

Source: real customer incident, documented in dear-lucy-core-principles/references/ground-rules.md

Why the hook scripts are files, not snippets in markdown:
The first version of `hooks/claude-hooks.md` documented an API that does
not exist. It read `$CLAUDE_TOOL_INPUT` (hooks receive JSON on stdin) and
returned exit 1 to block (PreToolUse blocks on exit 2). Every example was
a silent no-op: the grep never matched an unset variable, so the hook
exited 0 and the gate never fired. Nobody noticed because a snippet in a
markdown file is never executed.

Shell that enforces a rule is code. It lives in `hooks/*.sh`, it is
executable, and it is testable by piping a fake event into it. See the
testing section of hooks/claude-hooks.md.

Claude Code hooks reference
https://code.claude.com/docs/en/hooks

### AI assisted skills

Why procedural over declarative:
agentskills.io best practices
https://agentskills.io/skill-creation/best-practices

Why no subdirs:
Scripts, references and assets are optional.
agentskills.io specification
https://agentskills.io/specification

Why these rules:
All rules come from real incidents, not theory.
This is the unique IP of Lucy.
No external mapping needed, experience is the source.

---

## dear-lucy-core-governance

### Cloud Adoption Framework (CAF)
Primary anchor for governance decisions.
Five disciplines: Cost Management, Security Baseline,
Resource Consistency, Identity Baseline, Deployment Acceleration.

Microsoft Cloud Adoption Framework, Govern discipline
https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/govern/

CAF governance disciplines
https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/govern/build-cloud-governance-team

### Naming conventions
CAF naming conventions for Azure resources.
Your existing CLAUDE.md and customer work.
No single CAF link, derived from CAF patterns.

https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming

### Pipeline identity
Azure OIDC federation pattern.
Your existing CLAUDE.md.

https://learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation

Scaleway IAM application pattern.
Your own scw commands from customer work.

https://www.scaleway.com/en/docs/iam/

### Everything as code
CAF automation page.

https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/automation

### 4-eyes principle
CAF automation page.

https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/automation

### Azure Policy deny over modify
CAF automation page.

https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/automation

### Quick fixes in backlog
CAF automation page.

https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/automation

---

## dear-lucy-core-principles

### Why Clean Code + 12 Factor + domain specific
No single comprehensive coding principles framework exists
for platform engineering and AI assisted development.
Assembled from best available sources.

### Clean Code
Robert C. Martin, book
https://www.oreilly.com/library/view/clean-code-a/9780136083238/

SOLID, DRY, KISS, YAGNI - well established, no single canonical URL

SOLID principles, Robert C. Martin
https://en.wikipedia.org/wiki/SOLID

The Pragmatic Programmer, Hunt and Thomas
https://pragprog.com/titles/tpp20/the-pragmatic-programmer-20th-anniversary-edition/

DRY, Hunt and Thomas, 1999
KISS, Kelly Johnson, 1960s
YAGNI, Ron Jeffries, XP practice

### 12 Factor App
Heroku, 2011
https://12factor.net
We extend it, but this is the base.

### IaC principles
OpenGitOps principles, CNCF
https://opengitops.dev
Declarative, versioned, pulled, continuous.

Infrastructure as Code, Kief Morris
https://www.oreilly.com/library/view/infrastructure-as-code/9781098114664/

Immutable infrastructure principle
https://www.hashicorp.com/resources/what-is-mutable-vs-immutable-infrastructure

Least privilege principle, NIST
https://csrc.nist.gov/glossary/term/least_privilege

### Security
OWASP Application Security Verification Standard
https://owasp.org/www-project-application-security-verification-standard/

OWASP Top 10
https://owasp.org/www-project-top-ten/

Zero Trust Architecture, NIST SP 800-207
https://csrc.nist.gov/publications/detail/sp/800-207/final

Shift left security principle
https://www.devsecops.org

### Testing
Test pyramid, Mike Cohn
https://martinfowler.com/articles/practical-test-pyramid.html

Contract testing, Pact
https://docs.pact.io

Terraform native testing
https://developer.hashicorp.com/terraform/language/tests

Shift left testing
https://www.devsecops.org

### API design
REST architectural style, Roy Fielding dissertation
https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm
Or more practically: https://restfulapi.net

HTTP semantics, RFC 9110
https://www.rfc-editor.org/rfc/rfc9110

API design best practices, Microsoft
https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design

Semantic versioning
https://semver.org

### Version control

Commit frequently (small, atomic changes):
Enables fast feedback and reduces merge conflicts.

https://www.travis-ci.com/blog/explaining-trunk-based-development/
https://www.aviator.co/blog/managing-continuous-delivery-with-trunk-based-development/

Trunk-based development (or very short-lived branches):
One main branch (main). Branches live hours to 1-2 days max. Merge continuously.

https://trunkbaseddevelopment.com/
https://www.atlassian.com/continuous-delivery/continuous-integration/trunk-based-development
https://learn.microsoft.com/en-us/devops/develop/how-microsoft-develops-devops

Keep main always deployable:
Every commit passes CI. Production-ready at all times.

https://learn.microsoft.com/en-us/azure/architecture/microservices/ci-cd-kubernetes

Use pull requests for quality gates:
Code review + automated checks. Small PRs preferred.

https://learn.microsoft.com/en-us/azure/devops/repos/git/git-branching-guidance

Avoid long-lived branches (GitFlow is largely outdated):
Causes merge conflicts and slows delivery. Prefer continuous integration instead.

https://trunkbaseddevelopment.com/
https://www.atlassian.com/continuous-delivery/continuous-integration/trunk-based-development

Conventional Commits for structure and automation:
Standardized commit messages (feat:, fix:). Enables changelogs + semantic versioning.

https://www.conventionalcommits.org/en/v1.0.0/

Semantic Versioning
https://semver.org

One-line summary:
Modern Git best practice = trunk-based development + small frequent commits + PRs + automated CI/CD + conventional commit messages.

### GitOps
OpenGitOps, CNCF, four principles.
Declarative, versioned, pulled, continuous.

https://opengitops.dev

### Automation
Continuous Integration, Martin Fowler.
Automated builds, self-testing builds, everyone commits to mainline, fix broken builds immediately.

https://martinfowler.com/articles/continuousIntegration.html

12 Factor App, Factor V (build, release, run) and Factor X (dev/prod parity).

https://12factor.net

CAF automation page validates core Lucy principles:
everything as code, 4-eyes principle,
policy-driven governance with deny not modify effects.

https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/considerations/automation

Validates:
- Rule 3: everything as code (ground rules in dear-lucy-core-principles)
- Rule 6: human in the loop (4-eyes principle)
- blocking rules over modify (linting/custom/ OPA policies)
- deny effects over modify effects (dear-lucy-core-governance Azure Policy rule)

### Linting and formatting
EditorConfig. Cross-editor formatting configuration.

https://editorconfig.org

PEP 8. Python style guide.

https://peps.python.org/pep-0008/

Google style guides. Multi-language style guides.

https://google.github.io/styleguide/

pre-commit. Git hook framework for linting.

https://pre-commit.com

### AI assisted
Own contribution. No existing framework codifies what good looks like
when AI writes the code. This is the gap Lucy fills.

Source: analysis of existing frameworks, March 2026

### Understanding before implementation

The human must understand each change before it is implemented.
Explain the problem, proposed change, how it works, and why; review
one change at a time and wait for the human's go-ahead. Passing tests
do not prove understanding. This extends Rule 6 in ground-rules.md
and its Human in the loop checklist in blocking-rules.md.

Reason: the human explicitly requires understanding, not unexplained
AI-generated code.

Decision: user request, September 10, 2026

### Never overengineer

Strengthen the existing Rule 10 rather than add a duplicate rule.
Use the simplest complete solution and reuse existing code and tooling.
New abstractions require a concrete need; simplicity must preserve
correctness, security and required checks. Include the rule in generated
agent checklists through the existing sync mechanism.

Decision: user request, September 10, 2026

Make simplicity and human ownership the default at the top of the agent
instructions: no gold-plating, unnecessary process or jargon. Explain any
necessary complexity before adding it. Strengthen Rule 10 and its generated
checklist rather than create another rule.

Principle: always reduce cognitive overload for the human so they can understand
and own the work. State it in the agent instructions and Rule 10, not only here.
Preserve core facts, relevant context, risks and uncertainty: simplify the
presentation, not the substance.

Decision: user request, October 16, 2026

Keep the always-loaded simplicity instructions in the generated Rule 10.
Remove the duplicate hand-written opening paragraph from AGENTS.md.

Decision: user request, November 1, 2026

### Evidence, scope, and interaction rules

Rule 4 defines sketch and exact modes and requires verified or inferred claim labels.
Rule 6 limits clarification to one round of up to three decision-changing questions.
Rule 10 limits implementation to requested scope and leaves extras as suggestions.
Rule 11 requires sources that establish verified claims.
The interaction reference defines concise answer shapes and points question policy to Rule 6.

Reason: vague summaries did not tell the agent how to handle uncertainty,
clarifying questions, scope, or answer length.

Decision: user request, November 1, 2026

### Framework maintainer skill

Move the dear-lucy maintenance and language-skill procedures from AGENTS.md
into an on-demand skill. Keep only a load pointer in AGENTS.md.
Add the skill to the AGENTS.md and README.md discovery tables.

Reason: these procedures apply only when changing dear-lucy itself.
Loading them in every project adds irrelevant instruction context.

Decision: user request, November 1, 2026

### Pseudonymize outbound queries

Rule 13 in ground-rules.md. Anything the agent sends to the internet
is a disclosure: queries carry generic technical terms only, never
personal or client context. Extends the "Searching the web?" stub in
the STOP preamble of ground-rules.md.

Reason: model endpoints may be self-hosted, so the remaining leak
surface is agent-initiated web requests whose query text is derived
from private conversation context.

Data minimization principle, EU GDPR Art. 5(1)(c)
https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679

Decision: Jacqueline, October 8, 2026

### anon: anonymizing chat and proxy

`anon/` replaces personal and customer values with reversible placeholders
(Microsoft Presidio) before a prompt reaches an LLM. `anon_chat.py` is a
Gradio chat, `anon_proxy.py` an OpenAI-compatible proxy for OpenCode.
Applies the data minimization behind Rule 13 to the model endpoint itself.

The proxy holds every request with text not sent before and shows the exact
outgoing text on the approval page. Approving only detected values would let
anything Presidio misses leave unseen. Text approved once passes silently,
because the client resends the full history every call.

Kept as an MVP: tests run by hand (anon/README.md), not in CI or
`make test`.

https://microsoft.github.io/presidio/

Decision: Jacqueline, November 6, 2026 (PR #1). Approve all new text:
November 7, 2026

### Agent attribution in commits

Commits contain no agent name or co-author trailer by default. Agent
attribution is added only when the human explicitly requests it.

Decision: Jacqueline, September 3, 2026

### Interactive editor

Use `vim` for interactive file editing. Never recommend `nano`.

Decision: Jacqueline, September 3, 2026

### Generated ground rule list in AGENTS.md

The hand-maintained summary of ground rules in AGENTS.md listed 8 of
13 rules: drift the DRY principle warns about. sync-agents.sh now
regenerates that list from the rule headings and opening paragraph of
ground-rules.md, same mechanism as GEMINI.md.

Decision: Jacqueline, October 8, 2026

Preserve the whole opening paragraph instead of only its first sentence.
Keep opening lists and lists introduced by a paragraph ending in a colon.
Join list items in their original order with semicolons.
Wrap each generated rule at 160 characters with indented continuation lines.
Allow at most three lines per rule.
If a paragraph exceeds that limit, fail with a request to shorten its source.
Leave the existing AGENTS.md unchanged on failure.
Do not silently truncate instructions.

Reason: first-sentence summaries omitted operational instructions.
The three-line limit keeps the always-loaded list brief without adding
a second owner for summaries.

Decision: user request, November 1, 2026

### User context in AGENTS.md

Add the human-supplied "About me" section to the hand-written part of AGENTS.md.
It describes the intended audience and working context.
It does not replace the canonical interaction or ground rules.

Decision: user request, November 1, 2026

### opencode as install target

opencode reads personal global instructions from
~/.config/opencode/AGENTS.md, so linking was impossible without
replacing the user's file. install.sh now manages a marker-delimited
block in it: created if missing, refreshed between markers, the rest
never touched. The block points to the skill and rule list, it does
not duplicate them. Skills are also linked into opencode's native global
directory, ~/.config/opencode/skills. OPENCODE_CONFIG_DIR relocates both
the instructions and skills together.

Source: https://opencode.ai/v2/docs/skills

Decision: Jacqueline, October 8, 2026

### Framework name

Write `dear-lucy` in lowercase. Never capitalize `dear`.

Decision: Jacqueline, September 3, 2026

### Consistency pass

An audit found reference files contradicting the ground rules they sit
under. Resolved in favour of the ground rules:
- Commit-gate recipes (automation.md, sdlc implementation.md, terraform
  makefile.md) no longer stage everything or push. Rule 6: push needs
  approval.
- Conventional commits are conditional on semver everywhere (Rule 8):
  version-control.md, qa-checklist.md, implementation.md, SKILL.md.
- QA tagging checks the CIA tag from governance, not env/owner/project.
- Production approvals: sdlc implementation.md said two, without a
  source. Governance owns the rule: at least one (4-eyes, CAF). A project
  AGENTS.md may require more.
- Dead links replaced (OWASP Python cheat sheet, Semgrep registry).
  lychee.toml skips hosts that refuse automated requests and accepts 429,
  so `make links` reports real breakage only.
- Governance naming checklist allows the project to drop env or region,
  matching blocking-rules.md.
- blocking-rules.md gains Rule 2 (latest versions), so the generated
  Gemini and Copilot files carry it.
- Reference examples use `rev: <latest>`; pinned versions live only in
  init.sh and pre-commit-examples.yaml.
- Orphaned references linked from their SKILL.md: terraform-guidelines.md,
  security-self-check.md, sdlc implementation.md. Dead pointer to
  kubernetes references/secrets.md removed; the patterns are inline.
- Push hook reads the branch of the pushed repository (session cwd plus
  any `git -C <dir>`), not only the session cwd. From a multi-repo
  workspace folder, `git -C child push` with the child on main was not
  denied and god mode would have allowed it. An unknown repository now
  asks, even in god mode. Covered by test_push_hook.

Decision: Jacqueline, October 30, 2026

### Autonomous agents under god mode

Wanted: agents that work without a pause per step. Rule 6 put a go-ahead
before every change and the paced agents stopped after every topic or gate.

Under `dear-lucy-god-mode` the human reviews twice instead: the
architecture package (all stages run, gate decisions recorded as
proposed, one approval) and the merge request (build, explain, verify,
commit, push of the feature branch without asking). Paced agents return
their full output when god mode is active or the delegation prompt says
so. The explanation Rule 6 asks for moves into the merge request.

Why opt-in and not the default: the hard blocks (push to main, terraform
apply, staged secrets) are Claude Code hooks. Copilot, opencode, Codex,
Gemini and Pi have none, so asking first is their only brake. Colleagues
keep the careful default; the person who types the command chooses speed.
God mode therefore does not apply outside Claude Code, and the generated
blocking rules for other runtimes are unchanged.

Decision: Jacqueline, October 30, 2026

---

## dear-lucy-core-sdlc

### Microsoft Security Development Lifecycle (SDL)
Primary anchor for SDLC practices.

https://www.microsoft.com/en-us/securityengineering/sdl/practices

### Verification / DevSecOps

NIST Secure Software Development Framework (SSDF)
Primary framework for secure software development practices.
Maps security activities to development lifecycle phases.

https://csrc.nist.gov/projects/ssdf

OWASP DevSecOps Guidelines
Practical implementation guidance for security in CI/CD.

https://owasp.org/www-project-devsecops-guideline/

### CVSS severity thresholds

CVSS >= 7.0 blocks merge/deployment.
This threshold is industry standard, anchored by PCI DSS requirements.

PCI DSS v4.0, Requirement 6.3.3:
"Vulnerabilities are addressed in accordance with risk ranking."
High/Critical (CVSS >= 7.0) must be fixed before deployment.

https://docs-prv.pcisecuritystandards.org/PCI%20DSS/Standard/PCI-DSS-v4_0.pdf

CVSS v3.1 specification
Defines severity ratings: Critical (9.0+), High (7.0-8.9), Medium (4.0-6.9), Low (0.1-3.9).

https://www.first.org/cvss/v3.1/specification-document

### Vulnerability databases

NVD (National Vulnerability Database)
NIST-maintained, authoritative CVE source with CVSS scores.

https://nvd.nist.gov

GitHub Advisory Database
GitHub-curated, feeds into npm audit, Dependabot.

https://github.com/advisories

OSV (Open Source Vulnerabilities)
Google-maintained, aggregates multiple sources.

https://osv.dev

CISA KEV (Known Exploited Vulnerabilities)
Actively exploited vulnerabilities. Highest priority.

https://www.cisa.gov/known-exploited-vulnerabilities-catalog

EPSS (Exploit Prediction Scoring System)
Probability that a vulnerability will be exploited.
Use with CVSS for prioritization.

https://www.first.org/epss

### Tool selection

SAST: SonarQube for quality + security.
Market leader, comprehensive rule set.

https://www.sonarsource.com/products/sonarqube/

Semgrep for security-focused rules.
Fast, customizable, good CI integration.

https://semgrep.dev

SCA: Snyk for enterprise, Dependabot/Renovate for auto-updates.

https://snyk.io
https://docs.github.com/en/code-security/dependabot
https://docs.renovatebot.com

IaC: Checkov for comprehensive coverage.
Supports Terraform, Kubernetes, CloudFormation, etc.

https://www.checkov.io

tfsec for Terraform-specific deep checks.

https://aquasecurity.github.io/tfsec

Containers: Trivy for multi-purpose scanning.
Fast, accurate, scans images + filesystems + IaC.

https://trivy.dev

Secrets: gitleaks for pre-commit and CI.

https://gitleaks.io

### Quality gates

SonarQube quality gate concept.
Blocking conditions based on new code metrics.

https://docs.sonarsource.com/sonarqube/latest/user-guide/quality-gates/

### SBOM requirements

SBOM (Software Bill of Materials) increasingly required.
Lists all dependencies for traceability and compliance.

NTIA SBOM minimum elements

https://www.ntia.gov/report/2021/minimum-elements-software-bill-materials-sbom

EU Cyber Resilience Act (CRA)
Requires SBOM for products sold in EU.

https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act

SPDX format (ISO/IEC 5962:2021)

https://spdx.dev

CycloneDX format (OWASP)

https://cyclonedx.org

---

## dear-lucy-core-qa

### Azure Well-Architected Framework
Eight pillars applied as quality gates for significant changes.
Extended with Team Topology and Developer Experience.

https://learn.microsoft.com/en-us/azure/well-architected/

---

## dear-lucy-project-onboarding

### Why a separate skill

This is a local repository design decision. Project onboarding explains an
existing system from repository evidence. `dear-lucy-architecture` develops a
target architecture and explicitly excludes existing implementation
assessment. `dear-lucy-core-qa` audits quality against standards.
`dear-lucy-explain` reconstructs decisions and remains opt-in. Keeping
onboarding separate avoids expanding those skills beyond their stated purpose.

### Why the workflow is read-only and incremental

The read-only boundary comes directly from the onboarding use case: establish
understanding without changing the system or creating evidence through the act
of investigating it. The first response is restricted to a short project
overview, followed by one user-selected topic at a time. This applies the
human-in-the-loop and interaction rules while limiting unsupported detail
before the architecture is understood.

### Why three evidence labels

Verified, inferred and unknown are sufficient for this task. Verified claims
have direct repository or Git evidence. Inferred claims are interpretations
supported but not proved by that evidence. Unknowns remain visible instead of
being filled from naming patterns or general platform knowledge. This applies
ground rules 1, 4, 7 and 12 to repository discovery.

### Why lineage has a higher proof threshold

Similar directory structures can come from templates, copied examples or
independent use of the same tools. The skill therefore verifies lineage only
from attribution, Git history or exact generator and dependency metadata.
Structural similarity identifies a candidate, never a named upstream or
version. Divergence is measurable only when a reproducible comparison base is
available.

### Why runtime state remains unknown

Checked-in deployment code proves that an implementation path exists. It does
not prove that a pipeline ran, infrastructure was provisioned or a workload is
healthy. The skill separates implemented, deployable from code, incomplete and
unknown at runtime so repository analysis does not become an unsupported
operational claim.

---

## dear-lucy-architecture

### Evidence contract

The architecture skill uses source IDs A1-A11 and local convention IDs L1-L5.
Each ID identifies what supports a recommendation, not merely a bibliography
entry. Three categories must remain distinct:

- Source-backed guidance: the inspected source supports the stated claim.
- Adaptation: Lucy combines or extends guidance; the extension is identified.
- Lucy convention: a repository design choice with an explicit rationale.

A citation is not experimental proof. Normative requirements, vendor
recommendations, research methods and local decisions have different
authority. No claim of ISO or TOGAF conformance, or empirical validation of
Lucy's workflow, is made here.

For customer work, add the customer's policy or requirement identifier,
revision, section and accountable owner. Link technical feasibility claims
to actual experiment results. Do not infer customer obligations from a
generic framework or treat a desired product as evidence of a business need.

### L1: Why a seven-stage workflow

Adaptation and local design choice. The stages make discovery, framing,
options and validation explicit before implementation. A6 supports
requirements before technology; A7, A10 and A11 support decision records,
design descriptions and validation. A8 supports early quality scenarios.
None of these sources prescribes Lucy's exact seven stages.

The charter, registers, field lists, candidate concern areas, transition
states and gate wording are working templates. Their exact form and the
six-field scenario format are not claimed as externally verified mandates.
They are assumptions about a useful minimum structure, to be validated in
real engagements and tailored with the human.

Approval at each gate applies
`dear-lucy-core-principles/references/ground-rules.md`, Rule 6, and the phase
gates in `dear-lucy-core-sdlc/SKILL.md`. It is a Lucy requirement, not an ISO,
TOGAF or Microsoft requirement. Reopening a decision is expected when new
evidence changes its basis; A6, A10 and A11 describe iterative work.

The capability-before-product boundary prevents solution bias. Capture
mandated products during discovery as constraints with an identified
authority; evaluate any remaining choices honestly rather than inventing
alternatives that cannot be selected.

### L2: Why claim-level evidence

Local evidence convention, applying ground rules 1, 4, 7, 11 and 12 in
`dear-lucy-core-principles/references/ground-rules.md`.
Every substantive recommendation must trace to inspected guidance, customer
evidence or a labelled local decision. Facts, constraints, assumptions,
risks, options and decisions are Lucy's working taxonomy; A6 motivates
distinguishing requests and assumptions from actual requirements.

Use a source only for the claim it supports. Record its title, edition or
revision, section, URL, checked date and access limitations. An abstract or
overview does not establish a detailed clause. If support is unavailable,
mark the claim unverified, qualify it or remove it.

Applicable law, customer obligations and decision authority must be
established, not invented. Customer policy does not override law or Lucy's
blocking rules. Report conflicts for human resolution. Generic framework
recommendations cannot authorize an exception.

### L3: Why a stack rather than one framework

Adaptation and local selection preference. A7 explicitly recommends combining
WAF with other established frameworks, including TOGAF. A1 concerns
architecture descriptions rather than architecting processes; A2 describes a
tailorable enterprise architecture method; A3 concerns Azure adoption; A4
concerns Azure foundations; A5 concerns Azure workload quality.

These differing scopes support using complementary guidance. The specific
ISO/TOGAF/CAF/landing-zone/WAF combination is Lucy's synthesis. It is not a
published multi-cloud standard, an execution order or a statement that one
framework is subordinate to another.

Microsoft-first reflects the intended consulting workflow, not proof that
Microsoft guidance is universally superior. Applying CAF, landing-zone or
WAF questions outside Azure is an explicit adaptation. Provider-neutral
capability contracts and multi-cloud concerns such as portability and
sovereignty require customer evidence and provider-specific verification.
Do not rename Azure guidance as an official multi-cloud framework.

### L4: Why a facilitation routine

Local design choice, informed by A6's listening, probing and clarification.
Capture a concern, classify it, assign an owner and schedule its resolution
so that valid concerns are not dismissed or all solved in the same meeting.
The exact seven-step routine is a proposed practice, not an externally
validated method. Assess its usefulness during engagements.

### L5: Why a separate skill

Local repository design choice. `dear-lucy-core-sdlc/SKILL.md` defines phase
gates but not an architecture-development method.
`dear-lucy-core-qa/SKILL.md` owns quality assessment.
`dear-lucy-explain/SKILL.md` reconstructs decisions from existing code and
remains deliberately invoked. Specialist skills retain implementation rules.
Architecture development coordinates these responsibilities without copying
their guidance. These boundaries are repository conventions, not external
standards.

### Source scope and limitations

All sources below were inspected on 2026-09-24. Microsoft Learn pages are
living documentation; the dates below are their displayed `ms.date` values,
not immutable editions.

- **A1. ISO/IEC/IEEE 42010:2022**, public abstract. Supports the scope of
  architecture descriptions, viewpoints and model kinds. Explicitly excludes
  architecting processes, methods and tools. The full standard was not
  inspected; do not claim clause-level compliance or an ISO-prescribed list
  of stakeholder-register fields or viewpoints.
- **A2. The TOGAF Standard**, public overview, section "The TOGAF Standard,
  10th Edition". Supports a configurable enterprise architecture methodology.
  The linked edition page required sign-in during verification. No detailed
  ADM phase or deliverable requirements were verified from it, and it does
  not substantiate Lucy's seven-stage sequence.
- **A3. Cloud Adoption Framework for Azure**, Microsoft Learn, 2026-08-26.
  Sections "How the Cloud Adoption Framework works" and "Who the Cloud
  Adoption Framework is for" support the seven adoption phases and coverage
  of strategy, operating models, governance, security and investments.
  Scope is Azure, not a provider-neutral multi-cloud standard.
- **A4. What is an Azure landing zone?**, Microsoft Learn, 2025-07-24.
  Introduction and "Azure landing zone architecture" distinguish platform
  and application landing zones and require organizational requirements
  before foundation design. A common cross-cloud capability contract is
  Lucy's adaptation, not a requirement stated by this source.
- **A5. How to Use the Azure Well-Architected Framework Documentation**,
  Microsoft Learn, 2026-03-31. Introduction, "Audience", "Goals" and
  "Building blocks of the framework" support the five pillars, trade-offs,
  iterative quality assessment and Azure workload scope. Portfolio-level
  centralized controls are referred to CAF. It does not certify multi-cloud
  designs or define Lucy's additional concern areas.
- **A6. Align technical strategy with business requirements**, Microsoft
  Learn, 2025-12-02. "Listen", "Probe", "Clarify", "Evaluate", "Recommend"
  and "Expected outcome" support separating requests from requirements,
  identifying constraints, measurable outcomes, scope and trade-offs before
  technology selection. It provides a five-step discovery method, not
  Lucy's seven-stage lifecycle.
- **A7. Solution Architect's Responsibilities and Guiding Principles**,
  Microsoft Learn, 2025-12-04. "Architect's responsibilities" supports ADRs
  with rejected options, design artifacts and validation of critical
  assumptions. "Have a decision-making framework" supports weighing
  trade-offs and using evidence. "Be methodical in your design approach"
  explicitly supports combining WAF and other frameworks such as TOGAF.
  It does not prescribe our particular stack or approval gates.
- **A8. Quality Attribute Workshops (QAWs), Third Edition**, Carnegie Mellon
  Software Engineering Institute, public abstract. Supports engaging
  stakeholders early to discover quality attributes and produce prioritized,
  refined scenarios before architecture exists. Only the abstract was
  inspected; detailed report procedures and the exact six-field template
  are not verified by this citation.
- **A9. Markdown Architectural Decision Records**, MADR project, living
  documentation. Introduction, "Overview" and example support recording a
  significant decision, its context, considered options, outcome and
  rationale. No numbered template release is prescribed by this skill.
- **A10. Develop an architecture design specification**, Microsoft Learn,
  2024-07-25. Introduction, "Technical specification", "Disaster recovery
  (DR) plans", "Security and compliance documentation" and "Consistency"
  support iterative design, alternatives, data contracts, rollout and
  rollback, tests, monitoring, recovery and approval metadata. These are
  workload-design recommendations, not a full enterprise transition method.
- **A11. Architect Collaboration With Workload Teams**, Microsoft Learn,
  2026-04-15. "Continuous collaboration tasks" supports iterative sequencing
  and feedback; "Use a proof of concept (POC)" supports feasibility checks
  and explicitly warns against treating POC code as production-ready. The
  hypothesis, threshold and evidence register is Lucy's adaptation.

### Sources

| ID  | Claim supported                         | Authority and URL                                                                                                               | Checked    |
|-----|-----------------------------------------|---------------------------------------------------------------------------------------------------------------------------------|------------|
| A1  | Description scope, not a process        | ISO: https://www.iso.org/standard/74393.html                                                                                     | 2026-09-24 |
| A2  | Tailorable architecture methodology    | The Open Group: https://www.opengroup.org/togaf                                                                                  | 2026-09-24 |
| A3  | Azure adoption phases and roles        | Microsoft: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/overview                                             | 2026-09-24 |
| A4  | Azure landing-zone responsibilities    | Microsoft: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/                                   | 2026-09-24 |
| A5  | Azure workload pillars and trade-offs  | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/what-is-well-architected-framework                             | 2026-09-24 |
| A6  | Requirements before technology         | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-business-requirements                    | 2026-09-24 |
| A7  | Decisions, validation, framework use   | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/fundamentals                                    | 2026-09-24 |
| A8  | Early stakeholder quality scenarios   | SEI: https://www.sei.cmu.edu/library/quality-attribute-workshops-qaws-third-edition/                                              | 2026-09-24 |
| A9  | Recording decisions and rationale     | MADR: https://adr.github.io/madr/                                                                                               | 2026-09-24 |
| A10 | Design specification and operations   | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-design-specification               | 2026-09-24 |
| A11 | Iterative delivery and POC limitations | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/collaboration                                   | 2026-09-24 |

---

## dear-lucy-explain

### Why the output is an ADR, not a report
A report is read once and ages out of date. An ADR attaches the why
to the decision, is greppable and survives the changeset. Matches
arc42 section 9, architecture decisions.

### Why the decision is the unit of work
Vibe coded output is understood decision by decision, not file by
file. Six fixed fields per decision keep the pass comparable across
seven stacks.

### Why five evidence labels instead of sourced or inferred
A binary forces a reason to exist for every decision, so one is always
produced. `none found` makes the unjustifiable decisions visible, and
they are the ones carrying risk. Rule 4 and Rule 12 applied to claims
about the past rather than claims about the present.

### Why viewpoint and stack are separate axes
Stack is technology. Technology is one viewpoint among four, not the
container for flow, operations and security. Sorting the per stack
questions by viewpoint removed the overlap where security appeared
both in the stack list and in a separate findings section.

### Why perspectives were considered and dropped
Rozanski and Woods split viewpoints from cross cutting perspectives.
That split serves an architecture description of a whole system. This
skill describes a changeset, so the perspective axis added structure
without adding answers. Dropped under Rule 10.

### Why parameters belong to the flow viewpoint
Flow covers movement. Control moves through the code and values move
through the code. A parameter crosses tool boundaries and is renamed
at each hop, so no single file shows its chain. Tracing follows the
flow, not the name.

### Why the code graph is discovery and not proof
codebase-memory-mcp recognises the file types of all seven stacks,
verified against the installed binary on 2026-09-02: .py, .cs, .sh,
.tf, .yaml and .yml among them. Extraction depth per language is not
verified, and a recognised file is not a resolved call graph. The
graph lists candidates, reading confirms them, per Rule 7. The skill
works without the server.

### Why the comprehension check is gated
An ungated grill tests a baseline the human deliberately skipped by
generating the code fast, which makes the skill something to avoid.
It confirms only what the pass already explained.

### Why the skill is named explain
The human goal is not to understand a tool. The goal is for the agent
to explain generated code, its flow, decisions, risks and reading path.
The name `dear-lucy-explain` matches that action.

### Why deliberate invocation remains
The pass is expensive and reads a bounded set. It runs when asked, and
defaults to uncommitted changes against `HEAD` when no boundary is
given.

### Sources

| Claim                                   | Authority                                                              | Checked    |
|-----------------------------------------|------------------------------------------------------------------------|------------|
| Viewpoint and view definitions          | https://www.iso.org/standard/74393.html (ISO/IEC/IEEE 42010:2022)      | 2026-09-02 |
| Viewpoints versus cross cutting perspectives | https://www.viewpoints-and-perspectives.info/ (Rozanski and Woods, Software Systems Architecture) | 2026-09-02 |
| ADR concept and Nygard template         | https://adr.github.io/adr-templates/ (Architectural Decision Records)  | 2026-09-02 |
| MADR 4.0.0 sections                     | https://adr.github.io/madr/ (MADR 4.0.0, released 2024-09-17)          | 2026-09-02 |
| Configuration in the environment        | https://12factor.net/config (Factor III: Config)                       | 2026-09-02 |

---

## dear-lucy-questionnaire

Frames or re-frames an assignment as `usecase.md` in the repository root:
use case, audience and mode, out of scope, a runnable done when, fixed
decisions, open questions. Opt-in, builds nothing.

Reason, from the skill: the file is committed so workers in other worktrees
read it, and a checkpoint halfway catches work that drifted out of scope.
It overrides the ground rule 6 question limit while active.

Decision: Jacqueline, November 7, 2026

## dear-lucy-presentation

Slide decks for the "explaining to customers" part of the work. One markdown
file per deck, in Vomit or Marp, PDF first, editable .pptx only on request
through the anthropic-skills:pptx skill. Rules: one round of at most three
questions, outline approval before writing, speaker notes with
verified/inferred labels, dense slides split as "Title (1/3)", and every
slide rendered and looked at before the deck counts as done.

Why a skill, not an agent: deck writing runs inline and needs the user at
two points (outline, review). The framework rule is "Add an agent only when
a skill cannot handle the task inline", and an agent would own no standard.
An agent was drafted first and dropped on the user's request.

Why Vomit and Marp, never mixed: the user presents from Vomit, which is
private, so Marp is the default for others. Their note syntaxes collide:
Marp shows `???` notes as slide text, and Vomit hides `<!-- -->` notes.

Why no render script: Vomit has no export command. A headless Electron
script that loads Vomit's PDF export page works, but it depends on Vomit
internals and the user did not need it, so the visual check of Vomit decks
goes to the user. Vomit's PDF page ignores the `theme` front matter, so the
house style cannot reach Vomit PDFs.

Decision: Jacqueline, November 8, 2026

Why the house style is for .pptx only: the user wants it for PowerPoint
(and Keynote, which opens .pptx), not for markdown decks.

Decision: Jacqueline, November 8, 2026

Why the house style lives in the repo as values only: the style showcase
deck is personal, so `references/style.md` carries its colours, sizes and
layouts, and no file or personal path. Tables are not in the showcase; the
table style is inferred from the palette.

| Claim                                    | Source                                   | Checked    |
|------------------------------------------|------------------------------------------|------------|
| Marp CLI flags                           | `marp --help`, marp-cli 4.5.1            | 2026-11-08 |
| Marp needs `--no-stdin` without a TTY    | Hang, then marp's own message and rerun  | 2026-11-08 |
| Marp `--pptx` is image-only              | Unzipped output, 0 text runs             | 2026-11-08 |
| Vomit slide and notes markers            | vomit-vnext slideParser.js               | 2026-11-08 |
| Vomit PDF page ignores theme             | vomit-vnext pdf-export.html              | 2026-11-08 |
| pptx skill QA needs LibreOffice          | anthropic-skills:pptx SKILL.md           | 2026-11-08 |

Marp CLI
https://github.com/marp-team/marp-cli

Decision: Jacqueline, November 8, 2026

## languages

### Terraform
HashiCorp Terraform documentation.

https://developer.hashicorp.com/terraform/docs

Terraform best practices.

https://developer.hashicorp.com/terraform/cloud-docs/recommended-practices

### Kubernetes
Kubernetes documentation.

https://kubernetes.io/docs/

CNCF landscape.

https://landscape.cncf.io/

Interaction decision: assume operator fluency with kubectl. Explain what to
verify and prefer the simplest native command over filters, JSONPath, jq or
shell pipelines. Internal dear-lucy convention based on observed interaction
friction, 2026-09-25.

### Python

PEP 8 - Style Guide for Python Code
https://peps.python.org/pep-0008/

Real Python Best Practices
https://realpython.com/ref/best-practices/

OWASP Cheat Sheet Series (the Python-specific sheet was retired;
per-claim sheets are in dear-lucy-python/references/security.md)
https://cheatsheetseries.owasp.org/

Python Packaging User Guide
https://packaging.python.org/

Ruff - Fast Python linter
https://docs.astral.sh/ruff/

uv - Fast Python package installer
https://docs.astral.sh/uv/

Bandit - Security linter
https://bandit.readthedocs.io/

### TypeScript

TypeScript documentation.
https://www.typescriptlang.org/docs/

TypeScript strict mode.
https://www.typescriptlang.org/tsconfig/strict

typescript-eslint setup and recommended configs.
https://typescript-eslint.io/getting-started/
https://typescript-eslint.io/users/configs/

Backstage documentation.
https://backstage.io/docs/

Backstage Software Catalog model extension.
https://backstage.io/docs/features/software-catalog/extending-the-model/

OWASP Node.js Docker Cheat Sheet.
https://cheatsheetseries.owasp.org/cheatsheets/NodeJS_Docker_Cheat_Sheet.html

OWASP JavaScript Security Cheat Sheet.
https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html

### PHP

PSR-12 - PHP Coding Standard
https://www.php-fig.org/psr/psr-12/

PHP-CS-Fixer - Coding standards fixer
https://cs.symfony.com/

PHPStan - Static analysis
https://phpstan.org/

PHPUnit - Testing framework
https://phpunit.de/

OWASP PHP Security Cheat Sheet
https://cheatsheetseries.owasp.org/cheatsheets/PHP_Configuration_Cheat_Sheet.html

### Bicep

Bicep documentation.
https://learn.microsoft.com/azure/azure-resource-manager/bicep/

Bicep linter and rules.
https://learn.microsoft.com/azure/azure-resource-manager/bicep/linter

Bicep best practices.
https://learn.microsoft.com/azure/azure-resource-manager/bicep/best-practices

Parameters files (.bicepparam).
https://learn.microsoft.com/azure/azure-resource-manager/bicep/parameter-files

Azure Verified Modules (Bicep).
https://azure.github.io/Azure-Verified-Modules/

PSRule for Azure.
https://azure.github.io/PSRule.Rules.Azure/

Added 2026 so the dear-lucy-coder-agent can cite a Bicep standard. Bicep and
Terraform share dear-lucy-core-governance for naming and CIA tags.

### Bash

ShellCheck - shell static analysis
https://www.shellcheck.net/

BashPitfalls - common mistakes
https://mywiki.wooledge.org/BashPitfalls

GNU Bash manual - set builtin
https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html

OWASP OS Command Injection Defense Cheat Sheet
https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html

Azure CLI query and tsv output
https://learn.microsoft.com/en-us/cli/azure/use-azure-cli-successfully-query

Azure CLI sign-in with managed identity
https://learn.microsoft.com/en-us/cli/azure/authenticate-azure-cli-managed-identity

Added 2026-11 so the dear-lucy-coder-agent can cite a Bash standard.

### Planned languages

| Language | Focus | Key sources |
|----------|-------|-------------|
| github-actions | Secrets, OIDC, reusable workflows | https://docs.github.com/en/actions/security-guides |
| azure-pipelines | Templates, environments, service connections | https://learn.microsoft.com/en-us/azure/devops/pipelines |
| go | Error handling, modules, golangci-lint | https://go.dev/doc/effective_go, https://golangci-lint.run |

Status: not yet implemented.

---

## Assumptions (not yet validated by research)

Lucy prefix on skill folders (dear-lucy-*):
Ensures skills are grouped together in alphabetical listings.
Provides clear namespace for the framework.

Multiple AGENTS.md at project and subfolder level:
Assumption: more specific context loads less irrelevant content.
Status: directionally supported, not directly proven.
Partial support: arxiv 2602.11988, HackerNews AGENTS.md thread.

https://news.ycombinator.com/item?id=44957443
