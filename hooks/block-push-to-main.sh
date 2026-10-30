#!/usr/bin/env bash
# hooks/block-push-to-main.sh
# PreToolUse(Bash) hook. Guards every git push. Enforces ground rule 6,
# human in the loop:
# - main or master involved: deny, unconditionally.
# - god mode invoked by the user in this session: allow.
# - anything else: ask the user.
# Conservative by design: while HEAD is main or master, every push is denied,
# including pushes that name another branch.
set -uo pipefail

input=$(cat)
command=$(jq -r '.tool_input.command // empty' <<<"$input" 2>/dev/null) || exit 0
cwd=$(jq -r '.cwd // "."' <<<"$input" 2>/dev/null) || exit 0
transcript=$(jq -r '.transcript_path // empty' <<<"$input" 2>/dev/null) || transcript=""

# git, optional global options, then push: also catches git -C dir push.
push_re='(^|[^[:alnum:]_-])git([[:space:]]+[^;&|[:space:]]+)*[[:space:]]+push([^[:alnum:]_-]|$)'
[[ "$command" =~ $push_re ]] || exit 0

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

branch=$(git -C "$cwd" symbolic-ref --short HEAD 2>/dev/null || true)

# Boundary characters exclude / and - so feature/maintenance does not match main.
if [[ "$command" =~ (^|[^[:alnum:]_/-])(main|master)([^[:alnum:]_/-]|$) ]] \
  || [ "$branch" = "main" ] || [ "$branch" = "master" ]; then
  decide deny "Blocked by lucy: pushing main or master needs explicit human approval (ground rule 6). Report the state and wait."
fi

# God mode counts only when the user typed the slash command. The model can
# load the skill on its own, and tool output is also stored as a "user"
# entry, so only text the user wrote is read.
god_mode_invoked() {
  [ -f "$transcript" ] || return 1
  jq -r 'select(.type == "user" and (.isMeta | not))
    | .message.content
    | if type == "string" then . else (map(select(.type == "text") | .text) | join("\n")) end' \
    "$transcript" 2>/dev/null \
    | grep -Fq '<command-name>/dear-lucy-god-mode</command-name>'
}

if god_mode_invoked; then
  decide allow "Allowed by lucy: god mode was invoked by the user in this session."
fi

decide ask "Lucy: git push needs your approval (ground rule 6). Only /dear-lucy-god-mode pushes without asking."
