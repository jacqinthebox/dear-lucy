---
name: dear-lucy-init
description: >-
  Set up a git repository for Lucy: local ignores, pre-commit hooks and a
  `make check` gate. Run only when the user types /dear-lucy-init.
disable-model-invocation: true
---

# Init a repository

Set up local checks in the repository in the current directory: the
pre-commit hook and the Makefile `check` target. Do not write pipeline
files. Follow AGENTS.md for shared rules.

Inspect first, then list the plan and wait for approval. Change nothing
before the user approves. Do not commit. Do not run commands against a
cloud or cluster.

The commit gate is described in dear-lucy-core-sdlc
`references/implementation.md`, section "Commit gate". Hook choices per
stack are in dear-lucy-engineering `references/linting.md`.

## Inspect

Read only. Change nothing in this phase.

1. Run `git rev-parse --is-inside-work-tree`. Not every folder is a git
   repository. If this one is not, stop and say so. Do not run `git init`
   unless the user asks.
2. Check that `~/.claude/CLAUDE.md` resolves to the dear-lucy `AGENTS.md`.
   If it does not, tell the user to run `install.sh` in the dear-lucy
   checkout. Do not add a Lucy pointer to the repository.
3. Detect the stack from the files, such as `*.tf`, `*.bicep`,
   `pyproject.toml`, `package.json`, `*.sh` and Kubernetes YAML.
4. Note what exists: the ignore lines in the exclude file, the
   `.pre-commit-config.yaml`, the Makefile and its `check` and `test`
   targets, and an installed `.git/hooks/pre-commit`.
5. Check that each local tool the hooks need runs, such as `terraform`
   and `tflint`. Run its version command. List missing or broken tools in
   the plan.

## Plan and approval

List each step below as "will do" or "skip, already present", with the
files it touches. Name the stack. Then ask for approval and wait. Do
only the steps the user approves.

## 1. Local ignores

Write ignore rules to the file that `git rev-parse --git-path info/exclude`
returns. Git never commits it, so the repository shows no trace of Lucy.
Add only lines that are missing, under the comment
`# local tooling managed by dear-lucy`.

- AI tooling: `.claude/`, `.agents/`, `.copilot/`, `.codex/`, `.pi/`,
  `local-docs/`
- IDE: `.idea/`, `*.iml`, `.vscode/`
- macOS: `.DS_Store`, `._*`

Leave `.gitignore` unchanged.

## 2. pre-commit config

- Config present: leave it, and report what it runs.
- No config: write `.pre-commit-config.yaml` with the base hooks, gitleaks
  and the hooks for the stack, from "Hook repos per stack" in
  `linting.md`.
- Prefer hooks that build their own environment, such as
  `language: python` or `golang`. Use a hook that calls a local tool only
  when no such hook exists.
- Pin each repo to its latest release. Find it with
  `git ls-remote --tags --refs --sort=-v:refname <repo url>`. Take the
  first tag that is not a pre-release, such as `-rc` or `-beta`.

## 3. Makefile check target

- No Makefile: create one with a `check` target.
- Makefile without `check`: add the target.
- Makefile with `check`: leave it.

The `check` target runs `pre-commit run --all-files`. If the Makefile has
a `test` target, `check` runs `$(MAKE) test` after it. Recipe lines start
with a tab.

## 4. Install and prove

1. Run `pre-commit install`.
2. Run `make check` once. Do not hide a failure.

## Report

Report in four groups:

- Set up: what you set up, and what you left unchanged.
- Auto-fixed: files that hooks changed. Leave them uncommitted for review.
- Findings in the code: failures the code causes. Offer fixes as a
  separate step.
- Broken local tools: failures a missing or broken tool causes, with the
  fix.

Say that nothing is committed. Each new clone needs its own
`pre-commit install`.
