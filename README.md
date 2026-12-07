# dear-lucy

Personal agent instructions and skills. `AGENTS.md` holds the rules. Each
`dear-lucy-*` folder is a skill.

## Install

```bash
git clone git@github.com:jacqinthebox/dear-lucy.git ~/dear-lucy
~/dear-lucy/install.sh
```

`install.sh` links the skills, agents, `AGENTS.md` and hook scripts into
Claude Code, Copilot, Codex, pi and opencode. It never overwrites an
existing file. Read the warnings it prints.

## Pseudonymize

- `dear-lucy-pseudonymize` pseudonymizes a customer folder, Office files
  included, and restores it. Run it on a local model only.
- `agents/opencode/dear-lucy-pseudo-agent.md` runs that skill in opencode.

## Hooks

`install.sh` prints a block when the hooks are not registered in
`~/.claude/settings.json`. Add it to `hooks.PreToolUse` and restart Claude
Code. See `hooks/claude-hooks.md`.

## Uninstall

```bash
~/dear-lucy/install.sh --uninstall
```

Remove the hook entries from `~/.claude/settings.json` by hand.
