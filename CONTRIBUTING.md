# Contributing

Thank you for your interest in the Open Ethiopian Bible. This is a small,
carefully scoped corpus; contributions that keep it honest and license-clean
are most welcome.

## Ground rules

1. **License.** Everything submitted is dedicated to the public domain with
   CC0 1.0 (see `LICENSE`). Do not submit text you cannot release this way —
   in particular, no translations from copyrighted versions (NIV, ESV, NRSV,
   Holmes, etc.), and no manuscript images.
2. **Honesty about sources.** Every text file must state its actual source in
   the `text_source` frontmatter field. If you add or fix a text, say exactly
   where it came from (edition, year, public-domain status).
3. **Canon claims.** The corpus follows the Ethiopian Orthodox Tewahedo canon
   as described in `CANON.md`. Lists and orderings vary between sources; do
   not "fix" an arrangement without citing where it comes from.

## Reporting errors

Open an issue (or a pull request) with:

- the file and chapter/verse (e.g. `books/old-testament/26-meqabyan-i.md`,
  ch. 5, vv. 33–37),
- what is wrong, and
- for Ge'ez-related reports: the Ge'ez wording you are comparing against, and
  its witness (manuscript siglum or edition).

## Reviewing the new translations (especially valuable)

Meqabyan I–III (from the Ge'ez) and 4 Baruch (from the Greek) are new
translations made for this project and are **pending independent review**.
If you read Ge'ez or Greek:

- Compare the English against the source text. For Meqabyan, the Ge'ez base is
  the Beta maṣāḥǝft text (records LIT1819, LIT5840, LIT5839); see
  `PROVENANCE.md`.
- Verses marked `[uncertain: …]` are the ones the translator was least sure
  about — please look at those first. Verses marked `[Ge'ez base incomplete]`
  have a damaged or missing base.
- Propose corrections as issues or PRs quoting the Ge'ez and your suggested
  English. Corrections that change the text will be re-checked against the
  base before merging.

## Running the checks

```sh
python3 -m unittest discover -s tests   # tool unit tests
python3 tools/validate.py               # corpus validation (frontmatter, numbering, hygiene)
python3 tools/render.py --stats         # corpus word/chapter statistics
python3 tools/render.py --html out.html # build the HTML rendering
```

The CI workflow runs all of these on every push.

## Style

- Book files are Markdown with YAML frontmatter; the schema is documented in
  `README.md`.
- Verse text uses inline `**N**` verse markers under `## Chapter N` headings.
- Keep frontmatter values ASCII-safe where possible; escape quotes in strings.