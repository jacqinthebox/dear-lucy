---
name: security
description: >-
  TypeScript and Backstage security patterns. Loaded by
  dear-lucy-typescript when writing or reviewing TypeScript code.
---

# TypeScript security

## Input boundaries

Validate data at the boundary:

- HTTP request bodies
- query parameters
- scaffolder template parameters
- catalog entity metadata and annotations
- environment variables
- JSON, YAML and webhook payloads

Prefer schema validation close to the boundary. Do not pass unknown data
deep into business logic and validate it later.

## Unsafe execution

Do not use `eval()` or `new Function()` with untrusted input.

Do not pass unvalidated strings into `child_process.exec`,
`execFile`, `spawn` or shell scripts. Prefer argument arrays and fixed
commands. If user input becomes an argument, validate and constrain it
first.

## Secrets

Never put tokens, client secrets, private keys or webhook secrets in
source code, frontend bundles, templates or generated docs.

Frontend code is public to the browser. Anything the frontend can read is
not a secret.

## Backstage

Treat Backstage catalog data as external input. Validate annotations and
spec fields before using them to build URLs, file paths, commands or API
requests.

Use Backstage identity and permission APIs for authorization. Do not
replace them with string comparisons against display names, emails or
groups unless the project has an explicit compatibility reason.

Keep backend integrations in backend packages or backend modules. Do not
put privileged calls or tokens in frontend plugins.

## Dependency risk

Keep the lockfile committed and review dependency changes. High and
critical dependency findings follow dear-lucy security gates.

Prefer maintained packages already used in the repo. Add a new dependency
only when it removes more risk or complexity than it adds.
