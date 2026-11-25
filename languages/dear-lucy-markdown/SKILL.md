---
name: dear-lucy-markdown
description: >-
  Markdown writing standards. Load when writing or reviewing Markdown
  files (.md), such as ADRs, READMEs, runbooks and docs.
---

# Markdown

Every Markdown file passes the editor checks with zero diagnostics.
The editor is LazyVim with the markdown extra. It runs markdownlint-cli2
with default rules and the marksman language server. On save, conform
runs prettier, then markdownlint-cli2 `--fix` if issues remain.

Rule docs: <https://github.com/DavidAnson/markdownlint/tree/main/doc>.

---

## hard rules

Line length is 80 characters (MD013). It applies to prose, headings,
code blocks and tables.

- Wrap prose at 80. Break at a space.
- A line may exceed 80 only when it has no space after column 80, such
  as one long URL. A standalone line with only a link is also exempt.
- Split long shell commands in code blocks with `\`.
- Keep table rows under 80, including padding. If not possible, use a
  list instead of a table.

One H1 (MD025). The first line is the H1 (MD041). Front matter before
it is allowed.

---

## structure

- One blank line before and after each heading (MD022), list (MD032),
  fenced code block (MD031) and table (MD058).
- Never two blank lines in a row (MD012).
- End the file with exactly one newline (MD047).
- No trailing spaces (MD009). No hard tabs (MD010).
- Heading levels go down one step at a time (MD001).
- Heading text is unique in the whole file, not only per section
  (MD024). In an ADR, write "Option A pros", not "Pros" twice.
- No trailing `.`, `,`, `;`, `:` or `!` in headings (MD026).
- Use a heading, not a bold line, to start a section (MD036).

---

## lists

- Use `-` for every unordered list (MD004).
- Number ordered lists `1.`, `2.`, `3.` (MD029).
- One space after the marker (MD030).
- Indent nested items 2 spaces under `-` (MD007), 3 spaces under `1.`.
- Indent continuation lines to the item text: 2 spaces after `-`,
  3 spaces after `1.`.
- Indent a code block inside a list item to the item text, or the list
  breaks in two (MD029).

---

## code, links and tables

- Always fence code blocks with backticks (MD046, MD048). Always give a
  language (MD040). Use `text` when no language fits.
- Put URLs and email addresses in `<>` or a link (MD034).
- Link text says where it goes. Never "here", "link", "more" or "click
  here" (MD059).
- `#fragment` links match the heading slug: lower case, spaces become
  `-`, punctuation removed (MD051). Relative links point to files and
  headings that exist (marksman).
- No inline HTML, such as `<br>` or `<details>` (MD033).
- Every table row has the same number of cells (MD056). Use leading
  and trailing pipes in every row (MD055). Align the pipes, as prettier
  does (MD060).
- Emphasis with `_text_`, strong with `**text**`, as prettier writes them
  (MD049, MD050).

---

## verify before done

Run markdownlint-cli2 from the project root, the same as the editor.
A project `.markdownlint-cli2.*` or `.markdownlint.*` file then applies.

```bash
~/.local/share/nvim/mason/bin/markdownlint-cli2 path/to/file.md
```

Pass: `Summary: 0 issues in 0 files`. Fix every finding and run it again.
Use `--fix` for the fixable rules, then read the diff.

If the binary is missing, check line length at least:

```bash
awk 'length > 80 { print FILENAME ":" FNR ": " length }' path/to/file.md
```

---

## full reference

See references/example.md for a bad and a good ADR fragment.
