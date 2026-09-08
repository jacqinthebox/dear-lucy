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
local SCRIPT_DIR copilot_home codex_home target
local -a TARGETS
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || return 1
copilot_home="${COPILOT_HOME:-$HOME/.copilot}"
codex_home="${CODEX_HOME:-$HOME/.codex}"
TARGETS=("$HOME/.claude/skills" "$copilot_home/skills" "$HOME/.agents/skills")

if [ ! -f "$SCRIPT_DIR/AGENTS.md" ]; then
  echo "Error: Lucy's AGENTS.md is missing." >&2
  return 1
fi

for target in "${TARGETS[@]}"; do
  install_to "$target" || return 1
done

for target in "$HOME/.pi/agent" "$codex_home"; do
  if [ -s "$target/AGENTS.override.md" ]; then
    printf 'Warning: %s/AGENTS.override.md takes precedence over Lucy instructions.\n' "$target" >&2
  fi
  link_if_missing "$SCRIPT_DIR/AGENTS.md" "$target/AGENTS.md" || return 1
done
link_if_missing "$SCRIPT_DIR/AGENTS.md" "$copilot_home/copilot-instructions.md" || return 1

echo "Installation completed. Review any warnings for files left unchanged."
)

main "$@"
