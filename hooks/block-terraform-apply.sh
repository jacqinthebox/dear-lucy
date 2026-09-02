#!/usr/bin/env bash
# hooks/block-terraform-apply.sh
# PreToolUse(Bash) hook. Denies terraform/tofu apply and destroy.
# Enforces ground rule 6, human in the loop.
# Input arrives as JSON on stdin, not as environment variables.
set -uo pipefail

input=$(cat)
command=$(jq -r '.tool_input.command // empty' <<<"$input" 2>/dev/null) || exit 0

deny() {
  jq -n --arg reason "$1" '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: $reason
    }
  }'
  exit 0
}

case "$command" in
  *"terraform apply"*|*"tofu apply"*)
    deny "Blocked by lucy: terraform apply needs human approval (ground rule 6). Run the plan, show it, wait for the human to approve."
    ;;
  *"terraform destroy"*|*"tofu destroy"*)
    deny "Blocked by lucy: terraform destroy needs human approval (ground rule 6). Explain the impact and wait."
    ;;
esac

# No decision. Normal permission flow applies.
exit 0
