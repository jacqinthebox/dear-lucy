#!/usr/bin/env bash
# hooks/scan-staged-secrets.sh
# PreToolUse(Bash) hook. Denies git commit when gitleaks finds staged secrets.
# Enforces ground rule 9, security verification.
# Duplicates the pre-commit gitleaks gate on purpose: this one fires even when
# the commit is made with --no-verify.
set -uo pipefail

input=$(cat)
command=$(jq -r '.tool_input.command // empty' <<<"$input" 2>/dev/null) || exit 0
cwd=$(jq -r '.cwd // "."' <<<"$input" 2>/dev/null) || exit 0

case "$command" in
  *"git commit"*) ;;
  *) exit 0 ;;
esac

if ! command -v gitleaks >/dev/null 2>&1; then
  jq -n '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: "Blocked by lucy: gitleaks is not installed, so the secrets gate cannot run (ground rule 9). Install it: brew install gitleaks"
    }
  }'
  exit 0
fi

# gitleaks exits non-zero when it finds leaks. Any non-zero result blocks:
# a gate that cannot complete is a gate that failed.
if ! findings=$(gitleaks git --staged --no-banner --redact "$cwd" 2>&1); then
  jq -n --arg findings "$findings" '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: ("Blocked by lucy: gitleaks failed on the staged changes (ground rule 9). Report the finding, do not suppress it.\n\n" + $findings)
    }
  }'
  exit 0
fi

exit 0
