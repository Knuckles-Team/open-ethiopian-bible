# Open Ethiopian Bible

**A free, public-domain English Bible that follows the canon of the Ethiopian
Orthodox Tewahedo Church.** Read it, copy it, print it, translate it, build an app
on it, or sell it: no permission, fees or attribution required.

| | |
|---|---|
| **Books** | 91 files covering the 81-book Ethiopian canon, plus broader-canon and supplementary texts |
| **Size** | about 1.15 million words in 1,754 chapters |
| **New translations** | Meqabyan I–III from the Ge'ez (1,385 verses) and 4 Baruch from the Greek |
| **Licence** | everything is public domain ([CC0 1.0](LICENSE)) |
| **Format** | plain Markdown with machine-readable metadata, plus a one-file HTML build |

**Read it online: <https://knuckles-team.github.io/open-ethiopian-bible/>**, with
reading settings, verse links, full-text search, an introduction to every book,
and history pages on Aksum, Ge'ez, the canon and the Tewahedo church.

> This project is not produced, approved, or endorsed by the Ethiopian Orthodox
> Tewahedo Church or any other religious authority.

## Contents

- [New to the Ethiopian Bible?](#new-to-the-ethiopian-bible)
- [Why this project exists](#why-this-project-exists)
- [What this edition provides](#what-this-edition-provides)
- [What has been done](#what-has-been-done)
- [What is still missing](#what-is-still-missing)
- [Which canon this follows](#which-canon-this-follows)
- [The new translations](#the-new-translations)
- [Books](#books)
- [The website](#the-website)
- [Reading and building](#reading-and-building)
- [Repository layout](#repository-layout)
- [Contributing](#contributing)
- [Licence](#licence)

## New to the Ethiopian Bible?

The Ethiopian Orthodox Tewahedo Church, one of the oldest Christian churches in
the world, has the largest traditional Bible of any church: 81 books, compared
with 66 in most Protestant Bibles and 73 in Catholic ones. Its scriptures were
translated into **Ge'ez**, the classical language of Ethiopia, in late
antiquity, and Ge'ez is still the church's liturgical language.

Alongside the books found in other Bibles, the Ethiopian canon includes works
that most Christians have never read, several of which survive complete only in
Ge'ez:

- **1 Enoch** and **Jubilees**, ancient Jewish writings quoted or echoed in the
  New Testament;
- **Meqabyan I–III**, three books unrelated to the Greek Books of Maccabees
  despite the similar name, found only in the Ethiopian Bible;
- **4 Baruch** (*Paralipomena of Jeremiah*);
- **church-order books** such as the Sinodos and the Didascalia, which set out
  how the church is governed and how it worships.

## Why this project exists

The goal is simple: an English translation of the Ethiopian Bible that anyone
can use freely, with no copyright attached. Everything here is dedicated to the
public domain, so you can download it, quote it at any length, share it, print
it, adapt it, translate it further or build on it, for any purpose, without
asking anyone.

## What this edition provides

- **Free of copyright.** Every text is public domain, and this project's own
  translations are dedicated to the public domain under CC0 1.0.
- **A new translation of Meqabyan I–III from the Ge'ez,** made verse by verse
  for this project, with every doubtful reading marked openly in the text.
- **Clear sources.** Every book names the edition or translation it comes from
  and why it is public domain ([`PROVENANCE.md`](PROVENANCE.md)).
- **A documented canon.** The book list follows the 81-book canon of the
  Ethiopian Orthodox Tewahedo Church, maps every canonical book to its file, and
  says plainly which books are not yet available ([`CANON.md`](CANON.md)).
- **Ready to download and reuse.** Every book is a plain UTF-8 text file
  (Markdown) with machine-readable metadata, so it can be read on GitHub,
  downloaded as a whole, or loaded into apps, websites, e-books and research
  tools. A one-file HTML edition can be built with a single command.

## What has been done

- **Assembled the canon.** Collected public-domain English texts for every book
  that has one, mainly the World English Bible, R. H. Charles's 1 Enoch (1917)
  and Jubilees (1913), and the Ante-Nicene Fathers.
- **Translated Meqabyan I–III** from the Ge'ez, verse by verse, keeping the Ge'ez
  verse numbering (1,385 verses), and **4 Baruch** from the Greek.
- **Added the church-order books** that have public-domain English texts: the
  Te'ezaz of the Sinodos (Horner, 1904), the Testament of Our Lord as a Syriac
  parallel to the Book of the Covenant (Cooper and Maclean, 1902), and the
  Ethiopic Didascalia (Harden, 1920). Each was corrected from OCR and proofread
  page by page against the printed edition.
- **Documented the canon** and the differences between ways of counting it, and
  separated works often associated with it but not part of it (2 Enoch, the
  Greek 1 Clement).
- **Recorded the provenance** of every text: edition, translator, and
  public-domain basis.
- **Built the tooling:** an HTML renderer, a validator for metadata, chapter and
  verse numbering, and licence rules, unit tests, and continuous integration.

## What is still missing

- **Review of the new translations.** Meqabyan I–III and 4 Baruch need
  independent review by readers of Ge'ez and Greek. Meqabyan's Ge'ez base is
  damaged in places, so many verses carry uncertainty markers (see below).
- **Books with no public-domain English yet:** Josippon, the Ethiopic Clement
  (*Qälēmentos*), three of the four books of the Sinodos, and the Ge'ez Book of
  the Covenant itself. Each would need a new translation.
- **Ethiopic forms of shared books.** Shared books use the World English Bible,
  translated from Hebrew and Greek. The Ethiopic text differs from it in places,
  and a full translation from the Ge'ez is a long-term goal.

Help with any of these is welcome; see [Contributing](#contributing).

## Which canon this follows

The 81 books are counted in two ways. Scholarly lists usually give 54 Old
Testament and 27 New Testament books. The church's own traditional count is 46
Old Testament and 35 New Testament books, including eight church-order books (the
Sinodos, the Book of the Covenant, the Ethiopic Clement and the Didascalia) that
scholars often call the *broader canon*.

Lists and orderings vary between sources. [`CANON.md`](CANON.md) sets out the
canon, explains the differences, and maps every canonical book to the file that
carries it. 2 Enoch and the Greek First Epistle of Clement, often associated
with the Ethiopian Bible, are **not** part of its canon; they are included
separately under `books/supplementary/` and clearly marked.

## The new translations

**Meqabyan I–III** were translated from the Ge'ez by Audel Rouhi, verse by
verse, without reference to any published English translation. The Ge'ez base is
the text published by Beta maṣāḥǝft (University of Hamburg), with manuscript
EMML 515 as reference witness and EMML 652 for 2 Meqabyan 20:1–21:3. Verse
numbering follows the Ge'ez base. **4 Baruch** was translated from the Greek by
Audel Rouhi. Both are pending independent review.

The Ge'ez base is damaged in places, so uncertainty is marked inline in two ways:

- `[uncertain: …]` follows a word or phrase whose reading is doubtful; the Ge'ez
  in question is quoted inside the marker.
- `[Ge'ez base incomplete]` marks a verse where the base text itself breaks off.

| Book | Chapters | Verses | `[uncertain: …]` | `[Ge'ez base incomplete]` |
|---|---|---|---|---|
| 1 Meqabyan | 36 | 753 | 338 | 21 |
| 2 Meqabyan | 21 | 424 | 135 | 9 |
| 3 Meqabyan | 10 | 208 | 72 | 6 |

Sources and editorial decisions are documented in [`PROVENANCE.md`](PROVENANCE.md).

## Books

Files are numbered in this repository's reading order; the church's own list
order is given in [`CANON.md`](CANON.md). Select a file name to read the book.

### Old Testament

| Book | File | Source | Licence | Status |
|---|---|---|---|---|
| The First Book of Moses, Genesis | [`01-genesis.md`](books/old-testament/01-genesis.md) | World English Bible | Public domain | complete |
| The Second Book of Moses, Exodus | [`02-exodus.md`](books/old-testament/02-exodus.md) | World English Bible | Public domain | complete |
| The Third Book of Moses, Leviticus | [`03-leviticus.md`](books/old-testament/03-leviticus.md) | World English Bible | Public domain | complete |
| The Fourth Book of Moses, Numbers | [`04-numbers.md`](books/old-testament/04-numbers.md) | World English Bible | Public domain | complete |
| The Fifth Book of Moses, Deuteronomy | [`05-deuteronomy.md`](books/old-testament/05-deuteronomy.md) | World English Bible | Public domain | complete |
| The Book of Joshua | [`06-joshua.md`](books/old-testament/06-joshua.md) | World English Bible | Public domain | complete |
| The Book of Judges | [`07-judges.md`](books/old-testament/07-judges.md) | World English Bible | Public domain | complete |
| The Book of Ruth | [`08-ruth.md`](books/old-testament/08-ruth.md) | World English Bible | Public domain | complete |
| The First Book of Samuel | [`09-1-samuel.md`](books/old-testament/09-1-samuel.md) | World English Bible | Public domain | complete |
| The Second Book of Samuel | [`10-2-samuel.md`](books/old-testament/10-2-samuel.md) | World English Bible | Public domain | complete |
| The First Book of Kings | [`11-1-kings.md`](books/old-testament/11-1-kings.md) | World English Bible | Public domain | complete |
| The Second Book of Kings | [`12-2-kings.md`](books/old-testament/12-2-kings.md) | World English Bible | Public domain | complete |
| The First Book of Chronicles | [`13-1-chronicles.md`](books/old-testament/13-1-chronicles.md) | World English Bible | Public domain | complete |
| The Second Book of Chronicles | [`14-2-chronicles.md`](books/old-testament/14-2-chronicles.md) | World English Bible | Public domain | complete |
| The Prayer of Manasses | [`15-prayer-of-manasses.md`](books/old-testament/15-prayer-of-manasses.md) | World English Bible | Public domain | complete |
| The Book of Jubilees, or The Little Genesis | [`16-jubilees.md`](books/old-testament/16-jubilees.md) | R. H. Charles (1913) | Public domain | complete |
| The Book of Enoch | [`17-book-of-enoch.md`](books/old-testament/17-book-of-enoch.md) | R. H. Charles (1917) | Public domain | complete |
| The Book of Ezra | [`18-ezra.md`](books/old-testament/18-ezra.md) | World English Bible | Public domain | complete |
| The Book of Nehemiah | [`19-nehemiah.md`](books/old-testament/19-nehemiah.md) | World English Bible | Public domain | complete |
| The First Book of Esdras, or Ezra Kali | [`20-1-esdras.md`](books/old-testament/20-1-esdras.md) | World English Bible | Public domain | complete |
| The Second Book of Esdras, or Ezra Sutu'el | [`21-2-esdras.md`](books/old-testament/21-2-esdras.md) | World English Bible | Public domain | complete |
| The Book of Tobit | [`22-tobit.md`](books/old-testament/22-tobit.md) | World English Bible | Public domain | complete |
| The Book of Judith | [`23-judith.md`](books/old-testament/23-judith.md) | World English Bible | Public domain | complete |
| Esther (Hebrew text) | [`24-esther.md`](books/old-testament/24-esther.md) | World English Bible | Public domain | complete |
| Esther (Greek text, including the Additions) | [`25-additions-to-esther.md`](books/old-testament/25-additions-to-esther.md) | World English Bible | Public domain | complete |
| The Book of Meqabyan I | [`26-meqabyan-i.md`](books/old-testament/26-meqabyan-i.md) | New translation from the Ge'ez | CC0 1.0 | pending independent review |
| The Book of Meqabyan II | [`27-meqabyan-ii.md`](books/old-testament/27-meqabyan-ii.md) | New translation from the Ge'ez | CC0 1.0 | pending independent review |
| The Book of Meqabyan III | [`28-meqabyan-iii.md`](books/old-testament/28-meqabyan-iii.md) | New translation from the Ge'ez | CC0 1.0 | pending independent review |
| The Book of Job | [`29-job.md`](books/old-testament/29-job.md) | World English Bible | Public domain | complete |
| The Psalms | [`30-psalms.md`](books/old-testament/30-psalms.md) | World English Bible | Public domain | complete |
| Psalm 151 | [`31-psalm-151.md`](books/old-testament/31-psalm-151.md) | World English Bible | Public domain | complete |
| The Proverbs | [`32-proverbs.md`](books/old-testament/32-proverbs.md) | World English Bible | Public domain | complete |
| The Wisdom of Solomon | [`33-wisdom-of-solomon.md`](books/old-testament/33-wisdom-of-solomon.md) | World English Bible | Public domain | complete |
| Ecclesiastes or, The Preacher | [`34-ecclesiastes.md`](books/old-testament/34-ecclesiastes.md) | World English Bible | Public domain | complete |
| The Song of Songs, or Song of Solomon | [`35-song-of-songs.md`](books/old-testament/35-song-of-songs.md) | World English Bible | Public domain | complete |
| The Wisdom of Jesus the Son of Sirach, or Ecclesiasticus | [`36-sirach.md`](books/old-testament/36-sirach.md) | World English Bible | Public domain | complete |
| The Book of the Prophet Isaiah | [`37-isaiah.md`](books/old-testament/37-isaiah.md) | World English Bible | Public domain | complete |
| The Book of Jeremiah | [`38-jeremiah.md`](books/old-testament/38-jeremiah.md) | World English Bible | Public domain | complete |
| The Lamentations of Jeremiah | [`39-lamentations.md`](books/old-testament/39-lamentations.md) | World English Bible | Public domain | complete |
| The Book of Baruch | [`40-baruch.md`](books/old-testament/40-baruch.md) | World English Bible | Public domain | complete |
| The Letter of Jeremiah | [`41-letter-of-jeremiah.md`](books/old-testament/41-letter-of-jeremiah.md) | World English Bible | Public domain | complete |
| 4 Baruch, or Paralipomena of Jeremiah | [`42-4-baruch.md`](books/old-testament/42-4-baruch.md) | New translation from the Greek | CC0 1.0 | pending independent review |
| The Book of Ezekiel | [`43-ezekiel.md`](books/old-testament/43-ezekiel.md) | World English Bible | Public domain | complete |
| The Book of Daniel | [`44-daniel.md`](books/old-testament/44-daniel.md) | World English Bible | Public domain | complete |
| The Song of the Three Holy Children, or The Prayer of Azariah | [`45-song-of-the-three.md`](books/old-testament/45-song-of-the-three.md) | World English Bible | Public domain | complete |
| The History of Susanna | [`46-susanna.md`](books/old-testament/46-susanna.md) | World English Bible | Public domain | complete |
| Bel and the Dragon | [`47-bel-and-the-dragon.md`](books/old-testament/47-bel-and-the-dragon.md) | World English Bible | Public domain | complete |
| The Book of Hosea | [`48-hosea.md`](books/old-testament/48-hosea.md) | World English Bible | Public domain | complete |
| The Book of Joel | [`49-joel.md`](books/old-testament/49-joel.md) | World English Bible | Public domain | complete |
| The Book of Amos | [`50-amos.md`](books/old-testament/50-amos.md) | World English Bible | Public domain | complete |
| The Book of Obadiah | [`51-obadiah.md`](books/old-testament/51-obadiah.md) | World English Bible | Public domain | complete |
| The Book of Jonah | [`52-jonah.md`](books/old-testament/52-jonah.md) | World English Bible | Public domain | complete |
| The Book of Micah | [`53-micah.md`](books/old-testament/53-micah.md) | World English Bible | Public domain | complete |
| The Book of Nahum | [`54-nahum.md`](books/old-testament/54-nahum.md) | World English Bible | Public domain | complete |
| The Book of Habakkuk | [`55-habakkuk.md`](books/old-testament/55-habakkuk.md) | World English Bible | Public domain | complete |
| The Book of Zephaniah | [`56-zephaniah.md`](books/old-testament/56-zephaniah.md) | World English Bible | Public domain | complete |
| The Book of Haggai | [`57-haggai.md`](books/old-testament/57-haggai.md) | World English Bible | Public domain | complete |
| The Book of Zechariah | [`58-zechariah.md`](books/old-testament/58-zechariah.md) | World English Bible | Public domain | complete |
| The Book of Malachi | [`59-malachi.md`](books/old-testament/59-malachi.md) | World English Bible | Public domain | complete |

### New Testament

| Book | File | Source | Licence | Status |
|---|---|---|---|---|
| The Good News According to Matthew | [`01-matthew.md`](books/new-testament/01-matthew.md) | World English Bible | Public domain | complete |
| The Good News According to Mark | [`02-mark.md`](books/new-testament/02-mark.md) | World English Bible | Public domain | complete |
| The Good News According to Luke | [`03-luke.md`](books/new-testament/03-luke.md) | World English Bible | Public domain | complete |
| The Good News According to John | [`04-john.md`](books/new-testament/04-john.md) | World English Bible | Public domain | complete |
| The Acts of the Apostles | [`05-acts.md`](books/new-testament/05-acts.md) | World English Bible | Public domain | complete |
| Paul’s Letter to the Romans | [`06-romans.md`](books/new-testament/06-romans.md) | World English Bible | Public domain | complete |
| Paul’s First Letter to the Corinthians | [`07-1-corinthians.md`](books/new-testament/07-1-corinthians.md) | World English Bible | Public domain | complete |
| Paul’s Second Letter to the Corinthians | [`08-2-corinthians.md`](books/new-testament/08-2-corinthians.md) | World English Bible | Public domain | complete |
| Paul’s Letter to the Galatians | [`09-galatians.md`](books/new-testament/09-galatians.md) | World English Bible | Public domain | complete |
| Paul’s Letter to the Ephesians | [`10-ephesians.md`](books/new-testament/10-ephesians.md) | World English Bible | Public domain | complete |
| Paul’s Letter to the Philippians | [`11-philippians.md`](books/new-testament/11-philippians.md) | World English Bible | Public domain | complete |
| Paul’s Letter to the Colossians | [`12-colossians.md`](books/new-testament/12-colossians.md) | World English Bible | Public domain | complete |
| Paul’s First Letter to the Thessalonians | [`13-1-thessalonians.md`](books/new-testament/13-1-thessalonians.md) | World English Bible | Public domain | complete |
| Paul’s Second Letter to the Thessalonians | [`14-2-thessalonians.md`](books/new-testament/14-2-thessalonians.md) | World English Bible | Public domain | complete |
| Paul’s First Letter to Timothy | [`15-1-timothy.md`](books/new-testament/15-1-timothy.md) | World English Bible | Public domain | complete |
| Paul’s Second Letter to Timothy | [`16-2-timothy.md`](books/new-testament/16-2-timothy.md) | World English Bible | Public domain | complete |
| Paul’s Letter to Titus | [`17-titus.md`](books/new-testament/17-titus.md) | World English Bible | Public domain | complete |
| Paul’s Letter to Philemon | [`18-philemon.md`](books/new-testament/18-philemon.md) | World English Bible | Public domain | complete |
| The Letter to the Hebrews | [`19-hebrews.md`](books/new-testament/19-hebrews.md) | World English Bible | Public domain | complete |
| The Letter from James | [`20-james.md`](books/new-testament/20-james.md) | World English Bible | Public domain | complete |
| Peter’s First Letter | [`21-1-peter.md`](books/new-testament/21-1-peter.md) | World English Bible | Public domain | complete |
| Peter’s Second Letter | [`22-2-peter.md`](books/new-testament/22-2-peter.md) | World English Bible | Public domain | complete |
| John’s First Letter | [`23-1-john.md`](books/new-testament/23-1-john.md) | World English Bible | Public domain | complete |
| John’s Second Letter | [`24-2-john.md`](books/new-testament/24-2-john.md) | World English Bible | Public domain | complete |
| John’s Third Letter | [`25-3-john.md`](books/new-testament/25-3-john.md) | World English Bible | Public domain | complete |
| The Letter from Jude | [`26-jude.md`](books/new-testament/26-jude.md) | World English Bible | Public domain | complete |
| The Revelation to John | [`27-revelation.md`](books/new-testament/27-revelation.md) | World English Bible | Public domain | complete |

### Broader canon

| Book | File | Source | Licence | Status |
|---|---|---|---|---|
| Sinodos — Te'ezaz (Book of Canons) | [`01-sinodos-teezaz.md`](books/broader-canon/01-sinodos-teezaz.md) | G. W. Horner (1904) | Public domain | complete |
| The Testament of Our Lord — Syriac Parallel to the Book of the Covenant (Part 1) | [`02-book-of-the-covenant-syriac-parallel.md`](books/broader-canon/02-book-of-the-covenant-syriac-parallel.md) | Cooper & Maclean (1902) | Public domain | complete |
| Didascalia (Didesqelya) — The Ethiopic Didascalia | [`03-didascalia.md`](books/broader-canon/03-didascalia.md) | J. M. Harden (1920) | Public domain | complete |

### Supplementary (outside the canon)

| Book | File | Source | Licence | Status |
|---|---|---|---|---|
| The Second Book of Enoch, or Slavonic Enoch, or The Book of the Secrets of Enoch | [`01-2-enoch.md`](books/supplementary/01-2-enoch.md) | R. H. Platt, ed. (1926) | Public domain | complete |
| First Epistle of Clement to the Corinthians | [`02-1-clement.md`](books/supplementary/02-1-clement.md) | Ante-Nicene Fathers, vol. 1 | Public domain | complete |

## The website

The reading site at <https://knuckles-team.github.io/open-ethiopian-bible/> is
built from this repository by `tools/build_site.py` and published by GitHub
Actions on every push to `main`. It adds:

- a page for every book, readable without JavaScript, with an introduction, its
  source, and a chapter menu;
- reading settings (parchment, light and dark themes, text size, typeface, line
  length, verse numbers), "continue reading", and links to individual verses;
- a book switcher in the contents menu that jumps to any book while keeping
  your chapter number, and coloured verse bookmarks kept on your own device;
- full-text search across every book, running in the browser;
- history pages: Aksum and the coming of Christianity, the canon, Enoch and
  Jubilees, the Ge'ez language and its manuscripts, and the Tewahedo church;
- a **Study** section rendered from the knowledge-graph cards of the
  [`jesus-christ-ethiopian-bible-docs`](https://github.com/Knuckles-Team/skill-graphs/tree/main/skill_graphs/skills/jesus-christ-ethiopian-bible-docs)
  skill graph (genealogy, titles, places, ancient witnesses),
  with every scripture reference linked into the reader. The site rebuilds
  daily, so updates to the graph appear on their own.

The book introductions are in `site/book-intros.md`, the history pages in
`site/history/`, and the styles and scripts in `site/assets/`. To build and
view the site locally:

```sh
python3 tools/build_site.py                       # writes _site/
python3 -m http.server -d _site 8000              # then open http://localhost:8000/
```

## Reading and building

Each book is a Markdown file under `books/` and can be read directly on GitHub.
To build the whole Bible as a single HTML file, or to check the corpus, you need
only Python 3.9 or later, with no other dependencies:

```sh
python3 tools/render.py --html bible.html                  # the whole corpus as one HTML file
python3 tools/render.py books/old-testament/01-genesis.md   # print one book
python3 tools/render.py --stats                            # books, chapters and words
python3 tools/validate.py                                  # check the whole corpus
python3 -m unittest discover -s tests                      # run the tool tests
```

GitHub Actions runs the tests, the validator, a full HTML build and a website
build on every push.

## Repository layout

```
books/
  old-testament/     Old Testament, including 1 Enoch, Jubilees and Meqabyan I–III
  new-testament/     the 27 books of the New Testament
  broader-canon/     church-order books of the broader canon
  supplementary/     2 Enoch and 1 Clement (outside the canon)
tools/
  render.py          renders books to Markdown or HTML; corpus statistics
  validate.py        checks metadata, numbering, markers and licences
  build_site.py      builds the reading website
site/
  book-intros.md     an introduction to every book
  history/           the history pages
  about.md           the website's About page
  assets/            styles, scripts and icon
tests/
  test_tools.py      tests for the tools
  test_site.py       tests for the website build
CANON.md             the canon and how it maps to the files
PROVENANCE.md        sources, editions and public-domain basis of every text
CONTRIBUTING.md      how to report errors and propose corrections
```

Every book file begins with YAML frontmatter:

| Key | Meaning |
|---|---|
| `title` | display title |
| `canon_book` | the canonical book the file carries (`null` for supplementary files) |
| `canonical_section` | `old-testament`, `new-testament`, `broader-canon` or `supplementary` |
| `ethiopian_canon_order` | position in this repository's reading order (`null` for supplementary files) |
| `ethiopian_canon` | `included`, `broader-canon` or `outside-canon` |
| `text_source` | the edition or translation the text comes from |
| `license` | `Public domain` for source texts, `CC0-1.0` for this project's translations |
| `chapters` | number of chapters |
| `words` | number of words, excluding markup |
| `note` | editorial notes (optional) |
| `status` | `draft` for text not yet fully proofread (optional) |

## Contributing

Corrections are welcome from everyone, and especially from readers of Ge'ez and
Greek who can review the new translations. See
[`CONTRIBUTING.md`](CONTRIBUTING.md) for how to report an error or propose a
change. To cite this corpus, see [`CITATION.cff`](CITATION.cff).

## Licence

This project's own work (the Meqabyan and 4 Baruch translations, the tools and
the documentation) is dedicated to the public domain under CC0 1.0; see
[`LICENSE`](LICENSE). Every source text is in the public domain; the edition and
public-domain basis of each is recorded in its `text_source` field and in
[`PROVENANCE.md`](PROVENANCE.md).

The New Testament and most of the Old Testament are based on the World English
Bible, which is in the public domain. "World English Bible" is a trademark; it
is used here only to identify the source.
