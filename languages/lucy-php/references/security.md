---
name: security
description: PHP security patterns. Loaded when reviewing
  or writing security-sensitive PHP code.
---

# PHP Security

These patterns prevent common vulnerabilities.
See OWASP PHP Security Cheat Sheet for comprehensive coverage.

---

## SQL injection

Wrong:
```php
// Vulnerable to SQL injection
$result = $pdo->query("SELECT * FROM users WHERE id = " . $_GET['id']);
```

Right:
```php
// Prepared statement
$stmt = $pdo->prepare("SELECT * FROM users WHERE id = ?");
$stmt->execute([$_GET['id']]);

// Named parameters
$stmt = $pdo->prepare("SELECT * FROM users WHERE email = :email");
$stmt->execute([':email' => $email]);
```

---

## Command injection

Wrong:
```php
// Vulnerable to command injection
$output = shell_exec("ping " . $_GET['host']);
```

Right:
```php
// Escape arguments
$host = escapeshellarg($_GET['host']);
$output = shell_exec("ping " . $host);

// Better: avoid shell entirely
// Use PHP native functions or libraries instead of shelling out
```

---

## Deserialization

Wrong:
```php
// Vulnerable to arbitrary code execution
$data = unserialize($_COOKIE['user_data']);
```

Right:
```php
// Use JSON for data interchange
$data = json_decode($_COOKIE['user_data'], true);

// Validate structure after decoding
if (!isset($data['id']) || !is_int($data['id'])) {
    throw new InvalidArgumentException('Invalid data');
}
```

---

## XSS

Wrong:
```php
// Outputs raw user input
echo $_GET['name'];
echo "<p>" . $user->bio . "</p>";
```

Right:
```php
// Escape output
echo htmlspecialchars($_GET['name'], ENT_QUOTES, 'UTF-8');
echo "<p>" . htmlspecialchars($user->bio, ENT_QUOTES, 'UTF-8') . "</p>";

// Use a templating engine (Twig escapes by default)
// {{ name }}  -- auto-escaped in Twig
```

---

## Secrets handling

Wrong:
```php
// Secrets in code
$apiKey = 'your-api-key-here';
$dbPassword = 'supersecret';
```

Right:
```php
// Environment variables
$apiKey = getenv('API_KEY') ?: throw new RuntimeException('API_KEY not set');

// Or via $_ENV after loading .env (e.g. vlucas/phpdotenv)
$apiKey = $_ENV['API_KEY'];
```

Never commit `.env`. Commit `.env.example` with placeholder values only.

---

## Password hashing

Wrong:
```php
// Weak hashing
$hash = md5($password);
$hash = sha1($password);
```

Right:
```php
// password_hash uses bcrypt by default
$hash = password_hash($password, PASSWORD_BCRYPT);

// Verify
if (password_verify($password, $hash)) {
    // authenticated
}

// Argon2 for higher security
$hash = password_hash($password, PASSWORD_ARGON2ID);
```

---

## Path traversal

Wrong:
```php
// Vulnerable to path traversal
$file = "/uploads/" . $_GET['filename'];
readfile($file);
```

Right:
```php
// Resolve and validate the path
$base = realpath('/uploads');
$target = realpath($base . '/' . $_GET['filename']);

if ($target === false || strncmp($target, $base, strlen($base)) !== 0) {
    http_response_code(400);
    exit('Invalid path');
}

readfile($target);
```

---

## Cryptographic randomness

Wrong:
```php
// Not cryptographically secure
$token = md5(rand());
$token = substr(str_shuffle('abcdef0123456789'), 0, 32);
```

Right:
```php
// Cryptographically secure
$token = bin2hex(random_bytes(32));
$token = base64_encode(random_bytes(32));
```

---

## References

OWASP PHP Security Cheat Sheet:
https://cheatsheetseries.owasp.org/cheatsheets/PHP_Configuration_Cheat_Sheet.html

OWASP SQL Injection Prevention:
https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html

PHP password_hash documentation:
https://www.php.net/manual/en/function.password-hash.php

## Sources

| Claim                                               | Authority                                                                                               | Checked    |
|-----------------------------------------------------|---------------------------------------------------------------------------------------------------------|------------|
| SQL injection - prepared statements                 | https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html (OWASP)        | 2026-07-28 |
| Command injection - escapeshellarg                  | https://www.php.net/manual/en/function.escapeshellarg.php (PHP manual)                                  | 2026-07-28 |
| Deserialization - never unserialize untrusted input | https://www.php.net/manual/en/function.unserialize.php (PHP manual warning)                             | 2026-07-28 |
| XSS - escape output                                 | https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html (OWASP) | 2026-07-28 |
| Secrets handling - environment variables            | https://12factor.net/config (Twelve-Factor App: Config)                                                 | 2026-07-28 |
| Password hashing - bcrypt/Argon2id, never MD5/SHA1  | https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html (OWASP)                | 2026-07-28 |
| Path traversal - validate resolved paths            | https://owasp.org/www-community/attacks/Path_Traversal (OWASP)                                          | 2026-07-28 |
| Cryptographic randomness - random_bytes             | https://www.php.net/manual/en/function.random-bytes.php (PHP manual)                                    | 2026-07-28 |
