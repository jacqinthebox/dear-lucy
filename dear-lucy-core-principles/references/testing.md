---
name: testing
description: Testing principles. Loaded as part of dear-lucy-core-principles
  when writing or reviewing any tests or testable code.
---

# Testing

These principles apply to every codebase, every change.
AI must follow them. They are not optional.

## Test pyramid

Write more unit tests than integration tests.
Write more integration tests than end-to-end tests.
End-to-end tests are expensive, slow and fragile. Use them sparingly.

## Unit tests

Test one thing in isolation.
Fast, deterministic, no external dependencies.
If a unit test needs a database, it is not a unit test.

## Integration tests

Test how components work together.
Use real dependencies where practical, mocks where not.
Test the boundaries, not the internals.

## End-to-end tests

Test the full system from the user's perspective.
Use sparingly, maintain carefully.
Flaky e2e tests are worse than no tests.

## Contract tests

Test the agreement between a consumer and a provider.
Consumer-driven contracts prevent breaking changes.
Use for APIs and event-driven interfaces.

## Infrastructure tests

Every deployable unit has at minimum plan-level tests.
Test naming, structure and variable constraints before deploying.
Use apply-level tests only for critical integration scenarios.

## Test principles

Tests are code. Apply the same standards.
Tests must be readable, maintainable and fast.
A test that is never red is not trustworthy.
Test names describe what is being validated, not how.
No test is better than a wrong test.

## Shift left

Tests run on every commit, not before release.
Fail fast, fix fast.
The later a bug is found, the more it costs.

## Sources

| Claim                                   | Authority                                                             | Checked    |
|-----------------------------------------|-----------------------------------------------------------------------|------------|
| Test pyramid                            | https://martinfowler.com/articles/practical-test-pyramid.html         | 2026-07-28 |
| Flaky e2e tests are worse than no tests | https://martinfowler.com/articles/nonDeterminism.html                 | 2026-07-28 |
| Consumer-driven contract tests          | https://martinfowler.com/articles/consumerDrivenContracts.html        | 2026-07-28 |
| Shift left - tests on every commit      | https://dora.dev/capabilities/continuous-integration/ (DORA research) | 2026-07-28 |
