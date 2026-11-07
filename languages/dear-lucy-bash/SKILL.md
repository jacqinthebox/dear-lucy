---
name: dear-lucy-bash
description: >-
  Bash coding standards. Load when writing or reviewing Bash or shell
  scripts (.sh).
---

# Bash

Readability over cleverness. A script is read by someone in a hurry,
often during an incident.

---

## hard rules

Start every script with:

```bash
#!/usr/bin/env bash
set -euo pipefail

if ((BASH_VERSINFO[0] < 5)); then
  echo "requires Bash 5, found ${BASH_VERSION}" >&2
  exit 1
fi
```

Exception: scripts that must run on stock macOS Bash 3.2 before anything
is installed, such as dear-lucy's own `install.sh` and `init.sh`, keep
`#!/bin/bash` and skip the version check.

ShellCheck clean. Fix the finding; disable a check only with a
`# shellcheck disable=SCxxxx` line plus the reason.
Quote every expansion: `"$var"`, `"$@"`.
Loop over CLI output line by line, never with `for x in $(...)`:

```bash
while IFS= read -r group; do
  echo "${group#rg-}"
done < <(az group list --query "[].name" --output tsv)
```

Never put secrets in the script or on the command line. Read them from
Key Vault, Vault or the environment.

---

## style

See dear-lucy-core-principles/references/linting.md. shfmt formats.

- Long flags (`--resource-group`, not `-g`) where the tool supports them
  on every target platform.
- Named variables. No `$1` deep in the script; assign it at the top.
  Required positionals fail with a usage line:
  `resource_group="${1:?usage: script.sh <resource-group>}"`.
- Small functions, one job each, `local` variables. A `main` function
  called at the bottom.
- `[[ ]]` for tests.
- Builtins over sed and awk: parameter expansion (`${var%.*}`,
  `${var//a/b}`) before piping to another process.
- jq for JSON. Never grep or sed JSON.
- Azure CLI: `--query` with `--output tsv` to get values. Never parse
  table output.

```bash
resource_group_id="$(az group show \
  --name "$resource_group" \
  --query id \
  --output tsv)"
```

---

## portability

Target macOS and WSL (Ubuntu). If a script needs one, say which in the
header comment.

Require Bash 5. macOS ships `/bin/bash` 3.2; install Bash 5 with
Homebrew so `#!/usr/bin/env bash` finds it. The version check in the
header fails fast otherwise.

BSD tools on macOS differ from GNU on WSL. Known traps:

- `sed -i` needs a suffix argument on BSD (`sed -i ''`).
- `date -d` does not exist on BSD.
- `readlink -f` and `grep -P` are missing on older macOS releases.

Prefer builtins to avoid them.

---

## full reference

See references/security.md for Bash security patterns.
