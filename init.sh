#!/bin/bash
# Initialize Lucy in a project
#
# Hook revisions below are pinned. Pinning is deliberate, staleness is not:
# re-check them against the upstream releases when they age.
# Last checked: 2026-07-29
set -e

LUCY_DIR="$(cd "$(dirname "$0")" && pwd)"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m'

echo "Lucy project setup"
echo "==================="
echo ""

# Check we're in a git repo
SKIP_PRECOMMIT=false
if [ ! -d ".git" ]; then
    echo -e "${YELLOW}Not a git repository.${NC}"
    echo ""
    echo "  1) Initialize git here (git init)"
    echo "  2) Create CLAUDE.md only (skip pre-commit)"
    echo "  3) Exit"
    echo ""
    read -p "Choice [1-3]: " git_choice
    case "$git_choice" in
        1)
            git init
            echo -e "${GREEN}Initialized git repository${NC}"
            echo ""
            ;;
        2)
            SKIP_PRECOMMIT=true
            ;;
        3)
            echo "Exiting."
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid choice${NC}"
            exit 1
            ;;
    esac
fi

# Check pre-commit is installed (only if we need it)
if [ "$SKIP_PRECOMMIT" = false ]; then
    if ! command -v pre-commit &> /dev/null; then
        echo -e "${RED}Error: pre-commit not installed. Run: brew install pre-commit${NC}"
        exit 1
    fi

    # Check gitleaks is installed
    if ! command -v gitleaks &> /dev/null; then
        echo -e "${YELLOW}Warning: gitleaks not installed. Run: brew install gitleaks${NC}"
    fi
fi

# 1. Create or update CLAUDE.md
LUCY_REF="See ~/dear-lucy/AGENTS.md"
if [ -f "CLAUDE.md" ]; then
    if grep -q "dear-lucy/AGENTS.md" CLAUDE.md; then
        echo -e "${YELLOW}CLAUDE.md already references Lucy, skipping${NC}"
    else
        echo "" >> CLAUDE.md
        echo "$LUCY_REF" >> CLAUDE.md
        echo -e "${GREEN}Added Lucy reference to CLAUDE.md${NC}"
    fi
else
    echo "$LUCY_REF" > CLAUDE.md
    echo -e "${GREEN}Created CLAUDE.md${NC}"
fi

# 2. Select stack and create pre-commit config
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
    read -p "Choice (comma-separated, e.g. 2,5) [1-6]: " choice_input

    # Parse and validate comma-separated choices
    IFS=',' read -ra choices <<< "$choice_input"
    has_terraform=false
    has_python=false
    has_js=false
    has_kubernetes=false
    has_php=false

    for c in "${choices[@]}"; do
        c="$(echo "$c" | tr -d '[:space:]')"
        case "$c" in
            1) ;;
            2) has_terraform=true ;;
            3) has_python=true ;;
            4) has_js=true ;;
            5) has_kubernetes=true ;;
            6) has_php=true ;;
            *)
                echo -e "${RED}Invalid choice: $c (must be 1-6)${NC}"
                exit 1
                ;;
        esac
    done

    # Build base pre-commit-hooks block
    {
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
    } > .pre-commit-config.yaml

    echo -e "${GREEN}Created .pre-commit-config.yaml${NC}"
fi

# 3. Install pre-commit hooks
if [ "$SKIP_PRECOMMIT" = false ]; then
    echo ""
    pre-commit install
    echo -e "${GREEN}Installed pre-commit hooks${NC}"
fi

# Done
echo ""
echo -e "${GREEN}Done! You can start working with Lucy.${NC}"
