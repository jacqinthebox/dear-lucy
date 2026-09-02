#!/bin/bash
# Install Lucy skills as global skills for Claude Code and Microsoft Scout
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Skill directories per agent: Claude Code and Microsoft Scout (GitHub Copilot CLI)
TARGETS=("$HOME/.claude/skills" "$HOME/.copilot/skills")

install_to() {
  local skills_dir="$1"
  mkdir -p "$skills_dir"

  # Migration: remove symlinks from the previous name
  for old in "$skills_dir"/cowie-*; do
    if [ -L "$old" ]; then
      rm "$old"
      echo "Removed old symlink $(basename "$old")"
    fi
  done

  # Link core skills
  for d in "$SCRIPT_DIR"/lucy-*/; do
    name=$(basename "$d")
    ln -sfn "$d" "$skills_dir/$name"
  done

  # Link language skills
  for d in "$SCRIPT_DIR"/languages/lucy-*/; do
    name=$(basename "$d")
    ln -sfn "$d" "$skills_dir/$name"
  done

  echo "Skills installed to $skills_dir"
}

for target in "${TARGETS[@]}"; do
  install_to "$target"
done

echo "Done."
