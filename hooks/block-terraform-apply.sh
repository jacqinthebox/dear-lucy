#!/usr/bin/env bash
# hooks/block-terraform-apply.sh
# PreToolUse(Bash) hook. Enforces ground rule 6, human in the loop:
# - terraform/tofu apply: ask the user, also in god mode.
# - terraform/tofu destroy: deny.
# Global flags before the subcommand are matched too, for example
# terraform -chdir=infra apply.
# Input arrives as JSON on stdin, not as environment variables.
set -uo pipefail

input=$(cat)
command=$(jq -r '.tool_input.command // empty' <<<"$input" 2>/dev/null) || exit 0

decide() {
  jq -n --arg d "$1" --arg r "$2" '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: $d,
      permissionDecisionReason: $r
    }
  }'
  exit 0
}

# terraform or tofu, optional global flags (-chdir=dir), then the subcommand.
tf_re='(^|[^[:alnum:]_-])(terraform|tofu)([[:space:]]+-[^[:space:]]+)*[[:space:]]+(apply|destroy)([^[:alnum:]_-]|$)'

if [[ "$command" =~ $tf_re ]]; then
  case "${BASH_REMATCH[4]}" in
    apply)
      decide ask "Lucy: terraform apply needs your approval (ground rule 6). Approve only after you reviewed the plan."
      ;;
    destroy)
      decide deny "Blocked by lucy: terraform destroy needs human approval (ground rule 6). Explain the impact and wait."
      ;;
  esac
fi

# No decision. Normal permission flow applies.
exit 0
