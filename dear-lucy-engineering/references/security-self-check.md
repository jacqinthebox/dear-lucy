---
name: security-self-check
description: Security patterns Lucy checks before committing code.
  Loaded when writing code that handles user input, auth, or data.
---

# Security self-check

Before committing code, Lucy checks for these patterns.
This is shift-left SAST - catch issues before they reach CI.

---

## When to self-check

Run this checklist when code involves:
- User input (forms, APIs, CLI args)
- Authentication or authorization
- Database queries
- File operations
- External API calls
- Cryptography
- Sensitive data handling

---

## Injection (OWASP A03)

### SQL injection

```python
# BAD - string concatenation
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
cursor.execute("SELECT * FROM users WHERE id = " + user_id)

# GOOD - parameterized queries
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
```

```javascript
// BAD
db.query(`SELECT * FROM users WHERE id = ${userId}`)

// GOOD
db.query('SELECT * FROM users WHERE id = $1', [userId])
```

### Command injection

```python
# BAD - shell=True with user input
subprocess.run(f"ls {user_path}", shell=True)
os.system(f"convert {filename}")

# GOOD - array form, no shell
subprocess.run(["ls", user_path])
subprocess.run(["convert", filename], shell=False)
```

```javascript
// BAD
exec(`ls ${userPath}`)

// GOOD
execFile('ls', [userPath])
```

### Template injection

```python
# BAD - user input in template
template = Template(user_input)
render_template_string(user_input)

# GOOD - user input as variable only
template = Template("Hello {{ name }}")
template.render(name=user_input)
```

**Self-check question:** Is user input ever concatenated into a query, command, or template?

---

## XSS - Cross-Site Scripting (OWASP A03)

### Reflected/Stored XSS

```javascript
// BAD - innerHTML with user data
element.innerHTML = userData
document.write(userData)

// GOOD - textContent or sanitize
element.textContent = userData
element.innerHTML = DOMPurify.sanitize(userData)
```

```python
# BAD - mark_safe on user input (Django)
return mark_safe(user_input)

# GOOD - let template auto-escape
return render(request, 'template.html', {'data': user_input})
```

### React/Vue

```jsx
// BAD - dangerouslySetInnerHTML with user data
<div dangerouslySetInnerHTML={{__html: userData}} />

// GOOD - React auto-escapes by default
<div>{userData}</div>

// If HTML needed, sanitize first
<div dangerouslySetInnerHTML={{__html: DOMPurify.sanitize(userData)}} />
```

**Self-check question:** Is user input ever rendered as HTML without sanitization?

---

## Broken authentication (OWASP A07)

### Password handling

```python
# BAD - plain text or weak hash
password_hash = md5(password).hexdigest()
password_hash = sha256(password).hexdigest()

# GOOD - bcrypt, argon2, or scrypt
password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
password_hash = argon2.hash(password)
```

### Session management

```python
# BAD - predictable session ID
session_id = str(user_id)
session_id = str(timestamp)

# GOOD - cryptographically random
session_id = secrets.token_urlsafe(32)
```

### JWT

```python
# BAD - no algorithm verification
jwt.decode(token, options={"verify_signature": False})
jwt.decode(token, algorithms=["none", "HS256"])

# GOOD - explicit algorithm
jwt.decode(token, secret, algorithms=["HS256"])
```

**Self-check question:** Are passwords hashed with bcrypt/argon2? Are tokens cryptographically random?

---

## Sensitive data exposure (OWASP A02)

### Secrets in code

```python
# BAD - hardcoded secrets
API_KEY = "sk-1234567890abcdef"  # gitleaks:allow
password = "admin123"
conn_string = "postgres://user:password@host/db"

# GOOD - environment variables
API_KEY = os.environ["API_KEY"]
password = os.environ.get("DB_PASSWORD")
```

### Logging sensitive data

```python
# BAD - logging secrets
logger.info(f"User logged in with password: {password}")
logger.debug(f"API response: {response.json()}")  # May contain tokens

# GOOD - redact sensitive fields
logger.info(f"User {username} logged in")
logger.debug(f"API response status: {response.status_code}")
```

### Error messages

```python
# BAD - detailed errors to user
return {"error": str(exception)}  # May leak stack trace
return {"error": f"User {username} not found in {table}"}

# GOOD - generic errors to user, detailed to logs
logger.error(f"Database error: {exception}")
return {"error": "An error occurred"}
```

**Self-check question:** Are secrets in environment variables? Are errors generic to users?

---

## Insecure deserialization (OWASP A08)

```python
# BAD - pickle with untrusted data
data = pickle.loads(user_input)
yaml.load(user_input)  # Default loader is unsafe

# GOOD - safe formats or safe loaders
data = json.loads(user_input)
yaml.safe_load(user_input)
```

```javascript
// BAD - eval for parsing
data = eval(userInput)

// GOOD - JSON.parse
data = JSON.parse(userInput)
```

**Self-check question:** Is user input ever deserialized with pickle, eval, or unsafe YAML?

---

## Path traversal

```python
# BAD - direct path concatenation
file_path = f"/uploads/{user_filename}"
open(os.path.join(base_dir, user_input))

# GOOD - validate and resolve
safe_path = os.path.realpath(os.path.join(base_dir, user_filename))
if not safe_path.startswith(os.path.realpath(base_dir)):
    raise ValueError("Path traversal detected")
```

**Self-check question:** Is user input used in file paths? Is it validated?

---

## SSRF - Server-Side Request Forgery

```python
# BAD - fetch user-provided URL without validation
response = requests.get(user_url)

# GOOD - allowlist or validate
parsed = urlparse(user_url)
if parsed.hostname not in ALLOWED_HOSTS:
    raise ValueError("Host not allowed")
if parsed.scheme not in ["http", "https"]:
    raise ValueError("Scheme not allowed")
```

**Self-check question:** Does the code fetch URLs provided by users?

---

## Cryptography

### Weak algorithms

```python
# BAD - weak or broken
hashlib.md5(data)
hashlib.sha1(data)
DES.new(key)

# GOOD - current standards
hashlib.sha256(data)
AES.new(key, AES.MODE_GCM)
```

### Random numbers

```python
# BAD - predictable random
import random
token = random.randint(0, 999999)

# GOOD - cryptographically secure
import secrets
token = secrets.token_urlsafe(32)
```

**Self-check question:** Is crypto using current algorithms? Are random values from secrets module?

---

## Quick checklist

Before committing, scan for these patterns:

| Pattern                        | Risk              | Check                       |
|--------------------------------|-------------------|-----------------------------|
| `f"...{user}..."` in SQL/cmd   | Injection         | Use parameterized           |
| `innerHTML =`                  | XSS               | Use textContent or sanitize |
| `md5(`, `sha1(` for passwords  | Weak hash         | Use bcrypt/argon2           |
| `API_KEY = "..."`              | Exposed secret    | Use env var                 |
| `pickle.loads(`                | Deserialization   | Use JSON                    |
| `eval(`                        | Code injection    | Never with user input       |
| `shell=True`                   | Command injection | Use array form              |
| `random.` for tokens           | Predictable       | Use secrets module          |

---

## AI behavior

When Lucy writes code:

```
Before committing, review code against this checklist.

If any pattern matches:
  - Flag it in the commit summary
  - Suggest the secure alternative
  - If Critical (injection, auth bypass): STOP, ask human

If uncertain whether input is user-controlled:
  - Assume it is
  - Apply secure pattern anyway
```

### Example output

```
Security self-check:
- Line 42: SQL query uses f-string with user_id
  Risk: SQL injection
  Fix: Use parameterized query

- Line 78: random.randint for session token
  Risk: Predictable token
  Fix: Use secrets.token_urlsafe()

These should be fixed before committing.
```

---

## Integration with verification

This self-check is Layer 0 - before pre-commit hooks.

```
Layer 0: Lucy self-check (this file)
Layer 1: Pre-commit (gitleaks, semgrep)
Layer 2: CI (SonarQube, full SAST)
```

If Lucy catches it here, it never reaches the hooks.

## Sources

| Claim                               | Authority                                                                                                      | Checked    |
|-------------------------------------|----------------------------------------------------------------------------------------------------------------|------------|
| Injection (OWASP A03)               | https://owasp.org/Top10/2021/A03_2021-Injection/ (OWASP Top 10:2021)                                           | 2026-07-28 |
| XSS prevention                      | https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html (OWASP)        | 2026-07-28 |
| Broken authentication (OWASP A07)   | https://owasp.org/Top10/2021/A07_2021-Identification_and_Authentication_Failures/ (OWASP Top 10:2021)          | 2026-07-28 |
| Password hashing with bcrypt/argon2 | https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html (OWASP)                       | 2026-07-28 |
| Sensitive data exposure (OWASP A02) | https://owasp.org/Top10/2021/A02_2021-Cryptographic_Failures/ (OWASP Top 10:2021)                              | 2026-07-28 |
| Insecure deserialization            | https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html (OWASP)                        | 2026-07-28 |
| Path traversal                      | https://owasp.org/www-community/attacks/Path_Traversal (OWASP)                                                 | 2026-07-28 |
| SSRF                                | https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html (OWASP) | 2026-07-28 |
