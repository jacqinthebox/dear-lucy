# Claude Code hooks

Hooks are where Lucy stops being advice and starts being enforcement.
Skills tell the agent what the rules are. Hooks make the rules hold
when the agent ignores them.

Claude Code only. Other agents get the rules as instructions.

---

## How hooks receive input

A command hook gets a JSON object on **stdin**. There is no
`CLAUDE_TOOL_INPUT` or `CLAUDE_TOOL_NAME` environment variable.
Reading tool arguments means parsing stdin.

```bash
input=$(cat)
command=$(jq -r '.tool_input.command // empty' <<<"$input")
```

PreToolUse input fields used by the scripts here:

| Field                | Contains                                  |
|----------------------|-------------------------------------------|
| `tool_name`          | Tool being called, for example `Bash`     |
| `tool_input`         | Tool arguments as an object               |
| `cwd`                | Working directory of the session          |
| `hook_event_name`    | `PreToolUse`                              |
| `permission_mode`    | `default`, `plan`, `acceptEdits`, ...     |

## How a hook blocks

Two mechanisms. Exit codes are coarse, JSON is precise.

| Result                     | Effect                                           |
|----------------------------|--------------------------------------------------|
| exit 0, no output          | No decision. Normal permission flow applies.     |
| exit 0, decision JSON      | Decision is applied. Preferred.                  |
| exit 2                     | Blocking error. Tool call prevented, stderr goes to Claude. |
| any other exit code        | Non-blocking error. The tool still runs.         |

Exit 1 does not block. A hook that returns 1 on a violation lets the
command through.

Decision JSON for PreToolUse:

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PreToolUse",
    "permissionDecision": "deny",
    "permissionDecisionReason": "shown to Claude when denying"
  }
}
```

`permissionDecision` accepts `allow`, `deny`, `ask` and `defer`.
Lucy uses `deny` where rule 6 wants a hard stop: terraform destroy,
commits with staged secrets. Terraform apply and pushes get `ask`, so
the human approves them in the prompt. Terraform apply always asks,
also in god mode. Pushes touching main or master always ask,
also in god mode.

---

## Scripts

Three ready scripts live next to this file. They are executable and
tested, not snippets to retype.

| Script                            | Enforces                                      |
|-----------------------------------|-----------------------------------------------|
| `hooks/block-terraform-apply.sh`  | Ground rule 6. Asks for terraform/tofu apply, also in god mode; denies destroy. Global flags such as `-chdir` are matched. |
| `hooks/block-push-to-main.sh`     | Ground rule 6. Asks for git push touching main or master, also in god mode; asks for every other push unless the user typed `/dear-lucy-god-mode`. |
| `hooks/scan-staged-secrets.sh`    | Ground rule 9. Denies git commit when gitleaks finds staged secrets. |

All three require `jq`. The secrets scan requires `gitleaks`, and denies
the commit if gitleaks is missing: a gate that cannot run is a gate that
failed.

Install:

```bash
mkdir -p ~/.claude/hooks
ln -sfn ~/dear-lucy/hooks/block-terraform-apply.sh ~/.claude/hooks/
ln -sfn ~/dear-lucy/hooks/block-push-to-main.sh ~/.claude/hooks/
ln -sfn ~/dear-lucy/hooks/scan-staged-secrets.sh ~/.claude/hooks/
```

Then in `~/.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {"type": "command", "command": "~/.claude/hooks/block-terraform-apply.sh"},
          {"type": "command", "command": "~/.claude/hooks/block-push-to-main.sh"},
          {"type": "command", "command": "~/.claude/hooks/scan-staged-secrets.sh"}
        ]
      }
    ]
  }
}
```

Hooks in the same matcher block run in order. Any one of them can deny.

### Matcher values

`matcher` filters on tool name.

| Value                     | Matches                                    |
|---------------------------|--------------------------------------------|
| `"*"`, `""`, or omitted   | Every tool                                 |
| `Bash`                    | Bash only                                  |
| `Edit\|Write`             | Either, exact names                        |
| `mcp__.*__write.*`        | Regex, used when other characters appear   |

### Behaviour worth knowing before you install

`block-push-to-main.sh` asks for every push while HEAD is main or master,
including a push that names another branch, and god mode does not skip
it. That is deliberate. Rule 6 wants the human to approve pushes from
main; a false positive costs one approval, a false negative costs a
force push to production.

The branch is read from the pushed repository: the session directory,
moved by any `git -C <dir>` in the command. This matters in a multi-repo
workspace, where the session directory is often not a repository. When the
hook cannot tell which repository is pushed (a `cd` in the command, or no
repository at that path), god mode does not apply and the push asks.

---

## SessionStart: load ground rules

SessionStart stdout is added to the session as context Claude can read.
Most other events write stdout to the debug log only.

```json
{
  "hooks": {
    "SessionStart": [{
      "matcher": "",
      "hooks": [{
        "type": "command",
        "command": "cat ~/dear-lucy/dear-lucy-core-principles/SKILL.md ~/dear-lucy/dear-lucy-core-principles/references/ground-rules.md"
      }]
    }]
  }
}
```

---

## Testing a hook

Hooks fail silently when they are wrong. Feed one a fake event and check
the decision before trusting it.

```bash
jq -nc '{hook_event_name:"PreToolUse", tool_name:"Bash", cwd:".",
         tool_input:{command:"terraform apply"}}' \
  | ~/.claude/hooks/block-terraform-apply.sh
```

Expect the ask JSON. Empty output means the hook made no decision and
the command would have run.

---

## Environment variables

Available to hooks. None of them carry tool arguments.

| Variable               | Contains                                 |
|------------------------|------------------------------------------|
| `CLAUDE_PROJECT_DIR`   | Project root directory                   |
| `CLAUDE_PLUGIN_ROOT`   | Plugin installation directory            |
| `CLAUDE_CODE_REMOTE`   | `"true"` in remote web environments      |
| `CLAUDE_EFFORT`        | Current effort level                     |

---

## Sources

| Claim                                              | Authority                                            | Checked    |
|----------------------------------------------------|------------------------------------------------------|------------|
| Hooks receive JSON on stdin, not env vars          | https://code.claude.com/docs/en/hooks                | 2026-07-29 |
| PreToolUse blocks on exit 2, exit 1 does not block | https://code.claude.com/docs/en/hooks                | 2026-07-29 |
| `permissionDecision` values and decision JSON      | https://code.claude.com/docs/en/hooks                | 2026-07-29 |
| SessionStart stdout is added as context            | https://code.claude.com/docs/en/hooks                | 2026-07-29 |
| Matcher semantics for tool names                   | https://code.claude.com/docs/en/hooks                | 2026-07-29 |
| `gitleaks git --staged` scans staged changes       | `gitleaks git --help`, gitleaks 8.30.1               | 2026-07-29 |
