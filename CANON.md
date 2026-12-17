# CANON.md — the Ethiopian Orthodox Tewahedo canon and this corpus

**Lists and orderings vary between sources.** This document states the canon as
the scholarly literature describes it, notes where the church's own counting and
ordering differ, and maps every file in this repository to the canonical book it
carries. The `canon_book` frontmatter field on every book file is the
machine-readable version of this mapping.

## The narrower canon: 81 books

The Ethiopian Orthodox Tewahedo Church (and the Eritrean Orthodox Tewahedo
Church) use an 81-book Bible — the largest and most varied biblical canon in
traditional Christendom. Two counts of the same 81 books are in circulation:

- **Scholarly breakdown: 54 Old Testament books + 27 New Testament books.**
  The Old Testament contains the whole Hebrew protocanon plus, with the exception
  of 1–2 Maccabees, the whole Catholic deuterocanon, plus 1 Enoch, Jubilees,
  1–3 Meqabyan, the Paralipomena of Jeremiah (4 Baruch), the Prayer of Manasses
  (incorporated into 2 Chronicles), Psalm 151 (counted within Psalms), 1 Izra
  (Ezra), 3 Izra (Greek Esdras) and Izra Sutuel (4 Ezra).
- **The church's own traditional count: 46 Old Testament + 35 New Testament.**
  This count comes from the traditional Amharic commentary on the *Fetha Nägäst*
  law code: it counts 1–2 Samuel and 1–2 Kings each as a single book, and its
  New Testament figure includes eight church-order books. (Anke Wanger,
  *Canon in the EOTC*; see also the Wikipedia article *Orthodox Tewahedo
  biblical canon*.)

Popular sources sometimes speak of an "88-book" Ethiopian Bible. That figure
does not correspond to a single scholarly list; this repository therefore does
not use it. This repository's arrangement (below) is a presentation choice, not a claim
about any church's official ordering.

### Old Testament, church-order list (54 books, scholarly numbering)

1. Genesis — `books/old-testament/01-genesis.md` — WEB — available
2. Exodus — `02-exodus.md` — WEB — available
3. Leviticus — `03-leviticus.md` — WEB — available
4. Numbers — `04-numbers.md` — WEB — available
5. Deuteronomy — `05-deuteronomy.md` — WEB — available
6. Joshua — `06-joshua.md` — WEB — available
7. Judges — `07-judges.md` — WEB — available
8. Ruth — `08-ruth.md` — WEB — available
9. 1 Samuel — `09-1-samuel.md` — WEB — available
10. 2 Samuel — `10-2-samuel.md` — WEB — available
11. 1 Kings — `11-1-kings.md` — WEB — available
12. 2 Kings — `12-2-kings.md` — WEB — available
13. 1 Chronicles — `13-1-chronicles.md` — WEB — available
14. 2 Chronicles — `14-2-chronicles.md` — WEB — available; the Prayer of
    Manasses, which the church incorporates into 2 Chronicles, is carried
    separately as `15-prayer-of-manasses.md` (`canon_book: 2 Chronicles`)
15. Jubilees — `16-jubilees.md` — R. H. Charles (1913), public domain — available
16. Enoch (1 Enoch) — `17-book-of-enoch.md` — R. H. Charles (1917), public
    domain — available
17. 1 Izra (Ezra) — `18-ezra.md` — WEB — available
18. Nehemiah — `19-nehemiah.md` — WEB — available
19. 3 Izra (Greek Esdras) — `20-1-esdras.md` — WEB — available
20. Izra Sutuel (4 Ezra) — `21-2-esdras.md` — WEB — available
21. Tobit — `22-tobit.md` — WEB — available
22. Judith — `23-judith.md` — WEB — available
23. Esther — `24-esther.md` (Hebrew-form text) and
    `25-additions-to-esther.md` (Greek form including the Additions). The
    Ethiopic Esther follows the Greek form; both forms are carried.
24. 1 Meqabyan — `26-meqabyan-i.md` — translated from the Ge'ez for this
    project (pending independent review) — see README
25. 2 Meqabyan — `27-meqabyan-ii.md` — translated from the Ge'ez for this
    project (pending independent review)
26. 3 Meqabyan — `28-meqabyan-iii.md` — translated from the Ge'ez for this
    project (pending independent review)
27. Job — `29-job.md` — WEB — available
28. Psalms — `30-psalms.md` — WEB — available; Psalm 151 is carried separately
    as `31-psalm-151.md` (`canon_book: Psalms`)
29. Messale (Proverbs 1–24) and 30. Tagsas (Proverbs 25–31) — the church
    splits Proverbs in two; this corpus carries it as one file,
    `32-proverbs.md` (`canon_book: Proverbs`)
31. Wisdom of Solomon — `33-wisdom-of-solomon.md` — WEB — available
32. Ecclesiastes — `34-ecclesiastes.md` — WEB — available
33. Song of Songs — `35-song-of-songs.md` — WEB — available
34. Sirach (Ecclesiasticus) — `36-sirach.md` — WEB — available (the WEB source
    contains verse-number gaps, allowlisted in the validator)
35. Isaiah — `37-isaiah.md` — WEB — available
36. Jeremiah — `38-jeremiah.md` — WEB — available
37. Baruch — `40-baruch.md` (5 chapters) — WEB — available. The Letter of
    Jeremiah (Terefermias, church-order #39) is a separate canonical book,
    carried as `41-letter-of-jeremiah.md`. (An earlier Baruch chapter 6 that
    duplicated the Letter was removed.)
38. Lamentations — `39-lamentations.md` — WEB — available
39. Terefermias (Letter of Jeremiah) — `41-letter-of-jeremiah.md` — WEB — available
40. Teref Baruch (4 Baruch, Paralipomena of Jeremiah) — `42-4-baruch.md` —
    translated from the Greek for this project (pending independent review)
41. Ezekiel — `43-ezekiel.md` — WEB — available
42. Daniel — `44-daniel.md` — WEB — available; the additions (Song of the
    Three / Prayer of Azariah, Susanna, Bel and the Dragon) are carried as
    `45-song-of-the-three.md`, `46-susanna.md`, `47-bel-and-the-dragon.md`
    (`canon_book: Daniel`), extracted from the WEB's Greek Daniel
43–54. The twelve minor prophets — `48-hosea.md`, `49-joel.md`, `50-amos.md`,
    `51-obadiah.md`, `52-jonah.md`, `53-micah.md`, `54-nahum.md`,
    `55-habakkuk.md`, `56-zephaniah.md`, `57-haggai.md`, `58-zechariah.md`,
    `59-malachi.md` — WEB — available

### New Testament (27 books)

All 27 books are present, `books/new-testament/01-matthew.md` through
`27-revelation.md`, based on the World English Bible — available. This
repository's arrangement follows the standard (Greek) order; the church's own
list places James and Jude after the epistles of John (James #25, Jude #26 in
the church-order numbering). The `ethiopian_canon_order` frontmatter records
this repository's arrangement position, not the church's list position.

## The broader canon

The eight church-order books included in the church's 35-book New Testament
count (see above) are usually described in scholarly lists as the **broader
canon**, alongside the 27 standard New Testament books. Josippon is also often
listed with the broader canon. Their status in this corpus:

| Book | Books counted | Status in this corpus |
|---|---|---|
| Josippon | 1 (OT) | **not yet available** — no public-domain English translation known |
| Sinodos (Ser'ata Seyon, Te'ezaz, Gessew, Abtelis) | 4 (NT) | Full corpus **not yet available**; the **Te'ezaz** (book of canons) is carried, clearly labelled — see below |
| Books of Covenant | 2 | Ge'ez text **not yet available**; a labelled **Syriac parallel** to Part 1 is carried — see below |
| Ethiopic Clement (Qälēmentos — not to be confused with Greek 1 Clement) | 1 (NT) | **not yet available** — no public-domain English translation known |
| Didascalia (Didesqelya — Ethiopic church order, distinct from the Didascalia Apostolorum) | 1 | available — see below |

### Book of the Covenant (Mäṣafä Kidan)

- **Ge'ez text: not yet available.** No public-domain English translation of the
  Ge'ez Mäṣafä Kidan exists; the critical edition of Part 1 (R. Beylot,
  *Testamentum Domini éthiopien*, Louvain: Peeters, 1984) and the edition of
  Part 2 (Guerrier & Grébaut, *Le Testament en Galilée*, PO IX, 1913) are French
  and copyrighted. Another text is not substituted under this title.
- **Syriac parallel tradition: available.** James Cooper & A. J. Maclean,
  *The Testament of Our Lord* (Edinburgh: T. & T. Clark, 1902; public domain) is
  an English translation of the *Syriac* Testamentum Domini — a parallel witness
  to Part 1 of the Mäṣafä Kidan. It is **not** a translation of the Ethiopic text
  and does not include Part 2 (the Galilee discourse, ch. 61). It is carried
  under `books/broader-canon/` with a Syriac-parallel label
  (corrected from OCR and proofread page by page against the 1902 print).
- **Epistula Apostolorum: not this slot.** M. R. James's 1924 translation is a
  distinct work often *attached* to the Testament in Ge'ez manuscripts (the
  source of the confusion); it is not the Book of the Covenant and is excluded
  here.

### Sinodos (four books)

- **Full four-book Sinodos: not yet available.** No public-domain English
  translation of the complete corpus (Ser'ata Seyon, Te'ezaz, Gessew, Abtelis)
  exists; for three of the four books no PD English rendering could be verified
  at all (Gessew's only 19th-century edition, Fell 1871, is Latin; Abtelis was
  unpublished as of Cowley 1974). A partial text is therefore never presented
  under the full title.
- **Te'ezaz (book of canons): available.** G. W. Horner, *The Statutes
  of the Apostles, or Canones Ecclesiastici* (London: Williams & Norgate, 1904;
  public domain), pp. 127–232 "Translation of the Ethiopic Text", is a complete
  English translation of the Ethiopic canon book — 72 canons (73 printed
  headings; "Statute 40" printed twice) plus 13 concluding prayers. It is **one
  of the four books** of the Sinodos, not the corpus. Filed as
  `books/broader-canon/01-sinodos-teezaz.md` with an explicit Te'ezaz-only
  label (corrected from OCR and proofread page by page against the 1904 print).

### Didascalia (Didesqelya)

- **Available.** J. M. Harden, *The Ethiopic Didascalia* (London: Society
  for Promoting Christian Knowledge; New York: Macmillan, 1920; public domain)
  is the complete English edition of the Ethiopic church-order text — 43
  chapters. It is the Ethiopic **Didesqelya**, distinct from the Greek
  *Didascalia Apostolorum*. Earlier edition: T. P. Platt, *The Ethiopic
  Didascalia* (London: Oriental Translation Fund / R. Bentley, 1834; public
  domain) — fragmentary and superseded, so not used. Filed as
  `books/broader-canon/03-didascalia.md` (corrected from OCR and proofread page by page
  against the 1920 print).

## Supplementary: outside the canon

Two works long associated with Ethiopian tradition are **not** in the
Ethiopian canon and are carried separately under `books/supplementary/`,
clearly marked `ethiopian_canon: "outside-canon"`:

- `01-2-enoch.md` — 2 Enoch (Slavonic *Secrets of Enoch*), Platt 1926 reprint
  of the Morfill/Charles translation lineage. Only 1 Enoch is canonical.
- `02-1-clement.md` — the Greek *First Epistle of Clement to the Corinthians*
  (Ante-Nicene Fathers vol. 1). The Ethiopic broader canon's *Qälēmentos* is a
  different work and is not the same text.

## Frontmatter schema

Every book file carries YAML frontmatter:

| Key | Meaning |
|---|---|
| `title` | display title |
| `canon_book` | the canonical book this file carries (`null` for supplementary files) |
| `canonical_section` | `old-testament`, `new-testament`, `broader-canon`, or `supplementary` |
| `ethiopian_canon_order` | position in this repository's arrangement (`null` for supplementary files; the church's own list order lives in this document) |
| `ethiopian_canon` | `included`, `broader-canon`, or `outside-canon` |
| `text_source` | exact source of the text, including edition and public-domain basis |
| `license` | `Public domain` (source text) or `CC0-1.0` (this project's translation) |
| `chapters` | number of `## Chapter` headings |
| `words` | word count of the text, markup excluded (see `tools/render.py --stats`) |
| `note` | optional editorial notes |