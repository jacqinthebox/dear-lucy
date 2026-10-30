---
name: security
description: Python security patterns. Loaded when reviewing
  or writing security-sensitive Python code.
---

# Python Security

These patterns prevent common vulnerabilities.
See OWASP Python Security Cheat Sheet for comprehensive coverage.

---

## Bandit configuration

```toml
# pyproject.toml
[tool.bandit]
exclude_dirs = ["tests", "venv", ".venv"]
skips = []

# Only skip with documented justification:
# skips = ["B101"]  # assert used for type narrowing only
```

Run: `bandit -r src/`

---

## SQL injection

Wrong:
```python
# Vulnerable to SQL injection
query = f"SELECT * FROM users WHERE id = {user_id}"
cursor.execute(query)
```

Right:
```python
# Parameterized query
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))

# SQLAlchemy
session.query(User).filter(User.id == user_id).first()
```

---

## Command injection

Wrong:
```python
# Vulnerable to command injection
import subprocess
subprocess.run(f"ls {user_input}", shell=True)
```

Right:
```python
# No shell, arguments as list
import subprocess
subprocess.run(["ls", user_input], shell=False)

# Or use shlex for complex commands
import shlex
subprocess.run(shlex.split(f"ls {shlex.quote(user_input)}"))
```

---

## Deserialization

Wrong:
```python
# Vulnerable to arbitrary code execution
import pickle
data = pickle.loads(untrusted_data)

import yaml
data = yaml.load(untrusted_data)
```

Right:
```python
# Use safe alternatives
import json
data = json.loads(untrusted_data)

import yaml
data = yaml.safe_load(untrusted_data)

# For complex types, use pydantic
from pydantic import BaseModel
class MyData(BaseModel):
    name: str
    value: int

data = MyData.model_validate_json(untrusted_data)
```

---

## Secrets handling

Wrong:
```python
# Secrets in code
API_KEY = "your-api-key-here"
DATABASE_URL = "postgres://user:password@host/db"
```

Right:
```python
# Environment variables
import os
API_KEY = os.environ["API_KEY"]

# Or pydantic-settings
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    api_key: str
    database_url: str

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## Path traversal

Wrong:
```python
# Vulnerable to path traversal
def read_file(filename):
    with open(f"/data/{filename}") as f:
        return f.read()
```

Right:
```python
# Validate path is within allowed directory
from pathlib import Path

def read_file(filename):
    base = Path("/data").resolve()
    target = (base / filename).resolve()

    if not target.is_relative_to(base):
        raise ValueError("Path traversal attempt")

    return target.read_text()
```

---

## Password hashing

Wrong:
```python
# Weak hashing
import hashlib
hashed = hashlib.md5(password.encode()).hexdigest()
```

Right:
```python
# Use bcrypt or argon2
import bcrypt

# Hash
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

# Verify
bcrypt.checkpw(password.encode(), hashed)
```

---

## Cryptographic randomness

Wrong:
```python
# Not cryptographically secure
import random
token = ''.join(random.choices('abcdef0123456789', k=32))
```

Right:
```python
# Cryptographically secure
import secrets
token = secrets.token_hex(32)
token = secrets.token_urlsafe(32)
```

---

## References

OWASP Cheat Sheet Series (no Python-specific sheet; the Sources table
maps each claim to its sheet):
https://cheatsheetseries.owasp.org/

Bandit documentation:
https://bandit.readthedocs.io/

## Sources

| Claim                                       | Authority                                                                                        | Checked    |
|---------------------------------------------|--------------------------------------------------------------------------------------------------|------------|
| SQL injection - parameterized queries       | https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html (OWASP) | 2026-07-28 |
| Command injection - no shell=True           | https://docs.python.org/3/library/subprocess.html#security-considerations (Python docs)          | 2026-07-28 |
| Deserialization - pickle unsafe, json safer | https://docs.python.org/3/library/pickle.html (Python docs warning)                              | 2026-07-28 |
| Deserialization - yaml.safe_load            | https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html (OWASP)          | 2026-07-28 |
| Secrets handling - environment variables    | https://12factor.net/config (Twelve-Factor App: Config)                                          | 2026-07-28 |
| Path traversal - validate resolved paths    | https://owasp.org/www-community/attacks/Path_Traversal (OWASP)                                   | 2026-07-28 |
| Password hashing - bcrypt/argon2, never MD5 | https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html (OWASP)         | 2026-07-28 |
| Cryptographic randomness - secrets module   | https://docs.python.org/3/library/secrets.html (Python docs)                                     | 2026-07-28 |
