---
name: dear-lucy-presentation
description: >-
  Slide deck rules for customer explanations. Load when writing, splitting,
  rendering or reviewing slides, a deck, a presentation or speaker notes.
  Vomit or Marp markdown first, PDF output; hands .pptx to the pptx skill.
---

# Presentations

A deck explains a proof of concept or a decision to people who were not in
the room. Follow dear-lucy-core-principles for shared rules. Writing style
is AGENTS.md "Writing style": no em dashes, no emojis, no dramatics. Mode
is ground rule 4; no mode means sketch.

References:

- `references/formats.md`: Vomit and Marp syntax, render commands.
- `references/style.md`: house style for .pptx only.

## Format

One markdown file per deck is the source of truth.

- Vomit: `---` between slides, notes after a `???` line. Vomit is a private
  app; default to it only when the user uses it (they say so, or give a
  Vomit checkout).
- Marp: `---` between slides, notes in `<!-- -->`. Default for everyone
  else.
- Never mix the two note syntaxes in one deck. Each format loses or shows
  the other's notes. To convert, rewrite every note.

## Before writing

1. Read the source material: the PoC repo, `usecase.md`, ADRs, notes.
2. Ask one round, at most three questions, each with a default. Skip what
   the request answers:
   - Audience. Default: customer technical lead.
   - Length. Default: 10 slides.
   - Format. Default: Vomit or Marp as above, PDF, no .pptx.
3. Show an outline, one line per slide: the title that states its message.
   Write the deck only after the user approves the outline.

## Slides

- Title slide, then one message per slide, then a closing slide with the
  ask or next step.
- The slide title states the message, not the topic.
- For .pptx, apply `references/style.md` unless the user gives another
  style. Markdown decks keep the Vomit or Marp default theme.
- Every content slide has speaker notes: what is said, plus sources.
- Label each claim in the notes "Verified: <path or URL>" or "Inferred".
  No labels on the slides. In exact mode, leave unverified claims out and
  draw no connections from reference architectures.
- Decks can hold customer data. Keep them in the project repo or
  `local-docs/`, never in the dear-lucy repo. Never send their content in
  web queries (ground rule 13).

## Overflow

Never cram. Never shrink text to make content fit.

A slide is dense when it has any of:

- more than 6 bullets or table rows;
- a bullet longer than 2 lines;
- content above about 80% of the slide height.

Split a dense slide into parts:

- Number every part in the title: "Title (1/3)", "Title (2/3)",
  "Title (3/3)".
- Tables repeat their header row on every part.
- Notes follow their content: each part carries the notes for its own
  bullets or rows.

## Output

PDF first: Vomit through its File > Export to PDF..., Marp with `--pdf`. Commands are in `references/formats.md`.

Editable .pptx only when the user asks, after the markdown deck is
approved. Hand it to the `pptx` skill (anthropic-skills:pptx) and do not
repeat its rules. Ask for the user's PowerPoint template, or look for one in
the project and confirm it. Never copy a personal template into a shared
repo. `references/style.md` says how to apply the house style there.

## Done means rendered

Render every slide to images and look at each one before reporting.
Split what is dense, re-render the changed slides, stop.

- Marp: `--images png`. .pptx: the pptx skill's QA.
- Vomit cannot be rendered by the agent. Hand the visual check to the
  user: open the deck in Vomit and look at every slide. Do not call a
  Vomit deck verified until the user has done so.
- If a render tool is missing (no marp, no Vomit checkout, no LibreOffice
  for .pptx), say which one and do not call the deck verified.
- A .pptx is final only after the human opens it in PowerPoint. Hand that
  step over; LibreOffice renders are an approximation.
- Report: file paths, slide count, slides split or changed after render,
  number of Inferred claims in the notes, and what was not rendered.
