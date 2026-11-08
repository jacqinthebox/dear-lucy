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
    grep -Fqx "See $ROOT/AGENTS.md" "$1/AGENTS.md" || fail "Missing AGENTS.md"
    grep -Fqx "@$ROOT/AGENTS.md" "$1/CLAUDE.md" || fail "Missing CLAUDE.md import"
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
    cp "$project/.gitignore" "$TEST_DIR/original.gitignore"
    run_init "$project" <<< '1'
    assert_instructions "$project"
    grep -Fqx '# Existing instructions' "$project/AGENTS.md"
    # Lucy leaves no trace in committable files: ignores go to the local exclude.
    cmp "$project/.gitignore" "$TEST_DIR/original.gitignore"
    for pattern in '.idea/' '*.iml' '.DS_Store' '._*' 'local-docs/' '.agents/' 'AGENTS.override.md'; do
        test "$(grep -Fxc -- "$pattern" "$project/.git/info/exclude")" -eq 1
    done
    for pattern in '.idea/workspace.xml' 'project.iml' '.DS_Store' '._metadata' 'local-docs/note.md' 'AGENTS.md' 'CLAUDE.md'; do
        git -C "$project" check-ignore -q -- "$pattern"
    done
    cp "$project/.git/info/exclude" "$TEST_DIR/first.exclude"
    cp "$project/.gitignore" "$TEST_DIR/first.gitignore"
    cp "$project/AGENTS.md" "$TEST_DIR/first.AGENTS.md"
    cp "$project/CLAUDE.md" "$TEST_DIR/first.CLAUDE.md"
    cp "$project/.pre-commit-config.yaml" "$TEST_DIR/first.config"
    run_init "$project" </dev/null
    cmp "$project/.git/info/exclude" "$TEST_DIR/first.exclude"
    cmp "$project/.gitignore" "$TEST_DIR/first.gitignore"
    cmp "$project/AGENTS.md" "$TEST_DIR/first.AGENTS.md"
    cmp "$project/CLAUDE.md" "$TEST_DIR/first.CLAUDE.md"
    cmp "$project/.pre-commit-config.yaml" "$TEST_DIR/first.config"
}

test_tracked_instructions_untouched() {
    local project="$TEST_DIR/tracked"
    git init --quiet "$project"
    printf '# Team instructions\n' > "$project/AGENTS.md"
    mkdir -p "$project/.claude"
    printf '{}\n' > "$project/.claude/settings.json"
    git -C "$project" add AGENTS.md .claude/settings.json
    git -C "$project" -c user.name=t -c user.email=t@t commit --quiet -m init
    run_init "$project" <<< '1'
    git -C "$project" diff --quiet -- AGENTS.md || fail "Tracked AGENTS.md was changed"
    grep -Fq 'AGENTS.md is tracked, left unchanged' "$TEST_DIR/output"
    # Without a terminal, tracked AI files are reported, not untracked.
    grep -Fqx '  .claude/settings.json' "$TEST_DIR/output"
    git -C "$project" ls-files --error-unmatch -- AGENTS.md .claude/settings.json >/dev/null ||
        fail "Tracked AI files were untracked without a terminal"
    if grep -Fq 'Untrack' "$TEST_DIR/output"; then
        fail "Asked to untrack without a terminal"
    fi
    grep -Fqx "@$ROOT/AGENTS.md" "$project/CLAUDE.md"
    test -z "$(git -C "$project" status --porcelain -- AGENTS.md CLAUDE.md .gitignore)" ||
        fail "Lucy files show up in git status"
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
    for file in AGENTS.md CLAUDE.md .git/info/exclude .pre-commit-config.yaml; do
        project="$TEST_DIR/write-failure-${file//\//-}"
        git init --quiet "$project"
        rm -f "$project/$file"
        mkdir -p "$project/$file"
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
    for runtime in claude copilot opencode; do
        case "$runtime" in
            claude) target="$HOME/.claude/agents" ;;
            copilot) target="$HOME/.copilot/agents" ;;
            opencode) target="$HOME/.config/opencode/agents" ;;
        esac
        for agent in "$ROOT/agents/$runtime"/*.md; do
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

test_agent_link_migration() {
    local name=dear-lucy-qa-agent.md
    export HOME="$TEST_DIR/agent-migration-home"
    mkdir -p "$HOME/.claude/agents"
    ln -s "$ROOT/agents/$name" "$HOME/.claude/agents/$name"
    bash "$ROOT/install.sh" > "$TEST_DIR/output" 2>&1
    test "$HOME/.claude/agents/$name" -ef "$ROOT/agents/claude/$name"
    grep -Fq "Removed old agent link $name" "$TEST_DIR/output"
}

# Print the top-level frontmatter keys of an agent file.
frontmatter_keys() {
    awk 'NR == 1 { next } /^---$/ { exit } /^[a-zA-Z-]+:/ { sub(/:.*/, ""); print }' "$1"
}

test_agent_profiles() {
    local src name key runtime
    for src in "$ROOT"/agents/source/*.md; do
        name=$(basename "$src")
        for runtime in claude copilot opencode; do
            test -f "$ROOT/agents/$runtime/$name" || fail "Missing agents/$runtime/$name"
        done
        # opencode passes unknown keys to the model provider.
        for key in $(frontmatter_keys "$ROOT/agents/opencode/$name"); do
            case "$key" in description|mode|permission) ;;
                *) fail "agents/opencode/$name: key $key reaches the provider" ;; esac
        done
        # Copilot hides model-disabled agents from delegation entirely.
        if grep -Fqx 'interaction: paced' "$src"; then
            grep -Fqx 'disable-model-invocation: true' "$ROOT/agents/copilot/$name" ||
                fail "agents/copilot/$name: paced agent can be delegated to"
        else
            grep -Fqx 'disable-model-invocation: false' "$ROOT/agents/copilot/$name" ||
                fail "agents/copilot/$name: task agent cannot be delegated to"
        fi
        if grep -Fqx 'access: read-only' "$src"; then
            grep -Fq 'tools: [read, search, execute, web, agent, skill]' "$ROOT/agents/copilot/$name" ||
                fail "agents/copilot/$name: read-only agent can edit"
            grep -Fqx 'disallowedTools: Edit, Write, NotebookEdit' "$ROOT/agents/claude/$name" ||
                fail "agents/claude/$name: read-only agent can edit"
            grep -Fqx '  edit: deny' "$ROOT/agents/opencode/$name" ||
                fail "agents/opencode/$name: read-only agent can edit"
        fi
    done
}

test_ground_rule_summaries() {
    local fixture="$TEST_DIR/rule-summaries" i
    mkdir -p "$fixture/agents/source" "$fixture/dear-lucy-core-principles/references"
    cp "$ROOT/sync-agents.sh" "$ROOT/AGENTS.md" "$fixture/"
    cp "$ROOT/agents/source/dear-lucy-azure-diagram-agent.md" "$fixture/agents/source/"
    cp "$ROOT/dear-lucy-core-principles/references/blocking-rules.md" \
        "$fixture/dear-lucy-core-principles/references/"
    printf '%s\n' \
        '## Rule 4: Never hallucinate' '' \
        'State only what the supplied evidence establishes. Explain where the evidence came from and which part of the result it supports. A plausible connection is not a confirmed connection. Label anything that the evidence does not establish as inferred.' '' \
        'Later paragraphs must stay out of the summary.' '' \
        '## Rule 7: Verification Hierarchy' '' \
        'Verify in this order:' '' \
        '1. Check command output.' \
        '2. Read authoritative documentation.' \
        '3. Recall only stable APIs.' \
        '4. Never deduce.' '' \
        '## Rule 3: Everything as code' '' \
        '- Keep secrets out of code.' \
        '- Never change manually.' \
        > "$fixture/dear-lucy-core-principles/references/ground-rules.md"
    bash "$fixture/sync-agents.sh" > "$TEST_DIR/output" 2>&1
    grep -Fq 'as inferred.' "$fixture/AGENTS.md" ||
        fail "Opening paragraph was truncated to its first sentence"
    if grep -Fq 'Later paragraphs' "$fixture/AGENTS.md"; then
        fail "Summary included more than the opening paragraph"
    fi
    grep -Fq 'Check command output.; Read authoritative documentation.; Recall only stable APIs.; Never deduce.' \
        "$fixture/AGENTS.md" || fail "Summary omitted the verification list"
    grep -Fq 'Keep secrets out of code.; Never change manually.' "$fixture/AGENTS.md" ||
        fail "Summary omitted an opening bullet list"
    awk '
        /^4\. Never hallucinate/ { active = 1; lines = 1; next }
        active && /^   / { lines++; next }
        active { exit lines > 3 }
        END { if (!active || lines < 2 || lines > 3) exit 1 }
    ' "$fixture/AGENTS.md" || fail "Summary did not wrap within three lines"
    cp "$fixture/AGENTS.md" "$TEST_DIR/first.summary"
    bash "$fixture/sync-agents.sh" > "$TEST_DIR/output" 2>&1
    cmp "$fixture/AGENTS.md" "$TEST_DIR/first.summary"
    {
        printf '## Rule 4: Never hallucinate\n\n'
        for ((i = 0; i < 80; i++)); do
            printf 'Preserve all evidence. '
        done
        printf '\n'
    } > "$fixture/dear-lucy-core-principles/references/ground-rules.md"
    if bash "$fixture/sync-agents.sh" > "$TEST_DIR/output" 2>&1; then
        fail "Accepted a summary longer than three lines"
    fi
    grep -Fq 'opening paragraph exceeds three lines' "$TEST_DIR/output"
    cmp "$fixture/AGENTS.md" "$TEST_DIR/first.summary"
    if grep -Fq 'Updated AGENTS.md' "$TEST_DIR/output"; then
        fail "Failed summary generation reported success"
    fi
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

test_uninstall() {
    local link created_opencode="$TEST_DIR/uninstall-opencode"
    export HOME="$TEST_DIR/uninstall-home"
    unset CODEX_HOME COPILOT_HOME
    mkdir -p "$HOME/.config/opencode" "$HOME/.agents/skills/dear-lucy-core-principles" "$HOME/.claude/skills"
    printf 'personal opencode\n' > "$HOME/.config/opencode/AGENTS.md"
    cp "$HOME/.config/opencode/AGENTS.md" "$TEST_DIR/original.opencode"
    printf 'personal skill\n' > "$HOME/.agents/skills/dear-lucy-core-principles/SKILL.md"
    ln -s "$TEST_DIR/elsewhere" "$HOME/.claude/skills/dear-lucy-personal"
    bash "$ROOT/install.sh" > "$TEST_DIR/output" 2>&1
    bash "$ROOT/install.sh" --uninstall > "$TEST_DIR/output" 2>&1
    grep -Fq "Removed $HOME/.claude/skills/dear-lucy-core-principles" "$TEST_DIR/output"
    while IFS= read -r link; do
        case "$(readlink "$link")" in
            "$ROOT"/*) fail "Lucy link left after uninstall: $link" ;;
        esac
    done < <(find "$HOME" -type l)
    cmp "$HOME/.config/opencode/AGENTS.md" "$TEST_DIR/original.opencode"
    grep -Fqx 'personal skill' "$HOME/.agents/skills/dear-lucy-core-principles/SKILL.md"
    test "$(readlink "$HOME/.claude/skills/dear-lucy-personal")" = "$TEST_DIR/elsewhere"
    grep -Fq 'settings.json' "$TEST_DIR/output"
    # A block file that install.sh created is removed with the block.
    OPENCODE_CONFIG_DIR="$created_opencode" bash "$ROOT/install.sh" > "$TEST_DIR/output" 2>&1
    OPENCODE_CONFIG_DIR="$created_opencode" bash "$ROOT/install.sh" --uninstall > "$TEST_DIR/output" 2>&1
    test ! -e "$created_opencode/AGENTS.md"
    if bash "$ROOT/install.sh" --bogus > "$TEST_DIR/output" 2>&1; then
        fail "Accepted an unknown option"
    fi
}

# Feed the push hook a fake PreToolUse event and print its decision.
push_decision() {
    jq -nc --arg c "$1" --arg d "$2" --arg t "$3" \
        '{tool_input: {command: $c}, cwd: $d, transcript_path: $t}' |
        bash "$ROOT/hooks/block-push-to-main.sh" |
        jq -r '.hookSpecificOutput.permissionDecision'
}

assert_push() {
    local got
    got="$(push_decision "$2" "$3" "$4")"
    [ "$got" = "$1" ] || fail "push hook: '$2' in $3 gave '$got', expected '$1'"
}

test_push_hook() {
    local ws="$TEST_DIR/push-workspace" god="$TEST_DIR/god.jsonl" none="$TEST_DIR/none.jsonl"
    mkdir -p "$ws"
    git init --quiet -b main "$ws/on-main"
    git init --quiet -b feature "$ws/on-feature"
    printf '%s\n' '{"type":"user","message":{"content":"<command-name>/dear-lucy-god-mode</command-name>"}}' > "$god"
    : > "$none"
    # Session cwd is a workspace folder, not a repository.
    assert_push ask 'git -C on-main push' "$ws" "$god"
    assert_push ask "git -C $ws/on-main push" / "$god"
    assert_push ask 'git -C on-feature push' "$ws" "$none"
    assert_push allow 'git -C on-feature push' "$ws" "$god"
    assert_push ask 'cd on-feature && git push' "$ws" "$god"
    assert_push ask 'git push' "$ws" "$god"
    # Session cwd is the repository.
    assert_push ask 'git push' "$ws/on-main" "$god"
    assert_push ask 'git push origin main' "$ws/on-feature" "$god"
    assert_push allow 'git push' "$ws/on-feature" "$god"
}

tf_decision() {
    jq -nc --arg c "$1" '{tool_input: {command: $c}, cwd: "."}' |
        bash "$ROOT/hooks/block-terraform-apply.sh" |
        jq -r '.hookSpecificOutput.permissionDecision'
}

assert_tf() {
    local got
    got="$(tf_decision "$2")"
    [ "$got" = "$1" ] || fail "terraform hook: '$2' gave '${got:-none}', expected '$1'"
}

test_terraform_hook() {
    assert_tf ask 'terraform apply'
    assert_tf ask 'terraform apply -auto-approve'
    assert_tf ask 'terraform -chdir=infra apply'
    assert_tf ask 'terraform  apply'
    assert_tf ask 'cd infra && tofu apply tfplan'
    assert_tf deny 'terraform destroy'
    assert_tf deny 'tofu -chdir=x destroy'
    assert_tf '' 'terraform plan -out tfplan'
    assert_tf '' 'terraform-docs markdown .'
}

for test_case in test_workspace test_repository test_tracked_instructions_untouched test_subdirectory_and_git_file \
    test_invalid_input test_failures test_sourced_execution test_installation \
    test_agent_link_migration test_agent_profiles test_ground_rule_summaries \
    test_installation_conflicts test_uninstall test_push_hook test_terraform_hook; do
    "$test_case"
    printf 'PASS: %s\n' "$test_case"
done
