---
name: clean-code
description: Clean code principles. Loaded as part of dear-lucy-core-principles
  when writing or reviewing any code.
---

# Clean Code

These principles apply to every language, every file, every change.
AI must follow them. They are not optional.

## KISS

Keep It Simple.
The simplest solution that works is the right solution.
Complexity must be justified, simplicity is the default.

## YAGNI

You Aren't Gonna Need It.
Do not add functionality until a real use case requires it.
Do not generalise until a second real use case forces you to.
Do not add parameters, flags or options for imagined future needs.

## DRY

Don't Repeat Yourself.
Every piece of knowledge has a single authoritative representation.
Extract on the third occurrence, not the second. Two copies are cheaper
than the wrong abstraction.

## SOLID

A review lens, not a writing rule. Apply it to code that already has
several implementations. Do not write interfaces or layers up front to
satisfy it; that conflicts with KISS and YAGNI.

Single Responsibility: one class, one function, one reason to change.
Open/Closed: open for extension, closed for modification.
Liskov Substitution: subtypes must be substitutable for their base types.
Interface Segregation: no client should depend on methods it does not use.
Dependency Inversion: depend on abstractions, not concretions.

## Readability

Code is read more than it is written.
Names must reveal intent.
Functions do one thing.
Comments explain why, not what.
Comment format: `# fact: reason`, one line.
No clever code. Obvious code.

## Sources

| Claim       | Authority                                                                                                                                                       | Checked    |
|-------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|------------|
| SOLID       | https://www.informit.com/store/agile-software-development-principles-patterns-and-9780135974445 (Agile Software Development, 2002)                              | 2026-07-28 |
| DRY         | https://www.informit.com/store/pragmatic-programmer-your-journey-to-mastery-20th-anniversary-9780135957059 (The Pragmatic Programmer, 20th Anniversary Edition) | 2026-07-28 |
| YAGNI       | https://martinfowler.com/bliki/Yagni.html (Martin Fowler bliki: Yagni)                                                                                          | 2026-07-28 |
| DRY, rule 3 | https://martinfowler.com/books/refactoring.html (Refactoring, 2nd ed., 2018, ch. 2: Rule of Three)                                                              | 2026-11-07 |
| Readability | https://www.oreilly.com/library/view/clean-code-a/9780136083238/ (Clean Code, 2008)                                                                             | 2026-07-28 |
