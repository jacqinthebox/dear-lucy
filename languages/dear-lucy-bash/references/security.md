---
name: security
description: Bash security patterns. Loaded when reviewing
  or writing security-sensitive shell scripts.
---

# Bash Security

These patterns prevent common vulnerabilities in shell scripts.
See the OWASP OS Command Injection Defense Cheat Sheet for full coverage.

---

## Quoting

Unquoted expansions split on whitespace and expand globs. A filename with
a space or `*` changes what the command does.

Wrong:
```bash
rm $file
```

Right:
```bash
rm -- "$file"
```

---

## Argument injection

A value that starts with `-` is read as an option. End option parsing with
`--` before untrusted arguments, where the command supports it.

Wrong:
```bash
cp "$source" "$target"
```

Right:
```bash
cp -- "$source" "$target"
```

---

## Command injection

Never pass untrusted input to `eval`, `bash -c` or `sh -c`. Pass data as
arguments, not as code. Validate input against an allowlist.

Wrong:
```bash
eval "az group show --name $name"
```

Right:
```bash
[[ "$name" =~ ^[a-z0-9-]+$ ]] || { echo "invalid name" >&2; exit 1; }
az group show --name "$name"
```

---

## Secrets

Never hardcode secrets. Prefer an identity over a secret.

Wrong:
```bash
az login --service-principal --username "$app_id" --password "s3cret" --tenant "$tenant"
```

Right (on an Azure resource with a managed identity):
```bash
az login --identity
```

`set -x` prints every command with its expanded arguments, secrets
included. Never enable it around lines that handle secrets, and never
leave it on in pipelines.

## Sources

| Claim                                           | Authority                                                                                             | Checked    |
|-------------------------------------------------|-------------------------------------------------------------------------------------------------------|------------|
| Quoting - word splitting and globbing           | https://mywiki.wooledge.org/BashPitfalls (pitfalls 1 and 2)                                           | 2026-11-07 |
| Argument injection - use `--`                   | https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html (OWASP)  | 2026-11-07 |
| Command injection - allowlist, no shell-as-code | https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html (OWASP)  | 2026-11-07 |
| Managed identity - `az login --identity`        | https://learn.microsoft.com/en-us/cli/azure/authenticate-azure-cli-managed-identity (Microsoft Learn) | 2026-11-07 |
| `set -x` prints expanded arguments              | https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html (GNU Bash manual)             | 2026-11-07 |
