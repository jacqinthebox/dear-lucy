---
name: dear-lucy-framework-development
description: >-
  Maintainer guidance for changing dear-lucy itself or adding a language skill.
  Load only when working on the dear-lucy framework.
---

# Working on dear-lucy

Load `dear-lucy-core-principles` and `dear-lucy-core-sdlc`.
Cite the source for each decision in the file it changes.

## Generated files

Never edit generated files by hand:
`GEMINI.md`, `.github/copilot-instructions.md`,
`.github/instructions/*.instructions.md`,
`agents/{claude,opencode,copilot}/`, and the ground rule list in `AGENTS.md`.
Edit `dear-lucy-core-principles/references/blocking-rules.md` or
`agents/source/`, then run `make sync-agents`.

## Principles

- Developer happiness within guardrails.
- DRY: link to existing dear-lucy skills instead of repeating their standards.
- KISS: keep skills focused.
- YAGNI: add only what is needed now.
- Put links and resources in the skill's `references/` folder, not `SKILL.md`.
- Put the instructions agents need directly in `SKILL.md`.
- Give each rule one owner. Ground rules own prose. Blocking rules own
  checklists. Governance owns resource rules. Other files link to the owner.
- Link every reference file from its `SKILL.md`.
- Agents own orchestration, pacing, or tool limits, not standards.
  Add an agent only when a skill cannot handle the task inline.
- Add each new skill or agent to the discovery tables in `AGENTS.md` and `README.md`.
- Use `rev: <latest>` in examples. Keep pinned versions in `init.sh` and
  `pre-commit-examples.yaml` identical.

## Adding a language skill

1. Create `languages/dear-lucy-<language>/SKILL.md`.
   Include frontmatter, minimal security rules, style links, tooling,
   project layout, dependencies, and a reference pointer.
2. Create `languages/dear-lucy-<language>/references/security.md`.
   Add other references only when needed.
3. Put the language's authoritative sources in `references/`, linked from `SKILL.md`.
4. Add language-specific QA checks to
   `dear-lucy-core-qa/references/qa-checklist.md`.
5. Add the language to `agents/source/dear-lucy-coder-agent.md`.
   Run `make sync-agents`.
6. If needed, add a stack template to `init.sh` and
   `pre-commit-examples.yaml`.
7. Run `make test` and `./install.sh`.
