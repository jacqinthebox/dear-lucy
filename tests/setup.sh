#!/bin/bash
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
TEST_DIR="$(mktemp -d "${TMPDIR:-/tmp}/dear-lucy-setup.XXXXXX")"
trap 'rm -rf -- "$TEST_DIR"' EXIT

# Keep fixtures independent of personal Git settings, hooks, and agent profiles.
export HOME="$TEST_DIR/home"
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
export GIT_TEMPLATE_DIR="$TEST_DIR/templates"
export PRE_COMMIT_LOG="$TEST_DIR/pre-commit.log"
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR
unset CODEX_HOME COPILOT_HOME PRE_COMMIT_STATUS
mkdir -p "$HOME" "$GIT_TEMPLATE_DIR" "$TEST_DIR/bin"
cp "$ROOT/tests/fixtures/pre-commit" "$TEST_DIR/bin/pre-commit"
chmod +x "$TEST_DIR/bin/pre-commit"
export PATH="$TEST_DIR/bin:$PATH"

fail() {
    printf 'FAIL: %s\n' "$*" >&2
    if [ -f "$TEST_DIR/output" ]; then
        cat "$TEST_DIR/output" >&2
    fi
    exit 1
}

trap 'fail "line $LINENO: $BASH_COMMAND"' ERR

run_init() {
    (cd -- "$1" && bash "$ROOT/init.sh") > "$TEST_DIR/output" 2>&1
}

assert_instructions() {
    local file
    for file in AGENTS.md CLAUDE.md; do
        grep -Fqx "See $ROOT/AGENTS.md" "$1/$file" || fail "Missing $file"
    done
}

assert_no_success() {
    if grep -Eq 'Done!|Installed pre-commit hooks' "$TEST_DIR/output"; then
        fail "Failed setup reported success"
    fi
}

test_workspace() {
    local workspace="$TEST_DIR/workspace"
    mkdir -p "$workspace/child"
    git -C "$workspace/child" init --quiet
    run_init "$workspace" </dev/null
    assert_instructions "$workspace"
    test ! -e "$workspace/.git"
    test ! -e "$workspace/.gitignore"
    test ! -e "$workspace/.pre-commit-config.yaml"
    test ! -e "$workspace/child/AGENTS.md"
}

test_repository() {
    local project="$TEST_DIR/project" pattern
    git init --quiet "$project"
    printf '# Existing instructions\n' > "$project/AGENTS.md"
    printf '# Existing ignores\n.idea/\n.DS_Store\ncustom-file\n' > "$project/.gitignore"
    run_init "$project" <<< '1'
    assert_instructions "$project"
    grep -Fqx '# Existing instructions' "$project/AGENTS.md"
    grep -Fqx custom-file "$project/.gitignore"
    for pattern in '.idea/' '*.iml' '.DS_Store' '._*' 'local-docs/' '.agents/' 'AGENTS.override.md'; do
        test "$(grep -Fxc -- "$pattern" "$project/.gitignore")" -eq 1
    done
    for pattern in '.idea/workspace.xml' 'project.iml' '.DS_Store' '._metadata' 'local-docs/note.md'; do
        git -C "$project" check-ignore -q -- "$pattern"
    done
    cp "$project/.gitignore" "$TEST_DIR/first.gitignore"
    cp "$project/AGENTS.md" "$TEST_DIR/first.AGENTS.md"
    cp "$project/CLAUDE.md" "$TEST_DIR/first.CLAUDE.md"
    cp "$project/.pre-commit-config.yaml" "$TEST_DIR/first.config"
    run_init "$project" </dev/null
    cmp "$project/.gitignore" "$TEST_DIR/first.gitignore"
    cmp "$project/AGENTS.md" "$TEST_DIR/first.AGENTS.md"
    cmp "$project/CLAUDE.md" "$TEST_DIR/first.CLAUDE.md"
    cmp "$project/.pre-commit-config.yaml" "$TEST_DIR/first.config"
}

test_subdirectory_and_git_file() {
    local project="$TEST_DIR/separate-git"
    git init --quiet --separate-git-dir "$TEST_DIR/git-metadata" "$project"
    mkdir -p "$project/nested"
    run_init "$project/nested" <<< '2, 5'
    assert_instructions "$project"
    test -f "$project/.git"
    test ! -e "$project/nested/AGENTS.md"
    test ! -e "$project/nested/.gitignore"
    test ! -e "$project/nested/.pre-commit-config.yaml"
    test "$(tail -n 1 "$PRE_COMMIT_LOG")" -ef "$project"
    test "$(grep -Fc 'id: checkov' "$project/.pre-commit-config.yaml")" -eq 1
}

test_invalid_input() {
    local project="$TEST_DIR/invalid" input
    git init --quiet "$project"
    for input in '' ' ' '7' '1,' ',1' '1,,2' 'one'; do
        if run_init "$project" <<< "$input"; then
            fail "Accepted invalid stack selection: $input"
        fi
        assert_no_success
        test ! -e "$project/.pre-commit-config.yaml"
    done
    if run_init "$project" </dev/null; then
        fail "Accepted EOF as stack selection"
    fi
    assert_no_success
    grep -Fq 'No stack selection' "$TEST_DIR/output"
}

test_failures() {
    local project="$TEST_DIR/install-failure" file
    git init --quiet "$project"
    export PRE_COMMIT_STATUS=17
    if run_init "$project" <<< '1'; then
        fail "Ignored failed hook installation"
    fi
    unset PRE_COMMIT_STATUS
    assert_no_success
    grep -Fq 'hook installation failed' "$TEST_DIR/output"
    for file in AGENTS.md CLAUDE.md .gitignore .pre-commit-config.yaml; do
        project="$TEST_DIR/write-failure-$file"
        git init --quiet "$project"
        mkdir "$project/$file"
        if run_init "$project" <<< '1'; then
            fail "Ignored failed write to $file"
        fi
        assert_no_success
    done
    git init --quiet --bare "$TEST_DIR/bare"
    if run_init "$TEST_DIR/bare" </dev/null; then
        fail "Initialized a bare repository"
    fi
    assert_no_success
}

test_sourced_execution() {
    local project="$TEST_DIR/sourced"
    git init --quiet "$project"
    mkdir "$project/nested"
    # A sourced failure must return control, without changing cwd or options.
    bash -c '
        cd "$1/nested" || exit 1
        before_pwd=$PWD
        before_options=$-
        source "$2" <<< "invalid"
        status=$?
        [ "$status" -ne 0 ] || exit 1
        [ "$PWD" = "$before_pwd" ] || exit 1
        [ "$-" = "$before_options" ] || exit 1
        printf "shell-survived\n"
    ' bash "$project" "$ROOT/init.sh" > "$TEST_DIR/output" 2>&1
    grep -Fqx shell-survived "$TEST_DIR/output"
}

test_installation() {
    local target skill agent custom_opencode
    bash "$ROOT/install.sh" > "$TEST_DIR/output" 2>&1
    for target in "$HOME/.claude/skills" "$HOME/.copilot/skills" \
        "$HOME/.agents/skills" "$HOME/.config/opencode/skills"; do
        for skill in "$ROOT"/dear-lucy-*/SKILL.md "$ROOT"/languages/dear-lucy-*/SKILL.md; do
            test "$target/$(basename "$(dirname "$skill")")/SKILL.md" -ef "$skill"
        done
    done
    grep -Fq '<!-- dear-lucy:start -->' "$HOME/.config/opencode/AGENTS.md"
    for target in "$HOME/.claude/agents" "$HOME/.copilot/agents" "$HOME/.config/opencode/agents"; do
        for agent in "$ROOT"/agents/*.md; do
            test "$target/$(basename "$agent")" -ef "$agent"
        done
    done
    for target in "$HOME/.pi/agent/AGENTS.md" "$HOME/.codex/AGENTS.md" "$HOME/.copilot/copilot-instructions.md"; do
        test -L "$target"
        test "$target" -ef "$ROOT/AGENTS.md"
    done
    bash "$ROOT/install.sh" > "$TEST_DIR/output" 2>&1
    if grep -Fq 'Warning:' "$TEST_DIR/output"; then
        fail "Unchanged installation reported conflicts"
    fi

    custom_opencode="$TEST_DIR/opencode-profile"
    OPENCODE_CONFIG_DIR="$custom_opencode" bash "$ROOT/install.sh" > "$TEST_DIR/output" 2>&1
    for skill in "$ROOT"/dear-lucy-*/SKILL.md "$ROOT"/languages/dear-lucy-*/SKILL.md; do
        test "$custom_opencode/skills/$(basename "$(dirname "$skill")")/SKILL.md" -ef "$skill"
    done
    grep -Fq '<!-- dear-lucy:start -->' "$custom_opencode/AGENTS.md"
}

test_installation_conflicts() {
    export HOME="$TEST_DIR/conflict-home"
    export CODEX_HOME="$TEST_DIR/codex-profile" COPILOT_HOME="$TEST_DIR/copilot-profile"
    mkdir -p "$CODEX_HOME" "$COPILOT_HOME" "$HOME/.pi/agent" \
        "$HOME/.agents/skills/dear-lucy-core-principles"
    printf 'personal Codex instructions\n' > "$CODEX_HOME/AGENTS.md"
    printf 'personal override\n' > "$CODEX_HOME/AGENTS.override.md"
    printf 'personal Copilot instructions\n' > "$COPILOT_HOME/copilot-instructions.md"
    printf 'personal skill\n' > "$HOME/.agents/skills/dear-lucy-core-principles/SKILL.md"
    ln -s "$TEST_DIR/missing-target" "$HOME/.pi/agent/AGENTS.md"
    bash "$ROOT/install.sh" > "$TEST_DIR/output" 2>&1
    grep -Fqx 'personal Codex instructions' "$CODEX_HOME/AGENTS.md"
    grep -Fqx 'personal override' "$CODEX_HOME/AGENTS.override.md"
    grep -Fqx 'personal Copilot instructions' "$COPILOT_HOME/copilot-instructions.md"
    grep -Fqx 'personal skill' "$HOME/.agents/skills/dear-lucy-core-principles/SKILL.md"
    test "$(readlink "$HOME/.pi/agent/AGENTS.md")" = "$TEST_DIR/missing-target"
    grep -Fq 'takes precedence' "$TEST_DIR/output"
    test ! -e "$HOME/.codex"
    test ! -e "$HOME/.copilot"
    export HOME="$TEST_DIR/failed-install-home"
    unset CODEX_HOME COPILOT_HOME
    mkdir -p "$HOME"
    printf 'not a directory\n' > "$HOME/.claude"
    if bash "$ROOT/install.sh" > "$TEST_DIR/output" 2>&1; then
        fail "Ignored installation filesystem failure"
    fi
    if grep -Fq 'Installation completed' "$TEST_DIR/output"; then
        fail "Failed installation reported success"
    fi
}

for test_case in test_workspace test_repository test_subdirectory_and_git_file \
    test_invalid_input test_failures test_sourced_execution test_installation \
    test_installation_conflicts; do
    "$test_case"
    printf 'PASS: %s\n' "$test_case"
done
