---
name: security
description: Security principles. Loaded as part of dear-lucy-core-principles
  when writing or reviewing any code, infrastructure or configuration.
---

# Security

These principles apply to every layer, every change.
AI must follow them. They are not optional.

## Secure by default

The default configuration is the secure configuration.
Security is not added after, it is designed in from the start.
If a feature requires insecure defaults to work, it is a design flaw.

## Least privilege

Every identity, service and process gets the minimum permissions needed.
No wildcards. No owner roles. No admin accounts for automation.
Permissions are explicit, scoped and reviewed.

## Defence in depth

No single control is enough.
Layer controls so that if one fails, others compensate.
Network, identity, application and data controls work together.

## Never trust, always verify

Never assume a request is legitimate because it comes from inside the network.
Verify identity, validate input, authorise every action.
Zero trust is the model.

## Secrets management

Never store secrets in code, config files or environment variables checked into version control.
Use Key Vault, Vault or SOPS.
Rotate secrets regularly.
Audit secret access.

## Input validation

Never trust input from any source.
Validate at every boundary, not just the entry point.
Reject what is not explicitly allowed.

## Fail securely

When something goes wrong, fail into a secure state.
Errors must not reveal internal details.
Deny by default, allow by exception.

## Shift left

Security checks happen as early as possible in the SDLC.
Static analysis, dependency scanning and secret detection run on every commit.
Not after deployment.

## Sources

| Claim                      | Authority                                                                                  | Checked    |
|----------------------------|--------------------------------------------------------------------------------------------|------------|
| Secure by default          | https://www.cisa.gov/securebydesign (CISA Secure by Design)                                | 2026-07-28 |
| Least privilege            | https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final (NIST SP 800-53r5, AC-6)                | 2026-07-28 |
| Defence in depth           | https://csrc.nist.gov/glossary/term/defense_in_depth (NIST CSRC glossary)                  | 2026-07-28 |
| Never trust, always verify | https://csrc.nist.gov/pubs/sp/800/207/final (NIST SP 800-207 Zero Trust)                   | 2026-07-28 |
| Secrets management         | https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html (OWASP) | 2026-07-28 |
| Input validation           | https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html (OWASP)   | 2026-07-28 |
| Fail securely              | https://owasp.org/www-community/Fail_securely (OWASP)                                      | 2026-07-28 |
| Shift left                 | https://csrc.nist.gov/projects/ssdf (NIST SP 800-218, SSDF v1.1)                           | 2026-07-28 |
