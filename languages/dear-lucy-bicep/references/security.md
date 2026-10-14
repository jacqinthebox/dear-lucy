# Bicep security patterns

Security rules are non-negotiable. These patterns map to the dear-lucy ground
rules and the Azure Well-Architected security pillar.

---

## Secrets

- Mark every secret input with `@secure()`. Secure parameters are omitted from
  deployment logs and history.
- Never give a `@secure()` parameter a default value - the default is stored in
  the template in clear text (the linter's `secure-parameter-default` rule
  catches this).
- Never return a secret from an `output`. Outputs persist in deployment history
  unencrypted. The `outputs-should-not-contain-secrets` linter rule enforces
  this; keep it at `error`.
- Source secrets from Key Vault, either via an `existing` Key Vault resource and
  `getSecret()`, or a Key Vault reference in a `.bicepparam` file.

```bicep
resource kv 'Microsoft.KeyVault/vaults@2023-07-01' existing = {
  name: kvName
  scope: resourceGroup(kvResourceGroup)
}

module app 'br/public:avm/res/web/site:0.11.0' = {
  name: 'appDeployment'
  params: {
    name: appName
    appSettingsKeyValuePairs: {
      DbPassword: kv.getSecret('db-password')
    }
  }
}
```

---

## Identity

- Prefer managed identity (system- or user-assigned) over keys, SAS tokens, and
  connection strings for service-to-service auth.
- Grant least privilege with role assignments scoped to the narrowest resource,
  not the subscription.

---

## Secure defaults

- Prefer an Azure Verified Module: AVM resources ship secure-by-default settings
  (TLS versions, public-access disabled, diagnostic settings) that are easy to
  get wrong by hand.
- Disable public network access where the design allows; use private endpoints.
- Enable diagnostic settings and send logs to the Log Analytics workspace the
  platform provides.
- Enforce TLS 1.2 or higher and HTTPS-only on anything that terminates traffic.

---

## Validation

- Constrain inputs with decorators: `@allowed([...])`, `@minLength`,
  `@maxLength`, `@minValue`, `@maxValue`. Validation at the parameter boundary
  stops bad input before it reaches Azure.
- Add `@description` to every parameter and output so intent is explicit and
  auditable.

---

## Scanning

- Run the Bicep linter (`az bicep lint`) in pre-commit and CI; treat
  error-level rules as blocking.
- Run PSRule for Azure in CI for WAF-aligned security checks; block on High.
- If Checkov already scans your Terraform, point it at Bicep too so one IaC
  scanner covers both languages.
- Block the pipeline on High/Critical findings (CVSS >= 7.0), consistent with
  the dear-lucy SDLC gate.

---

## Supply chain

- Pin every AVM/registry module to an explicit version (`:x.y.z`). A floating
  reference is an unreviewed change waiting to happen.
- Verify the module exists and read its real parameters before use; do not
  invent parameter names (ground rule 5).
