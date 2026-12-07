---
name: dear-lucy-pseudonymize
description: >-
  Pseudonymize a customer folder and restore it. Load when the user asks to
  pseudonymize, anonymize, mask or redact customer files, to prepare a folder
  to share with a cloud agent or colleague, or to restore edits made on a
  pseudonymized copy. Handles markdown, text, code, docx, xlsx and pptx. Run
  it only with a local model.
---

# Pseudonymize

Swap every identifying value in a customer folder for a neutral token. Edits
made on the swapped copy come back with the real values. A script does the
work, deterministic and offline. The model only runs commands and proposes
names. Follow AGENTS.md for shared rules.

## Why a local model

The originals hold customer names, people, IDs and secrets. Reading them
sends their content to the model. Run this skill only on a local model. If
the active model is a cloud model, stop and tell the user. Never paste file
contents into a web search or any outbound query.

## Folder layout

```text
klant-a/
  originelen/    input, confidential, stays on the machine
  pseudo/        output, the only folder that may be shared
  depseudo/      pseudo/ reversed, compare with originelen/
  mapping.json   real -> fake, confidential, never copy it into pseudo/
  names.txt      forced names, one per line: Name or Name=Replacement
```

Folder names are flags: `--originals`, `--pseudo`, `--depseudo`.

## Run the script

`uv run` reads the dependencies from the script header. Behind a package
feed proxy, set the feed once as the default index in `~/.config/uv/uv.toml`.

```bash
S=~/dear-lucy/dear-lucy-pseudonymize/scripts/pseudo.py
uv run "$S" apply --dry-run klant-a
uv run "$S" apply klant-a
uv run "$S" restore klant-a
uv run "$S" verify klant-a
uv run "$S" show klant-a
```

| Command | Does |
| ------- | ---- |
| `apply` | Scan originelen, extend mapping.json, write pseudo/ |
| `apply --dry-run` | Scan and report only, write nothing |
| `restore` | Reverse the mapping on pseudo/, write depseudo/ |
| `verify` | Check the round trip and that no real value is left |
| `show` | List the mapping by category, real values masked |

`apply` and `restore` refuse to replace a non-empty folder. Add `--force`
after the user agreed. Every command prints a summary and the next command.
Repeat the summary to the user as printed.

## Procedure

Follow the steps in order. Do not skip one.

1. Confirm the model is local. Stop if it is not.
2. Run `apply --dry-run`. Report entities per category and skipped files.
3. Assisted scan. Read the text files in originelen/. List person, company,
   product and project names the scan missed. Append them to names.txt, one
   per line. Use `Name=Replacement` to choose a token. Do not edit
   originelen/.
4. Run `apply`, then `restore`, then `verify`.
5. Report the three summaries and the verify exit code. If verify exits 1,
   stop and show the findings. Do not edit pseudo/ by hand to make it pass.

## What may leave the machine

- Only pseudo/ may be shared.
- mapping.json, names.txt, originelen/ and depseudo/ stay local.
- Files the script skipped are not in pseudo/. The report lists them. PDFs
  and images are never copied, because they can leak data.
- Images inside Office files are not inspected. `verify` reports them.

## Bring edits back

After someone edits pseudo/, run `restore --force`. The result lands in
depseudo/. Compare it with originelen/ and merge by hand or with a diff.

## Limits

- Matching is exact and case-sensitive. A forced name in another spelling
  gets its own token and comes back unchanged.
- A value split over formatting runs in Word or PowerPoint flattens the
  formatting of that paragraph. The report counts these.
- openpyxl rewrites Excel charts and can lose images. The report says so.
- Comments, footnotes and text in unsupported parts of Office files stay
  as they are. `verify` flags a real value there as a leftover.
- PDF is out of scope.

## References

- `references/entities.md` lists what the scanner detects and the token shapes.
- `references/vomit.md` is a snippet for a Vomit bucket AGENTS.md.
