---
name: dear-lucy-php
description: >-
  PHP coding standards. Load when writing or reviewing PHP code.
---

# PHP

These rules apply to all PHP code. Security rules are non-negotiable.
Everything else is guidance for developer happiness within guardrails.

---

## hard rules

Never commit secrets or credentials to code.
Never use `eval()`, `shell_exec()`, `exec()`, `passthru()`, or `system()` with untrusted input.
Never use `unserialize()` on untrusted input.
Never use `md5()` or `sha1()` for password hashing.
Never ignore PHPStan errors at level >= high.
Never suppress errors with `@` operator in production code.

---

## style

See dear-lucy-core-principles/references/linting.md for general style.
PSR-12 is the baseline. PHP-CS-Fixer handles formatting.

---

## tooling

### PHP-CS-Fixer (formatting)

```php
// .php-cs-fixer.php
<?php
$finder = PhpCsFixer\Finder::create()
    ->in(__DIR__ . '/src')
    ->in(__DIR__ . '/tests');

return (new PhpCsFixer\Config())
    ->setRules([
        '@PSR12' => true,
        'strict_param' => true,
        'array_syntax' => ['syntax' => 'short'],
    ])
    ->setFinder($finder);
```

### PHPStan (static analysis)

```neon
# phpstan.neon
parameters:
    level: 8
    paths:
        - src
```

Run: `vendor/bin/phpstan analyse`

### PHPUnit (testing)

```xml
<!-- phpunit.xml -->
<phpunit bootstrap="vendor/autoload.php" colors="true">
    <testsuites>
        <testsuite name="Application Test Suite">
            <directory suffix="Test.php">./tests</directory>
        </testsuite>
    </testsuites>
    <source>
        <include>
            <directory suffix=".php">./src</directory>
        </include>
    </source>
</phpunit>
```

---

## project layout

```
myproject/
├── composer.json
├── composer.lock
├── phpstan.neon
├── phpunit.xml
├── .php-cs-fixer.php
├── src/
│   └── MyPackage/
│       └── MyClass.php
├── tests/
│   └── MyClassTest.php
└── README.md
```

---

## dependencies

```bash
# Install
composer install

# Add dependency
composer require vendor/package

# Add dev dependency
composer require --dev vendor/package
```

Pin versions in composer.json:
```json
{
    "require": {
        "php": "^8.2",
        "vendor/package": "^1.5"
    }
}
```

composer.lock is the source of truth. Commit it.

---

## full reference

See references/security.md for PHP security patterns.
