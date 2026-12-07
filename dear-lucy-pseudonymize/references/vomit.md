# Vomit snippet for pseudonymizing

Vomit has no skills. It inlines the bucket root `AGENTS.md` into the system
prompt. Paste the block below into that file. Replace `<path>` with the
folder that holds `dear-lucy` on this machine.

Vomit starts its `bash` tool with a bare shell without `uv` on the PATH, so
the block uses the full path. A machine behind a package feed proxy sets the
feed once in `~/.config/uv/uv.toml`, see `SKILL.md`.

The model cannot see which model it is. Step 0 asks the user. A document
open in the editor is in the prompt before step 0, so pick the local model
before opening the bucket.

The `bash` tool stops after 60 seconds. For a large folder, run the commands
in a terminal and let the agent read the summary.

## Block to paste

```markdown
## Pseudonymize a customer folder

Step 0, before any tool call: ask "Is the active model local?" and wait.
Run the steps only after the user answers yes. On a cloud model, stop.
Never send file contents to the web.

The script is `<path>/dear-lucy/dear-lucy-pseudonymize/scripts/pseudo.py`.
A customer root holds originelen/, names.txt and, after apply, pseudo/,
depseudo/ and mapping.json. Only pseudo/ may be shared.

Every command uses the full uv path:

~~~bash
~/.local/bin/uv run <script> <command> <root>
~~~

Run these steps in order and repeat each summary as printed:

1. `apply --dry-run <root>`
2. Read the text files in originelen/. Append person, company, product and
   project names the scan missed to names.txt, one per line, or
   `Name=Replacement`. Do not edit originelen/.
3. `apply <root>`
4. `restore <root>`
5. `verify <root>`

If verify exits 1, stop and show the findings. Add `--force` to apply or
restore only after the user agreed.
```
