---
name: api-design
description: API design principles. Loaded as part of dear-lucy-core-principles
  when designing, writing or reviewing any API.
---

# API Design

These principles apply to every API, every endpoint, every change.
AI must follow them. They are not optional.

## API first

Design the API before the implementation.
The API is a contract. Consumers depend on it.
Never expose internal implementation details.

## REST principles

Use HTTP methods correctly:
GET     read, never modify state
POST    create or trigger an action
PUT     replace a resource completely
PATCH   modify a resource partially
DELETE  remove a resource

Use HTTP status codes correctly:
2xx     success
3xx     redirection
4xx     client error, the caller did something wrong
5xx     server error, the service did something wrong

Resources are nouns, not verbs.
/users not /getUsers
/orders not /createOrder

## Versioning

Version every API from the start.
Use URL versioning for public APIs: /v1/users
Never break a published contract without a version bump.
Deprecate before removing.

## Consistency

Consistent naming across all endpoints.
Consistent error response format across all endpoints.
Consistent pagination across all endpoints.
Inconsistency is a bug.

## Error responses

Every error response includes:
a machine-readable error code
a human-readable message
enough context to debug without exposing internals

Never return a 200 with an error in the body.

## Security

Authenticate every request.
Authorise every action.
Validate every input.
Rate limit every endpoint.
Never expose internal IDs that can be enumerated.

## Documentation

Every API is documented before it is used.
Documentation is generated from code where possible.
An undocumented API is an unusable API.

## Sources

| Claim                             | Authority                                                                                                                              | Checked    |
|-----------------------------------|----------------------------------------------------------------------------------------------------------------------------------------|------------|
| API first                         | https://www.oreilly.com/library/view/beyond-the-twelve-factor/9781492042631/ch02.html (Beyond the Twelve-Factor App, Ch. 2: API First) | 2026-07-28 |
| HTTP methods                      | https://www.rfc-editor.org/rfc/rfc9110.html (RFC 9110: HTTP Semantics, Section 9)                                                      | 2026-07-28 |
| HTTP status codes                 | https://www.rfc-editor.org/rfc/rfc9110.html (RFC 9110: HTTP Semantics, Section 15)                                                     | 2026-07-28 |
| Resources are nouns (REST)        | https://ics.uci.edu/~fielding/pubs/dissertation/rest_arch_style.htm (Fielding dissertation, Chapter 5: REST)                           | 2026-07-28 |
| Version bump on breaking change   | https://semver.org/ (Semantic Versioning 2.0.0)                                                                                        | 2026-07-28 |
| Machine-readable error responses  | https://www.rfc-editor.org/rfc/rfc9457.html (RFC 9457: Problem Details for HTTP APIs)                                                  | 2026-07-28 |
| Security                          | https://owasp.org/API-Security/ (OWASP API Security Top 10, 2023 edition)                                                              | 2026-07-28 |
| Documentation generated from code | https://spec.openapis.org/oas/latest.html (OpenAPI Specification, latest version)                                                      | 2026-07-28 |
