---
name: dear-lucy-typescript
description: >-
  TypeScript coding standards. Load when writing or reviewing TypeScript,
  JavaScript, React, Node.js or Backstage code.
---

# TypeScript

These rules apply to TypeScript and JavaScript code. Security rules are
non-negotiable. Everything else is guidance for developer happiness
within guardrails.

---

## hard rules

Never commit secrets or credentials to code.
Never use `eval()` or `new Function()` with untrusted input.
Never use `child_process` with unvalidated input.
Never disable type checking with `any`, `@ts-ignore` or `skipLibCheck`
without a documented reason.
Never trust frontend input, catalog metadata, scaffolder parameters or
request bodies without validation.
Never ignore high or critical dependency findings.

---

## style

See dear-lucy-core-principles/references/linting.md for general style.
Use TypeScript strict mode unless the project has an explicit migration
reason not to.

Prefer small typed functions, explicit boundaries and project-local
conventions over framework invention. In Backstage, follow Backstage
package, plugin and backend-module patterns already present in the repo.

---

## tooling

### TypeScript

```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true
  }
}
```

Use the project's existing `tsconfig.json` hierarchy. Do not introduce a
new compiler setup when the repo already has one.

### ESLint with typescript-eslint

Use the repo's existing ESLint config first. For new projects, prefer the
current typescript-eslint flat config pattern.

```js
// eslint.config.mjs
import eslint from '@eslint/js';
import tseslint from 'typescript-eslint';

export default tseslint.config(
  eslint.configs.recommended,
  tseslint.configs.recommended,
);
```

### Testing

Use the project's runner. For Backstage, prefer the test commands already
defined in `package.json` or workspace scripts.

```bash
yarn test
yarn tsc
yarn lint
```

Do not add a new test runner unless the project has none and the human
approves the choice.

---

## project layout

Follow the existing framework layout.

### Backstage

```
backstage-app/
├── packages/
│   ├── app/
│   └── backend/
├── plugins/
│   └── my-plugin/
├── app-config.yaml
├── catalog-info.yaml
├── package.json
└── yarn.lock
```

Keep frontend plugin code, backend plugin code and backend modules in
their established package boundaries. Do not move code across Backstage
packages just to make a local import shorter.

### Generic library or service

```
my-service/
├── src/
├── tests/
├── package.json
├── tsconfig.json
└── yarn.lock
```

---

## dependencies

Use the package manager already locked in the repository. For Backstage,
that is usually Yarn.

```bash
# Install
yarn install --immutable

# Add runtime dependency
yarn add package-name

# Add development dependency
yarn add --dev package-name
```

Commit the lockfile. Do not mix `npm`, `pnpm` and `yarn` in one project
unless the repository already does.

---

## Backstage rules

Keep configuration in Backstage config files or environment variables,
not hardcoded in plugins.

Validate scaffolder inputs and backend request bodies at the boundary.
Treat catalog entities as external input unless the code has verified
their shape.

Use Backstage identity and permission APIs rather than ad hoc role checks
when authorization is required.

---

## full reference

See references/security.md for TypeScript and Backstage security patterns.
