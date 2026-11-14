---
name: dear-lucy-bicep
description: >-
  Bicep coding standards. Load when writing or reviewing Azure Bicep (.bicep)
  infrastructure code.
---

# Bicep

These rules apply to all Bicep code. Security rules are non-negotiable.
Everything else is guidance for developer happiness within guardrails.

Bicep and Terraform both target Azure; follow dear-lucy-core-governance for
naming and CIA tags the same way regardless of language.

---

## hard rules

Never hardcode secrets, keys, or connection strings in `.bicep` or
`.bicepparam` files. Mark secret inputs with `@secure()` and source them from
Key Vault references, never from plain parameters or outputs.
Never emit a secret through an `output` - outputs are stored in deployment
history in clear text.
Never pin a module or AVM reference to a floating tag; pin an explicit version.
Never ignore a linter or PSRule error of equivalent High severity (CVSS >= 7.0).
Prefer managed identity over keys and connection strings for resource auth.

---

## style

See dear-lucy-core-principles/references/linting.md for the general stance.
The Bicep linter is the baseline; configure it in `bicepconfig.json` and run
`az bicep lint` (or `bicep lint`) in pre-commit and CI. Use camelCase for
symbolic names, `@description` on every parameter and output, and decorators
(`@allowed`, `@minLength`, `@maxLength`) for input validation.

---

## tooling

### Bicep CLI / linter

```json
// bicepconfig.json
{
  "analyzers": {
    "core": {
      "enabled": true,
      "rules": {
        "no-hardcoded-env-urls": { "level": "error" },
        "secure-parameter-default": { "level": "error" },
        "outputs-should-not-contain-secrets": { "level": "error" }
      }
    }
  }
}
```

```bash
az bicep build --file main.bicep   # compile + validate
az bicep lint --file main.bicep    # lint against bicepconfig.json
```

### PSRule for Azure (security + WAF checks)

Microsoft's rule set for Azure IaC. Run in CI against the compiled template or
the `.bicep` directly. Treat High-severity failures as blocking.

### IaC scanning

Checkov supports Bicep; run it in CI alongside PSRule if you already use
Checkov for Terraform, so one scanner covers both languages.

### Deployment

```bash
az deployment group create \
  --resource-group rg-example \
  --template-file main.bicep \
  --parameters main.bicepparam
```

Prefer `.bicepparam` files over inline `--parameters` for repeatable inputs.

---

## project layout

```
infra/
├── main.bicep              # entry point / composition
├── main.bicepparam         # environment parameters (no secrets)
├── bicepconfig.json        # linter config
├── modules/
│   └── storage.bicep       # local modules
└── README.md
```

Compose from modules; keep `main.bicep` as the orchestration layer. For
multi-resource patterns, prefer an Azure Verified Module over hand-rolling.

---

## dependencies

### Azure Verified Modules (AVM) for Bicep

Pull curated modules from the public registry and pin the version:

```bicep
module vault 'br/public:avm/res/key-vault/vault:<latest-version>' = {
  name: 'vaultDeployment'
  params: {
    name: kvName
    tags: tags
  }
}
```

Always pin an explicit version (`:x.y.z`), never a floating reference. Check
the registry for the current version rather than hardcoding one from memory.

### Secrets

```bicep
@secure()
param adminPassword string

resource kv 'Microsoft.KeyVault/vaults@<api-version>' existing = {
  name: kvName
}
```

Reference secrets from Key Vault; never pass them as plain parameters or
outputs.

---

## full reference

See references/security.md for Bicep security patterns.
