# Detection table

The scanner is a port of the Vomit scanner. Each category has a token shape
with a counter. Tokens stay stable across runs because the counter starts
above the highest token in mapping.json.

## Categories and token shapes

- `email`: `user001@example.com`
- `ip`: `10.254.0.2`
- `uuid`: `00000000-0000-4000-8000-000000000001`
- `azureResourceId`: `/subscriptions/<GUID>/resourceGroups/rg-example-1/...`
- `awsArn`: `arn:aws:service:region:000000000000:resource/example-1`
- `awsAccount`: `000000000001`
- `url`: `https://example1.invalid`
- `domain`: `example1.internal`
- `cidr`: `10.254.1.0/24`
- `adoOrg`: `ado-org-001`
- `adoProject`: `ado-project-001`
- `adoRepo`: `ado-repo-001`
- `adoPipeline`: `ado-pipeline-001`
- `serviceConnection`: `service-connection-001`
- `variableGroup`: `variable-group-001`
- `connectionString`: `FAKE_CONNECTION_STRING_0001`
- `database`: `database_001`
- `package`: `example.package001`
- `namespace`: `Example.App001`
- `k8sNamespace`: `namespace-001`
- `customer`: `Customer-001`
- `dockerImage`: `registry.example.invalid/app/image-001:latest`
- `registry`: `registry001.example.invalid`
- `keyVault`: `kv-example-001`
- `storageAccount`: `stexample001`
- `secret`: `FAKE_SECRET_0001`
- `resource`: `resource-001`

## What is detected

- Email, IPv4, CIDR, UUID, URL, public and internal domains.
- Azure resource IDs, AWS ARNs and account IDs, Key Vault and storage hosts.
- Secrets: password, token and key assignments, JWTs, private keys.
- Connection strings, database names, user names.
- Azure DevOps org, project, repo, pipeline, service connection, variable
  group, from URLs and Terraform `azuredevops_` blocks.
- Docker images and registries, Kubernetes names, namespaces and hosts.
- .NET namespaces and packages, Python package and settings names.
- Forced names from `names.txt`, plus each other spelling found in the files.

## Skip rules

A value never enters the mapping when it:

- is shorter than 3 characters or longer than 1000 (secrets 10000).
- is a structural word such as `name`, `metadata` or `spec`.
- holds `${`, or starts with `var.`, `local.` or `data.`.
- is a keyword such as `true`, `main` or `prod`.
- starts with `example`, `fake`, `placeholder`, `changeme`, `redacted`
  or `dummy`.
- already looks like one of its own tokens.

## Replacement rules

- Longest value first, so a URL goes before its domain.
- Token-like values need a boundary: no letter, digit, `_`, `-` or `.`
  next to them. A dot that ends a sentence is allowed.
- Forced names use letter and digit boundaries.
- A new token must not occur in the originals, or restore would change it.
- File and folder names get the same mapping.

## Office files

- docx and pptx: every paragraph in every XML part, including tables, notes,
  headers and footers, plus hyperlink targets and core properties.
- xlsx: string cells, formulas as text, comments, link targets, sheet names
  and core properties.

## Source

Vomit file `src/renderer/js/features/terminal.js`: `scanIacPseudoEntities`,
`createPseudoReplacement`, `shouldSkipPseudoEntity`,
`applyPseudoMappingToContent`.
