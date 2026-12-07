---
name: dear-lucy-english
description: >-
  English writing standards based on the Microsoft Writing Style Guide.
  Load when writing or reviewing English prose in files, such as READMEs,
  ADRs, runbooks, docs, slide text and customer notes.
---

# English

English prose follows the Microsoft Writing Style Guide. AGENTS.md
"Writing" wins on conflict. File format rules come from the matching
language skill, such as dear-lucy-markdown.

Source: <https://learn.microsoft.com/style-guide/top-10-tips-style-voice>.

---

## voice

- Get to the point fast. Lead with the key takeaway. Front-load keywords.
- Be brief. Give just enough to decide. Prune every excess word.
- Write like you speak. Read the text aloud. Use short, everyday words.
- Use contractions, such as it's, you'll and don't.
- Address the reader as "you". Use "we" only to avoid an awkward passive,
  such as "we recommend".

---

## sentences

- Use active voice.
- Start most statements with a verb. Cut "you can", "there is" and
  "there are".
- Use simple, precise verbs. Avoid weak verbs: be, have, make and do.
- Use one word where two or three would do.
- Choose words with one clear meaning. Avoid jargon and acronyms.

---

## capitals and punctuation

- Use sentence-style capitalization: capitalize only the first word and
  proper nouns. Never use title case.
- Skip end punctuation on titles, headings and list items of three words
  or fewer.
- Use the Oxford comma: "Azure, AWS, and Google Cloud".
- Use one space after periods, question marks, and colons.
- Use no em dashes, as AGENTS.md requires. Use a period or a comma.

---

## verify before done

Read the text aloud once. Then scan for weak openers and em dashes:

```bash
grep -nE '—|\b([Tt]here (is|are)|[Yy]ou can)\b' path/to/file.md
```

Pass: no output. Rewrite every hit and run it again.
