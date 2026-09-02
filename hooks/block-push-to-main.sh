#!/usr/bin/env bash
# hooks/block-push-to-main.sh
# PreToolUse(Bash) hook. Denies git push when main or master is involved.
# Enforces ground rule 6, human in the loop.
# Conservative by design: while HEAD is main or master, every push is denied,
# including pushes that name another branch.
set -uo pipefail

input=$(cat)
command=$(jq -r '.tool_input.command // empty' <<<"$input" 2>/dev/null) || exit 0
cwd=$(jq -r '.cwd // "."' <<<"$input" 2>/dev/null) || exit 0

case "$command" in
  *"git push"*) ;;
  *) exit 0 ;;
esac

branch=$(git -C "$cwd" symbolic-ref --short HEAD 2>/dev/null || true)

# Boundary characters exclude / and - so feature/maintenance does not match main.
if [[ "$command" =~ (^|[^[:alnum:]_/-])(main|master)([^[:alnum:]_/-]|$) ]] \
  || [ "$branch" = "main" ] || [ "$branch" = "master" ]; then
  jq -n '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: "Blocked by lucy: pushing main or master needs explicit human approval (ground rule 6). Report the state and wait."
    }
  }'
  exit 0
fi

exit 0
