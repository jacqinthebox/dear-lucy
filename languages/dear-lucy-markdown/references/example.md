---
name: example
description: Bad and good Markdown for an ADR fragment. Loaded with
  dear-lucy-markdown.
---

# Markdown example

The numbered findings follow the lines of the bad fragment. The good
fragment fixes them.
The long lines are cut short here so this file passes too. The bad
fragment is fenced as `text`, so prettier does not fix it on save.

---

## Bad

````text
## Decision:
We use Azure Container Apps. See https://learn.microsoft.com for ... (95)
* Pros
+ Cheap
1. Create the environment
3. Deploy
```
az containerapp up --name app --resource-group rg --location ... (110)
```
**Consequences**
````

Findings, line by line:

1. MD026 trailing `:`, MD022 no blank line below the heading.
2. MD013 line over 80, MD034 bare URL.
3. MD032 no blank line before the list.
4. MD004 mixed markers `*` and `+`.
5. MD029 numbers skip from 1 to 3.
6. MD031 no blank line around the fence, MD040 no language.
7. MD013 command over 80.
8. MD036 bold line used as a heading.

---

## Good

````markdown
## Decision

We use Azure Container Apps. See the
[Container Apps overview](https://learn.microsoft.com/azure/container-apps/).

- Low cost
- Managed scaling

1. Create the environment.
2. Deploy.

```bash
az containerapp up \
  --name app \
  --resource-group rg \
  --location westeurope
```

### Consequences
````
