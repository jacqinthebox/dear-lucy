#!/bin/bash
# Install Dear Lucy skills and global instructions without replacing personal files.
# --uninstall removes only what this script created.

link_if_missing() {
  local source="$1" destination="$2"
  if [ "$destination" -ef "$source" ]; then
    return 0
  fi
  if [ -e "$destination" ] || [ -L "$destination" ]; then
    printf 'Warning: Preserved %s; Lucy was not linked there.\n' "$destination" >&2
    return 0
  fi
  mkdir -p "$(dirname "$destination")" || return 1
  ln -s "$source" "$destination" || return 1
  printf 'Linked %s\n' "$destination"
}

# Insert or refresh a marker-delimited block in a personal file.
# Only the region between the markers is managed; the rest is untouched.
inject_block() {
  local file="$1" content="$2" tmp
  local begin='<!-- dear-lucy:start -->' end='<!-- dear-lucy:end -->'
  mkdir -p "$(dirname "$file")" || return 1
  if [ ! -e "$file" ]; then
    printf '%s\n' "$content" > "$file" || return 1
    printf 'Wrote Lucy block to %s\n' "$file"
    return 0
  fi
  if printf '%s\n' "$content" | grep -q . && grep -qF "$begin" "$file"; then
    tmp="$(mktemp)"
    local cfile
    cfile="$(mktemp)"
    printf '%s\n' "$content" > "$cfile"
    awk -v contentfile="$cfile" -v begin="$begin" -v end="$end" '
      index($0, begin) {
        while ((getline line < contentfile) > 0) print line
        close(contentfile)
        skip = 1
        next
      }
      skip && index($0, end) { skip = 0; next }
      skip { next }
      { print }
    ' "$file" > "$tmp" || return 1
    mv "$tmp" "$file" || return 1
    rm -f "$cfile"
    printf 'Refreshed Lucy block in %s\n' "$file"
  else
    printf '\n%s\n' "$content" >> "$file" || return 1
    printf 'Appended Lucy block to %s\n' "$file"
  fi
}

# Remove Lucy symlinks in a directory whose target no longer exists,
# such as skills or agents that were removed from this checkout.
remove_stale_links() {
  local dir="$1" link
  for link in "$dir"/dear-lucy-*; do
    [ -L "$link" ] || continue
    [ -e "$link" ] && continue
    case "$(readlink "$link")" in
      "$SCRIPT_DIR"/*)
        rm "$link" || return 1
        printf 'Removed stale link %s\n' "$link"
        ;;
    esac
  done
}

install_to() {
  local skills_dir="$1" old d name
  mkdir -p "$skills_dir" || return 1

  # Migration: remove symlinks from previous names
  for old in "$skills_dir"/cowie-* "$skills_dir"/lucy-*; do
    if [ -L "$old" ]; then
      rm "$old" || return 1
      echo "Removed old symlink $(basename "$old")"
    fi
  done

  # Migration: remove renamed Dear Lucy skills
  old="$skills_dir/dear-lucy-understand"
  if [ -L "$old" ]; then
    rm "$old" || return 1
    echo "Removed old symlink $(basename "$old")"
  fi

  remove_stale_links "$skills_dir" || return 1

  # Link core skills
  for d in "$SCRIPT_DIR"/dear-lucy-*/; do
    [ -f "$d/SKILL.md" ] || continue
    name=$(basename "$d")
    link_if_missing "$d" "$skills_dir/$name" || return 1
  done

  # Link language skills
  for d in "$SCRIPT_DIR"/languages/dear-lucy-*/; do
    [ -f "$d/SKILL.md" ] || continue
    name=$(basename "$d")
    link_if_missing "$d" "$skills_dir/$name" || return 1
  done

  echo "Skill setup completed for $skills_dir (existing conflicts left unchanged)"
}

# Remove a symlink only when it points into this Lucy checkout.
unlink_if_lucy() {
  local link="$1"
  [ -L "$link" ] || return 0
  case "$(readlink "$link")" in
    "$SCRIPT_DIR"/*)
      rm "$link" || return 1
      printf 'Removed %s\n' "$link"
      ;;
  esac
}

# Remove the marker-delimited block written by inject_block, plus the blank
# line it appended before it. Delete the file only when inject_block created
# it (block on line 1) and nothing else remains.
remove_block() {
  local file="$1" tmp created=false
  local begin='<!-- dear-lucy:start -->' end='<!-- dear-lucy:end -->'
  if [ ! -f "$file" ] || ! grep -qF "$begin" "$file"; then
    return 0
  fi
  if [ "$(head -n 1 "$file")" = "$begin" ]; then
    created=true
  fi
  tmp="$(mktemp)" || return 1
  awk -v begin="$begin" -v end="$end" '
    skip { if (index($0, end)) skip = 0; next }
    index($0, begin) { skip = 1; if (blanks > 0) blanks--; next }
    $0 == "" { blanks++; next }
    { while (blanks > 0) { print ""; blanks-- } print }
    END { while (blanks > 0) { print ""; blanks-- } }
  ' "$file" > "$tmp" || return 1
  if [ "$created" = true ] && ! grep -q '[^[:space:]]' "$tmp"; then
    rm -f "$tmp" "$file" || return 1
    printf 'Removed %s\n' "$file"
  else
    mv "$tmp" "$file" || return 1
    printf 'Removed Lucy block from %s\n' "$file"
  fi
}

# Link the Lucy hook scripts into ~/.claude/hooks. Registering them in
# ~/.claude/settings.json stays a manual step: that file is personal.
install_hooks() {
  local hooks_dir="$HOME/.claude/hooks" settings="$HOME/.claude/settings.json"
  local hook missing=false
  mkdir -p "$hooks_dir" || return 1
  for hook in "$SCRIPT_DIR"/hooks/*.sh; do
    link_if_missing "$hook" "$hooks_dir/$(basename "$hook")" || return 1
    if ! grep -qF "hooks/$(basename "$hook")" "$settings" 2>/dev/null; then
      missing=true
    fi
  done
  [ "$missing" = true ] || return 0
  echo "Lucy hooks are not registered in $settings."
  echo "Add this entry to hooks.PreToolUse, then restart Claude Code:"
  printf '{\n  "matcher": "Bash",\n  "hooks": [\n'
  local first=true
  for hook in "$SCRIPT_DIR"/hooks/*.sh; do
    [ "$first" = true ] || printf ',\n'
    first=false
    printf '    { "type": "command", "command": "~/.claude/hooks/%s" }' \
      "$(basename "$hook")"
  done
  printf '\n  ]\n}\n'
}

# Undo install: Lucy symlinks in the skill, agent and instruction locations,
# and the opencode block. Uses main's SCRIPT_DIR, TARGETS and profile paths.
uninstall() {
  local dir link
  for dir in "${TARGETS[@]}" "$HOME/.claude/agents" "$copilot_home/agents" "$opencode_config/agents"; do
    for link in "$dir"/dear-lucy-*; do
      unlink_if_lucy "$link" || return 1
    done
  done
  for link in "$HOME/.claude/hooks"/*.sh; do
    unlink_if_lucy "$link" || return 1
  done
  for link in "$HOME/.pi/agent/AGENTS.md" "$codex_home/AGENTS.md" "$copilot_home/copilot-instructions.md" "$HOME/.claude/CLAUDE.md"; do
    unlink_if_lucy "$link" || return 1
  done
  remove_block "$opencode_config/AGENTS.md" || return 1
  echo "Remove the Lucy hook entries from ~/.claude/settings.json by hand."
  echo "Uninstall completed. Files and links not pointing to $SCRIPT_DIR were left unchanged."
}

main() (
local SCRIPT_DIR copilot_home codex_home opencode_config target lucy_block agents_dir agent name runtime
local -a TARGETS
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || return 1
copilot_home="${COPILOT_HOME:-$HOME/.copilot}"
codex_home="${CODEX_HOME:-$HOME/.codex}"
opencode_config="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}"
TARGETS=(
  "$HOME/.claude/skills"
  "$copilot_home/skills"
  "$HOME/.agents/skills"
  "$opencode_config/skills"
)

case "${1:-}" in
  "") ;;
  --uninstall)
    uninstall
    return
    ;;
  *)
    echo "Usage: install.sh [--uninstall]" >&2
    return 1
    ;;
esac

if [ ! -f "$SCRIPT_DIR/AGENTS.md" ]; then
  echo "Error: Lucy's AGENTS.md is missing." >&2
  return 1
fi

for target in "${TARGETS[@]}"; do
  install_to "$target" || return 1
done

# Link custom agents into agent homes. Agents are single Markdown files
# (not directories like skills). Each runtime reads different frontmatter,
# so sync-agents.sh generates one variant per runtime from agents/source/:
# agents/claude -> ~/.claude/agents, agents/copilot -> ~/.copilot/agents,
# agents/opencode -> ~/.config/opencode/agents.
for runtime in claude copilot opencode; do
  case "$runtime" in
    claude) agents_dir="$HOME/.claude/agents" ;;
    copilot) agents_dir="$copilot_home/agents" ;;
    opencode) agents_dir="$opencode_config/agents" ;;
  esac
  remove_stale_links "$agents_dir" || return 1
  ls "$SCRIPT_DIR/agents/$runtime"/*.md >/dev/null 2>&1 || continue
  mkdir -p "$agents_dir" || return 1
  for agent in "$SCRIPT_DIR/agents/$runtime"/*.md; do
    name=$(basename "$agent")
    # Migration: remove links to the former shared agents/<name>.md
    if [ -L "$agents_dir/$name" ] &&
      [ "$(readlink "$agents_dir/$name")" = "$SCRIPT_DIR/agents/$name" ]; then
      rm "$agents_dir/$name" || return 1
      echo "Removed old agent link $name"
    fi
    link_if_missing "$agent" "$agents_dir/$name" || return 1
  done
  echo "Agent setup completed for $agents_dir (existing conflicts left unchanged)"
done

for target in "$HOME/.pi/agent" "$codex_home"; do
  if [ -s "$target/AGENTS.override.md" ]; then
    printf 'Warning: %s/AGENTS.override.md takes precedence over Lucy instructions.\n' "$target" >&2
  fi
  link_if_missing "$SCRIPT_DIR/AGENTS.md" "$target/AGENTS.md" || return 1
done
link_if_missing "$SCRIPT_DIR/AGENTS.md" "$copilot_home/copilot-instructions.md" || return 1
# Claude Code reads ~/.claude/CLAUDE.md every session, not AGENTS.md.
link_if_missing "$SCRIPT_DIR/AGENTS.md" "$HOME/.claude/CLAUDE.md" || return 1

# opencode's global AGENTS.md is personal (caveman etc.), so link-if-missing
# cannot apply. Manage a marker-delimited block inside it instead.
# AGENTS.md is read at session start, skills are not, hence the reminder.
# The block is written literally; ~ and backticks are for the reader.
# shellcheck disable=SC2016
lucy_block='<!-- dear-lucy:start -->
## dear-lucy (managed by ~/dear-lucy/install.sh, do not edit inside markers)

Read ~/dear-lucy/AGENTS.md at the start of every session and follow it.
It holds how to work with me and the ground rules.
<!-- dear-lucy:end -->'
inject_block "$opencode_config/AGENTS.md" "$lucy_block" || return 1

install_hooks || return 1

echo "Installation completed. Review any warnings for files left unchanged."
)

main "$@"
