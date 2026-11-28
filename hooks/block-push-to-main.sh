#!/usr/bin/env bash
# hooks/block-push-to-main.sh
# PreToolUse(Bash) hook. Guards every git push. Enforces ground rule 6,
# human in the loop:
# - main or master involved: ask the user, also in Skynet. Allow only when
#   the user typed `/dear-lucy-skynet main` and the repository is known.
# - Skynet invoked by the user in this session: allow, but only when the
#   pushed repository and its branch are known.
# - anything else: ask the user.
# Conservative by design: while HEAD is main or master, every push asks,
# including pushes that name another branch.
set -uo pipefail

input=$(cat)
command=$(jq -r '.tool_input.command // empty' <<<"$input" 2>/dev/null) || exit 0
cwd=$(jq -r '.cwd // "."' <<<"$input" 2>/dev/null) || exit 0
transcript=$(jq -r '.transcript_path // empty' <<<"$input" 2>/dev/null) || transcript=""

# git, optional global options, then push: also catches git -C dir push.
push_re='(^|[^[:alnum:]_-])git([[:space:]]+[^;&|[:space:]]+)*[[:space:]]+push([^[:alnum:]_-]|$)'
[[ "$command" =~ $push_re ]] || exit 0
push_cmd="${BASH_REMATCH[0]}"

# The pushed repository: the session cwd, moved by each `git -C <dir>` in the
# push command. In a multi-repo workspace the cwd is often not the repository
# being pushed, so checking the cwd alone would miss a child repo on main.
repo="$cwd"
read -ra words <<<"$push_cmd"
for ((i = 0; i < ${#words[@]} - 1; i++)); do
  [ "${words[i]}" = "-C" ] || continue
  dir="${words[i + 1]}"
  dir="${dir#[\"\']}"
  dir="${dir%[\"\']}"
  case "$dir" in
    /*) repo="$dir" ;;
    "~"*) repo="$HOME${dir#\~}" ;;
    *) repo="$repo/$dir" ;;
  esac
done

# A cd in the command moves the push somewhere this hook cannot follow.
repo_known=true
cd_re='(^|[;&|({[:space:]])(cd|pushd)([[:space:]]|$)'
if [[ "$command" =~ $cd_re ]] \
  || ! git -C "$repo" rev-parse --git-dir >/dev/null 2>&1; then
  repo_known=false
fi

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

branch=""
$repo_known && branch=$(git -C "$repo" symbolic-ref --short HEAD 2>/dev/null || true)

# Skynet counts only when the user typed the slash command. The model can
# load the skill on its own, and tool output is also stored as a "user"
# entry, so only text the user wrote is read. The arguments follow the
# command name on the next line, as <command-args>...</command-args>.
user_text() {
  [ -f "$transcript" ] || return 0
  jq -r 'select(.type == "user" and (.isMeta | not))
    | .message.content
    | if type == "string" then . else (map(select(.type == "text") | .text) | join("\n")) end' \
    "$transcript" 2>/dev/null
}
skynet_cmd='<command-name>/dear-lucy-skynet</command-name>'
skynet_lines=$(user_text | grep -A1 -F "$skynet_cmd" || true)
skynet_invoked() { grep -Fq "$skynet_cmd" <<<"$skynet_lines"; }
skynet_main() {
  # Only a first argument of exactly "main" counts, so a task text that
  # mentions main elsewhere does not unlock pushes to main.
  grep -Eq '<command-args>[[:space:]]*main([[:space:]]|</command-args>)' \
    <<<"$skynet_lines"
}

# Boundary characters exclude / and - so feature/maintenance does not match main.
if [[ "$command" =~ (^|[^[:alnum:]_/-])(main|master)([^[:alnum:]_/-]|$) ]] \
  || [ "$branch" = "main" ] || [ "$branch" = "master" ]; then
  if skynet_main && $repo_known && [ -n "$branch" ]; then
    decide allow "Allowed by lucy: the user typed /dear-lucy-skynet main in this session."
  fi
  decide ask "Lucy: this push touches main or master. Approve only if you asked for it."
fi

if skynet_invoked; then
  if $repo_known && [ -n "$branch" ]; then
    decide allow "Allowed by lucy: Skynet was invoked by the user in this session."
  fi
  decide ask "Lucy: cannot tell which repository or branch this push targets, so Skynet does not apply. Run the push from inside the repository, or approve it."
fi

decide ask "Lucy: git push needs your approval (ground rule 6). Only /dear-lucy-skynet pushes without asking."
