# Context notes

One markdown file per book, named by the book's slug (`notes/acts.md`,
`notes/amos.md`). Each note is a `##` heading with a scripture anchor and an
optional title, followed by markdown body text:

```markdown
## 7:43 — The star-god named

Body paragraphs. Scripture references such as Amos 5:26 link themselves to
the reader. Relative links work from a reader page:
[From Aksum to today](../history/from-aksum-to-today.html),
[study pages](../study/index.html).
```

Anchor forms:

- `## 7` — the whole chapter; the note attaches after the chapter's first paragraph
- `## 7:43` — one verse
- `## 7:43-7:50` — a verse range; attaches after the first verse of the range
- the title after an em dash is optional; without one the summary reads
  “Context · Chapter 7”

How they appear: every note renders in the reader as a collapsible context
box right after its passage — in the right margin on wide screens, inline on
narrow ones, and readable with JavaScript off (collapsed `<details>`, like
the translation notes). Notes join the full-text search as “Context note”,
so anything written here is findable.

Study-graph markers (the small ◈ after a verse number) are built
automatically from the knowledge graph and need no file here; these notes are
for context you write yourself. Add a note by adding a heading — nothing else
to register.

Notes are part of this repository and carry its licence: CC0.