#!/bin/bash

append_ignore_section() {
    local file="$1" marker="$2" pattern
    shift 2

    for pattern in "$@"; do
        if [ -f "$file" ] && grep -Fqx -- "$pattern" "$file"; then
            continue
        fi
        if [ ! -f "$file" ] || ! grep -Fqx -- "$marker" "$file"; then
            printf '\n%s\n' "$marker" >> "$file" || return 1
        fi
        printf '%s\n' "$pattern" >> "$file" || return 1
    done
}

main() (
local RED GREEN YELLOW NC
local SKIP_PRECOMMIT LUCY_REF choice_input c script_dir repo_root instructions config work_tree
local has_terraform has_python has_js has_kubernetes has_php
local checkov_frameworks pattern tracked_ai_files exclude_file untrack
local -a choices AI_GITIGNORE_PATTERNS LOCAL_GITIGNORE_PATTERNS tracked_list

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m'

echo "Lucy project setup"
echo "==================="
echo ""

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || return 1
if [ ! -f "$script_dir/AGENTS.md" ]; then
    printf 'Error: Lucy instructions not found at %s/AGENTS.md\n' "$script_dir" >&2
    return 1
fi
if ! command -v git >/dev/null 2>&1; then
    echo "Error: Git is required to detect repository boundaries." >&2
    return 1
fi

# Check whether the current directory belongs to a git work tree
SKIP_PRECOMMIT=false
if work_tree="$(LC_ALL=C git rev-parse --is-inside-work-tree 2>&1)"; then
    if [ "$work_tree" != true ]; then
        echo "Error: Initialize Lucy in a working tree, not Git metadata." >&2
        return 1
    fi
    repo_root="$(git rev-parse --show-toplevel)" || return 1
    cd -- "$repo_root" || return 1
    printf 'Repository setup: %s\n' "$repo_root"
elif [ "$(git --git-dir=. rev-parse --is-bare-repository 2>/dev/null)" = true ]; then
    echo "Error: Initialize Lucy in a working tree, not a bare repository." >&2
    return 1
elif [[ "$work_tree" == "fatal: not a git repository"* ]]; then
    SKIP_PRECOMMIT=true
    echo -e "${YELLOW}Not a git repository; repository hooks will be skipped.${NC}"
else
    printf 'Error: Cannot determine repository boundaries:\n%s\n' "$work_tree" >&2
    return 1
fi

# Check pre-commit is installed (only if we need it)
if [ "$SKIP_PRECOMMIT" = false ]; then
    if ! command -v pre-commit &> /dev/null; then
        echo -e "${RED}Error: pre-commit not installed. Run: brew install pre-commit${NC}"
        return 1
    fi

    # Check gitleaks is installed
    if ! command -v gitleaks &> /dev/null; then
        echo -e "${YELLOW}Warning: gitleaks not installed. Run: brew install gitleaks${NC}"
    fi
fi

# 1. Create cross-agent instructions and retain Claude compatibility.
# Claude Code expands an @path import into context; other agents read the
# plain pointer in AGENTS.md.
for instructions in AGENTS.md CLAUDE.md; do
    if [ "$instructions" = CLAUDE.md ]; then
        LUCY_REF="@$script_dir/AGENTS.md"
    else
        LUCY_REF="See $script_dir/AGENTS.md"
    fi
    if [ "$instructions" -ef "$script_dir/AGENTS.md" ]; then
        printf '%s is the Lucy source, skipping\n' "$instructions"
    elif [ "$SKIP_PRECOMMIT" = false ] &&
        git ls-files --error-unmatch -- "$instructions" >/dev/null 2>&1; then
        # A tracked file would carry the reference into the repository.
        # The global install already loads Lucy in every agent.
        printf '%s is tracked, left unchanged so Lucy stays local\n' "$instructions"
    elif [ -f "$instructions" ] && grep -Fqx -- "$LUCY_REF" "$instructions"; then
        printf '%s already references Lucy, skipping\n' "$instructions"
    else
        if ! printf '\n%s\n' "$LUCY_REF" >> "$instructions"; then
            printf 'Error: Cannot update %s\n' "$instructions" >&2
            return 1
        fi
        printf 'Added Lucy reference to %s\n' "$instructions"
    fi
done

# 2. Ignore local AI, IDE, and macOS files
if [ "$SKIP_PRECOMMIT" = false ]; then
    AI_GITIGNORE_PATTERNS=(
        "AGENTS.md"
        "AGENTS.override.md"
        "CLAUDE.md"
        "GEMINI.md"
        "local-docs/"
        ".claude/"
        ".agents/"
        ".copilot/"
        ".codex/"
        ".pi/"
        ".github/agents/"
        ".github/copilot-instructions.md"
        ".github/instructions/"
        ".github/prompts/"
        ".github/skills/"
    )

    LOCAL_GITIGNORE_PATTERNS=(
        ".idea/"
        "*.iml"
        ".DS_Store"
        ".AppleDouble"
        ".LSOverride"
        "Icon?"
        "._*"
        ".DocumentRevisions-V100"
        ".fseventsd"
        ".TemporaryItems"
        ".Trashes"
        ".VolumeIcon.icns"
        ".com.apple.timemachine.donotpresent"
        ".AppleDB"
        ".AppleDesktop"
        "Network Trash Folder"
        "Temporary Items"
    )

    # .git/info/exclude is never committed, so the repository shows no sign
    # of Lucy. git rev-parse resolves it for worktrees and .git files too.
    exclude_file="$(git rev-parse --git-path info/exclude)" || return 1
    mkdir -p "$(dirname -- "$exclude_file")" || return 1
    append_ignore_section "$exclude_file" "# AI tooling managed by dear-lucy" \
        "${AI_GITIGNORE_PATTERNS[@]}" || return 1
    append_ignore_section "$exclude_file" "# JetBrains and macOS managed by dear-lucy" \
        "${LOCAL_GITIGNORE_PATTERNS[@]}" || return 1

    echo -e "${GREEN}Updated .git/info/exclude for local AI, IDE, and macOS files${NC}"

    tracked_ai_files="$(git ls-files -- "${AI_GITIGNORE_PATTERNS[@]}")" || return 1
    if [ -n "$tracked_ai_files" ]; then
        echo -e "${YELLOW}The following AI files are already tracked and are not affected by the exclude:${NC}"
        while IFS= read -r pattern; do
            echo "  $pattern"
            tracked_list+=("$pattern")
        done <<< "$tracked_ai_files"
        # Only ask a person at a terminal; scripted runs keep report-only.
        if [ -t 0 ] &&
            read -r -p "Untrack them with git rm --cached? Files stay on disk. [y/N]: " untrack &&
            [[ "$untrack" =~ ^[Yy]$ ]]; then
            git rm --cached --quiet -- "${tracked_list[@]}" || return 1
            echo -e "${YELLOW}Untracked. Review with git status, then commit the removal.${NC}"
        fi
    fi
fi

# 3. Select stack and create pre-commit config
if [ "$SKIP_PRECOMMIT" = true ]; then
    echo -e "${YELLOW}Skipping pre-commit setup (no git)${NC}"
elif [ -f ".pre-commit-config.yaml" ]; then
    echo -e "${YELLOW}.pre-commit-config.yaml already exists, skipping${NC}"
else
    echo ""
    echo "Select your stack(s):"
    echo "  1) Minimal (any project)"
    echo "  2) Terraform"
    echo "  3) Python"
    echo "  4) JavaScript/TypeScript"
    echo "  5) Kubernetes/Helm"
    echo "  6) PHP"
    echo ""
    if ! read -r -p "Choice (comma-separated, e.g. 2,5) [1-6]: " choice_input; then
        echo "Error: No stack selection received; setup is incomplete." >&2
        return 1
    fi
    choice_input="${choice_input//[[:space:]]/}"
    if [[ ! "$choice_input" =~ ^[1-6](,[1-6])*$ ]]; then
        echo "Error: Select one or more stacks from 1-6, separated by commas." >&2
        return 1
    fi

    # Parse and validate comma-separated choices
    IFS=',' read -ra choices <<< "$choice_input"
    has_terraform=false
    has_python=false
    has_js=false
    has_kubernetes=false
    has_php=false

    for c in "${choices[@]}"; do
        case "$c" in
            1) ;;
            2) has_terraform=true ;;
            3) has_python=true ;;
            4) has_js=true ;;
            5) has_kubernetes=true ;;
            6) has_php=true ;;
            *)
                echo -e "${RED}Invalid choice: $c (must be 1-6)${NC}"
                return 1
                ;;
        esac
    done

    # Build base pre-commit-hooks block
    config="$(
        echo "repos:"
        echo "  - repo: https://github.com/pre-commit/pre-commit-hooks"
        echo "    rev: v6.0.0"
        echo "    hooks:"
        echo "      - id: trailing-whitespace"
        echo "      - id: end-of-file-fixer"
        if $has_kubernetes; then
            echo "      - id: check-yaml"
            echo "        args: [--allow-multiple-documents]"
        else
            echo "      - id: check-yaml"
        fi
        if $has_python; then
            echo "      - id: check-added-large-files"
        fi

        # Gitleaks
        echo ""
        echo "  - repo: https://github.com/gitleaks/gitleaks"
        echo "    rev: v8.30.1"
        echo "    hooks:"
        echo "      - id: gitleaks"

        # Stack-specific repos (non-checkov)
        if $has_terraform; then
            echo ""
            echo "  - repo: https://github.com/antonbabenko/pre-commit-terraform"
            echo "    rev: v1.108.1"
            echo "    hooks:"
            echo "      - id: terraform_fmt"
            echo "      - id: terraform_validate"
            echo "      - id: terraform_docs"
            echo "      - id: terraform_tflint"
        fi

        if $has_python; then
            echo ""
            echo "  - repo: https://github.com/astral-sh/ruff-pre-commit"
            echo "    rev: v0.16.0"
            echo "    hooks:"
            echo "      - id: ruff"
            echo "        args: [--fix]"
            echo "      - id: ruff-format"
            echo ""
            echo "  - repo: https://github.com/pre-commit/mirrors-mypy"
            echo "    rev: v2.3.0"
            echo "    hooks:"
            echo "      - id: mypy"
        fi

        if $has_js; then
            echo ""
            echo "  - repo: https://github.com/pre-commit/mirrors-eslint"
            echo "    rev: v10.8.0"
            echo "    hooks:"
            echo "      - id: eslint"
            echo "        files: \.[jt]sx?$"
            echo "        additional_dependencies:"
            echo "          - eslint@10.8.0"
            echo "          - typescript"
            echo ""
            # pre-commit/mirrors-prettier is archived. rbubley is the
            # maintained mirror the pre-commit community moved to.
            echo "  - repo: https://github.com/rbubley/mirrors-prettier"
            echo "    rev: v3.9.6"
            echo "    hooks:"
            echo "      - id: prettier"
        fi

        if $has_php; then
            echo ""
            echo "  - repo: local"
            echo "    hooks:"
            echo "      - id: php-cs-fixer"
            echo "        name: PHP-CS-Fixer"
            echo "        entry: vendor/bin/php-cs-fixer fix"
            echo "        language: system"
            echo "        files: \.php$"
            echo "      - id: phpstan"
            echo "        name: PHPStan"
            echo "        entry: vendor/bin/phpstan analyse"
            echo "        language: system"
            echo "        files: \.php$"
            echo "        pass_filenames: false"
        fi

        # Checkov, single entry merging all selected frameworks
        if $has_terraform || $has_kubernetes; then
            checkov_frameworks=""
            if $has_terraform; then checkov_frameworks="terraform"; fi
            if $has_kubernetes; then
                if [ -n "$checkov_frameworks" ]; then
                    checkov_frameworks="$checkov_frameworks,kubernetes"
                else
                    checkov_frameworks="kubernetes"
                fi
            fi
            echo ""
            echo "  - repo: https://github.com/bridgecrewio/checkov"
            echo "    rev: 3.3.8"
            echo "    hooks:"
            echo "      - id: checkov"
            echo "        args: [--quiet, --framework, $checkov_frameworks]"
        fi
    )" || return 1
    if ! printf '%s\n' "$config" > .pre-commit-config.yaml; then
        echo "Error: Cannot write .pre-commit-config.yaml" >&2
        return 1
    fi

    echo -e "${GREEN}Created .pre-commit-config.yaml${NC}"
fi

# 4. Install pre-commit hooks
if [ "$SKIP_PRECOMMIT" = false ]; then
    echo ""
    if ! pre-commit install; then
        echo "Error: Pre-commit hook installation failed; setup is incomplete." >&2
        return 1
    fi
    echo -e "${GREEN}Installed pre-commit hooks${NC}"
fi

# Done
echo ""
echo -e "${GREEN}Done! You can start working with Lucy.${NC}"
)

main "$@"
