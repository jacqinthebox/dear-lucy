#!/bin/bash
# Install Dear Lucy skills and global instructions without replacing personal files.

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

# opencode's global AGENTS.md is personal (caveman etc.), so link-if-missing
# cannot apply. Manage a marker-delimited block inside it instead.
# AGENTS.md is read at session start, skills are not, hence the reminder.
# The block is written literally; ~ and backticks are for the reader.
# shellcheck disable=SC2016
lucy_block='<!-- dear-lucy:start -->
## dear-lucy (managed by ~/dear-lucy/install.sh, do not edit inside markers)

Ground rules from dear-lucy apply every session.
Use the skill tool to load `dear-lucy-core-principles` before other work.
Rule list: ~/dear-lucy/AGENTS.md
<!-- dear-lucy:end -->'
inject_block "$opencode_config/AGENTS.md" "$lucy_block" || return 1

echo "Installation completed. Review any warnings for files left unchanged."
)

main "$@"
