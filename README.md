
# dear-lucy, an AI Coworker

This repository is made by humans, for humans.
Lucy is our AI colleague. The name is inspired by [Dear ImGui](https://github.com/ocornut/imgui).

## Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Migrating from Cowie](#migrating-from-cowie)
- [Supported agents](#supported-agents)
- [Usage](#usage)
- [Claude Code hooks](#claude-code-hooks-optional)
- [Skills](#skills)
- [Uninstall](#uninstall)

## Prerequisites

Install these tools before using dear-lucy:

| Tool       | Purpose             | Install                                                                              |
|------------|---------------------|--------------------------------------------------------------------------------------|
| pre-commit | Git hooks framework | `pip install pre-commit` or `brew install pre-commit`                                |
| gitleaks   | Secrets detection   | `brew install gitleaks` or [releases](https://github.com/gitleaks/gitleaks/releases) |

Optional but recommended:

| Tool    | Purpose                       | Install               |
|---------|-------------------------------|-----------------------|
| checkov | IaC scanning                  | `pip install checkov` |
| trivy   | Container/dependency scanning | `brew install trivy`  |
| semgrep | Security-focused SAST         | `pip install semgrep` |
| lychee  | Markdown link check, `make links` | `brew install lychee` |
| jq      | Required by the Claude Code hook scripts | `brew install jq` |
| terraform-docs | Terraform stack pre-commit hook `terraform_docs` | `brew install terraform-docs` |
| tflint  | Terraform stack pre-commit hook `terraform_tflint` | `brew install tflint` |

## Installation

1. Clone to your home folder:
```bash
cd ~
git clone git@github.com:jacqinthebox/dear-lucy.git
cd dear-lucy && ./install.sh
```

2. Initialize a project:
```bash
cd your-project
~/dear-lucy/init.sh
```

The init script will:
- Create or update `AGENTS.md` and `CLAUDE.md` without replacing project instructions.
  A file the repository already tracks is left unchanged, so the Lucy reference
  never reaches a commit; the global install loads Lucy anyway.
  `CLAUDE.md` gets an `@` import, which Claude Code expands into context;
  because it points outside the project, Claude Code asks once per project
  to approve it
- Add local AI files, `local-docs/`, JetBrains (`.idea/`, `*.iml`) and macOS
  patterns to `.git/info/exclude`, not `.gitignore`. The exclude file is never
  committed, so the repository shows no sign of Lucy
- Create .pre-commit-config.yaml (asks which stack)
- Install pre-commit hooks

Inside a Git repository, setup writes to the repository root, even when launched
from a subdirectory. Git working trees with a `.git` file are supported.
In a non-Git directory, such as a folder containing multiple repositories,
the script creates both instruction files in that folder and skips repository
configuration. It does not initialize Git or modify child repositories.

Execute the script as shown above. When sourced from Bash, setup runs in a
subshell so it does not change the caller's working directory or shell options.
Failures return a nonzero status; the caller's own error-handling options still
apply. Failed commands and missing or invalid stack selections stop setup
without reporting success.

Lucy uses `local-docs/` for disposable agent-generated notes and reports.
Required project documentation remains in the project's normal documentation
location. Files already tracked by Git are reported. At a terminal, the script
offers to untrack them with `git rm --cached` (default No); the files stay on
disk and nothing is committed, so review and commit the removal yourself.
Without a terminal, it only reports them. An untracked `AGENTS.md` or
`CLAUDE.md` gets the Lucy reference on the next run.

## Migrating from Cowie

Cowie was renamed to Lucy. Every skill prefix changed from `cowie-` to
`dear-lucy-`. On each machine:

1. Clone or pull this repo to `~/dear-lucy`
2. Run `./install.sh`. It deletes the `cowie-*` symlinks and creates
   fresh `dear-lucy-*` ones in `~/.claude/skills` and `~/.copilot/skills`
3. In every project, update `CLAUDE.md` and `AGENTS.md`:
   `~/dear-cowie/AGENTS.md` becomes `~/dear-lucy/AGENTS.md`, and every
   `cowie-*` skill name becomes `dear-lucy-*`
4. Remove `~/dear-cowie`

If the hook scripts are installed, they are symlinked from
`~/dear-cowie/hooks` and keep working until that directory is removed.
Re-link them from `~/dear-lucy/hooks`, see `hooks/claude-hooks.md`.

### Migrating another Mac

After the dear-lucy changes are pushed, set up each other machine:

```bash
cd ~
git clone git@github.com:jacqinthebox/dear-lucy.git
cd dear-lucy
./install.sh
```

Then update each project to point at dear-lucy:

```markdown
See ~/dear-lucy/AGENTS.md
```

Find old project references before removing them:

```bash
grep -RIn 'dear-cowie\|cowie-\|lucy-' CLAUDE.md AGENTS.md GEMINI.md .github 2>/dev/null
```

Replace old skill names such as `lucy-understand` or
`dear-lucy-understand` with the new `dear-lucy-explain` name:

```text
dear-lucy-explain
```

If Pi uses a global AGENTS.md symlink, update it:

```bash
ln -sfn ~/dear-lucy/AGENTS.md ~/.pi/agent/AGENTS.md
```

If Claude Code has startup hooks in `~/.claude/settings.json`, update old
paths from `~/dear-cowie/...` or `~/dear-lucy/lucy-core-principles/...`
to `~/dear-lucy/dear-lucy-core-principles/...`.

Restart Copilot CLI or run `/restart` so it rediscovers the renamed
skills.

## Supported agents

dear-lucy skills follow the Agent Skills standard (a directory with a
`SKILL.md`, YAML frontmatter with `name` and `description`, references
loaded on demand). Any agent that implements the standard can load them.
Skills are symlinked, not copied: edit once in this repo, every agent
picks up the change.

| Agent              | Installed skills          | Instruction setup                          |
|--------------------|---------------------------|--------------------------------------------|
| Claude Code        | `~/.claude/skills`         | Project `CLAUDE.md`                         |
| GitHub Copilot CLI | `~/.copilot/skills`        | `~/.copilot/copilot-instructions.md`        |
| Pi (pi.dev)        | `~/.agents/skills`         | `~/.pi/agent/AGENTS.md`                     |
| Codex             | `~/.agents/skills`         | `~/.codex/AGENTS.md`                        |
| OpenCode          | `~/.config/opencode/skills` | `~/.config/opencode/AGENTS.md`               |

### Global installation

`./install.sh` symlinks skills into the directories above. Pi and Codex share
one skill directory. OpenCode uses its native global skill directory. The
existing `~/.copilot/skills` integration for Microsoft Scout is retained.

For Pi, Copilot CLI and Codex, the installer also links global instructions
directly to Lucy's `AGENTS.md`. `COPILOT_HOME` and `CODEX_HOME`, when set,
override their default profile directories. Codex skills still go into
`~/.agents/skills`.

Existing files, directories and conflicting symlinks are preserved with a
warning. Already-correct links are left unchanged. If an instruction destination
is occupied, global Lucy instructions are not installed there; merge them
manually after reviewing your existing instructions. A non-empty
`AGENTS.override.md` takes precedence in Pi and Codex; the installer warns
without changing it.

Global instructions provide shared guidance across repositories. Per-repository
initialization still adds project instruction references and Git hook setup.
Do not rely on a parent workspace's instruction file being discovered by every
agent when starting inside a child repository.

### Custom agents

`./install.sh` also links the dear-lucy agents (`dear-lucy-*-agent`) into
Claude Code, OpenCode and Copilot CLI. Each runtime gets its own generated
file from `agents/source/`, because the three read different frontmatter.

| Agent              | Installed agents             | Start as session agent (paced)         | Delegate as subagent          |
|--------------------|------------------------------|----------------------------------------|-------------------------------|
| Claude Code        | `~/.claude/agents`           | `claude --agent <name>`                | "use <name> to ..."           |
| OpenCode           | `~/.config/opencode/agents`  | Tab, or `opencode run --agent <name>`  | `@<name>`                     |
| GitHub Copilot CLI | `~/.copilot/agents`          | `/agent`, or `copilot --agent <name>`  | "use <name> to ..."           |

Onboarding, architecture and QA are paced: they stop after each topic and
wait for you, so start them as the session agent. Started as a subagent,
they cannot wait for you between topics. Coder, terraform-build and
azure-diagram take one task and return one result, so delegate them.

Onboarding and QA are read-only: Claude Code removes Edit and Write,
OpenCode denies edits and asks before shell commands, and Copilot CLI limits
them to read, search, execute, web, agent and skill tools. Shell access
remains in all three, so read-only there still rests on the instructions.

Copilot CLI only offers paced agents through `/agent` or `--agent`; task
agents can also be delegated to. Copilot checks the resolved path of a
symlinked skill, so it asks before reading the skills' reference files in
`~/dear-lucy`. Trust that folder once by adding it to `trustedFolders` in
`~/.copilot/config.json`, or pass `--add-dir ~/dear-lucy` per session.

### Pi

No settings edit is needed for the shared `~/.agents/skills` installation.
If you previously added `~/.claude/skills` to Pi's `skills` settings array,
remove that Lucy-only entry to avoid discovering the same skills twice.
Keep it if it also supplies other skills you use.

Note: pi's YAML parser is stricter than Claude Code's. A single-line
`description:` containing a colon breaks it - use a `>-` block scalar
(all dear-lucy skills already do).

### What does not port

Enforcement is Claude Code only: hooks (`hooks/claude-hooks.md`) gate
terraform apply, git push and friends at the tool level. Other agents
get the rules as instructions, not as guardrails. The Makefile and
pre-commit gates are agent-agnostic and work everywhere.

## Usage

Ask:

```sh
# Let.s dear-lucy cite the base principles first
Show me your ground rules
# or
Show me your core principles
# then run a QA test
Run a QA test

# Or let it write a Terraform module

Create a Terraform module for Azure AI Foundry that:
- Deploys gpt-4o and gpt-4o-mini models
- Creates three roles: admin (full access), developer (deploy models), reader (inference only)
- Uses managed identity, not keys

Follow dear-lucy-terraform guidelines.
```

## Claude Code hooks (optional)

Add to `~/.claude/settings.json` for automatic rule loading at session start:

```json
{
  "hooks": {
    "SessionStart": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "cat ~/dear-lucy/dear-lucy-core-principles/references/ground-rules.md ~/dear-lucy/dear-lucy-way-of-working/references/interaction.md ~/dear-lucy/dear-lucy-way-of-working/references/writing-style.md"
      }]
    }]
  }
}
```

For the blocking gates, `hooks/` ships three tested scripts:

| Script                           | Denies                                        |
|----------------------------------|-----------------------------------------------|
| `block-terraform-apply.sh`       | terraform/tofu destroy; asks for apply        |
| `block-push-to-main.sh`          | git push touching main or master; asks for any other push outside god mode |
| `scan-staged-secrets.sh`         | git commit with staged secrets, via gitleaks  |

Install and wiring: `hooks/claude-hooks.md`. They need `jq` on PATH.

## Skills

| Skill                 | Purpose                          |
|-----------------------|----------------------------------|
| dear-lucy-way-of-working  | Interaction and writing style    |
| dear-lucy-core-principles | Ground rules for AI work         |
| dear-lucy-core-governance | Naming, tagging, change control  |
| dear-lucy-core-sdlc       | Phase-aware verification         |
| dear-lucy-core-qa         | Quality and architecture review  |
| dear-lucy-architecture    | Greenfield and target architecture method |
| dear-lucy-project-onboarding | Read-only onboarding to an existing project |
| dear-lucy-framework-development | Maintainer guidance for dear-lucy changes |
| dear-lucy-terraform       | Terraform patterns               |
| dear-lucy-bicep           | Azure Bicep security and style   |
| dear-lucy-kubernetes      | K8s, Flux, Helm patterns         |
| dear-lucy-python          | Python security and style        |
| dear-lucy-typescript      | TypeScript, React, Node.js and Backstage patterns |
| dear-lucy-php             | PHP security and style           |
| dear-lucy-bash            | Bash security and style          |
| dear-lucy-teaching        | Teaching mode, opt-in            |
| dear-lucy-yolo            | Autonomous batch mode, opt-in    |
| dear-lucy-god-mode         | Skips commit/push/apply approval, opt-in |
| dear-lucy-explain      | Reconstruct decisions as ADRs    |
| dear-lucy-repo-sync    | Safely pull repositories and summarize changes |
| dear-lucy-questionnaire | Frame or re-frame an assignment as `usecase.md`, opt-in |
| dear-lucy-presentation | Slide decks in Vomit or Marp, rendered to PDF |

See `AGENTS.md` for when to load each skill.

## Contributing

CI (`.github/workflows/ci.yml`) runs all pre-commit hooks on every push
and pull request.

Run `make test` for setup regression tests. They use temporary projects, an
isolated home directory and a stub for pre-commit installation; they do not
install agents or alter your personal configuration. The setup pre-commit hook
runs the same tests when the scripts or tests change.

The cross-agent rule files are generated, not written:

```
dear-lucy-core-principles/references/blocking-rules.md   source
  -> GEMINI.md
  -> .github/copilot-instructions.md
  -> .github/instructions/*.instructions.md

agents/source/*.md                                       source
  -> agents/claude/*.md
  -> agents/opencode/*.md
  -> agents/copilot/*.md
```

Edit the source, then run `make sync-agents`. A pre-commit hook runs
`make check-sync` and fails the commit if a generated file was edited
by hand.

## Uninstall

```bash
~/dear-lucy/install.sh --uninstall
```

This removes what `install.sh` created: skill, agent and global instruction
symlinks that point into this repository, and the marker-delimited block in
`${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}/AGENTS.md`. Personal content
outside the markers is kept; the file is deleted only if the installer created
it and nothing else remains. Other files and links are left unchanged, and
each removal is printed. Empty directories are kept.

`install.sh` does not install hooks, so remove them yourself if you added them.

Remove hook scripts:
```bash
rm ~/.claude/hooks/block-terraform-apply.sh \
   ~/.claude/hooks/block-push-to-main.sh \
   ~/.claude/hooks/scan-staged-secrets.sh
```

From each project, remove the Lucy references from `AGENTS.md` and `CLAUDE.md`,
not any project instructions you added. Remove the dear-lucy sections from
`.git/info/exclude` and the pre-commit configuration only if you no longer
need them.

Remove Lucy hooks from `~/.claude/settings.json` if added.

Remove the repo:
```bash
rm -rf ~/dear-lucy
```
