# Formats and render commands

## Vomit

Slides are split on a line with only `---`; notes start after a line with
only `???` (verified: vomit-vnext `src/renderer/js/slideParser.js`).
Front matter keys: `type`, `title`, `created`, `modified`, `draft`, `tags`
(verified: vomit-vnext README "Buckets"), and `theme` (`default`, `dark`,
`catppuccin`, `nord`, `solarized`, `light`) and `font-size`, read by
presenter view (verified: `src/renderer/js/presentation.js`).

```markdown
---
type: presentation
title: Landing zone PoC
created: 2026-11-08
modified: 2026-11-08
draft: true
tags: [poc]
theme: light
---

# Landing zone PoC

???
Who is in the room, what we decide today.

---

## Hub and spoke keeps traffic inspectable

- All egress passes the firewall in the hub
- Spokes peer to the hub only

???
Verified: modules/hub/firewall.tf lines 10-40.
Inferred: spoke count stays below 10.
```

A deck with a single slide exports as a portrait document, not a slide
(verified: `pdf-export.html`, `isDocumentExport`).

### Render

Vomit has no export command, so the agent cannot render it. The user checks
the slides in Vomit, or exports with File > Export to PDF... The PDF page
clips overflow without warning, so every slide needs a look.

## Marp

Front matter starts with `marp: true`. HTML comments are speaker notes,
except directive comments such as `<!-- _class: section -->` or
`<!-- _paginate: false -->`. Keep directives out of notes when converting.

```markdown
---
marp: true
paginate: true
---

## Hub and spoke keeps traffic inspectable

- All egress passes the firewall in the hub

<!-- Verified: modules/hub/firewall.tf lines 10-40. -->
```

### Render

Flags verified with `marp --help` and a test render (marp-cli 4.5.1):

```bash
marp --no-stdin --images png -o out/deck.png deck.md   # one PNG per slide
marp --no-stdin --pdf -o deck.pdf deck.md
marp --no-stdin --notes -o notes.txt deck.md          # notes check
```

- `--no-stdin`: without a terminal, marp waits for stdin and hangs. The
  flag is not in `--help`; marp's own message names it, and a run with it
  works. `</dev/null` works too.
- `--allow-local-files` only when the deck shows local images.
- Do not use `--pptx`: it makes image-only slides that cannot be edited.
  `--pptx-editable` is marked experimental; unverified, do not use.

## Not mixing

Marp shows `???` and the notes below it as slide text (verified: test
render). Vomit passes `<!-- -->` through as HTML, so the notes are hidden
and lost (inferred). One deck, one syntax. To convert,
rewrite every note and drop or translate Marp directives.
