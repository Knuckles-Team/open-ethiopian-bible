# Provenance

Every book in this corpus is either (a) a public-domain text whose copyright has
expired or been waived, or (b) a fresh translation made for this project from a
public-domain or manuscript source, dedicated to CC0. Per-file `text_source`
frontmatter names the source of every text; per-file `license` is either
`Public domain` (source texts already free of known copyright restrictions) or
`CC0-1.0` (translations and adaptations made by this project). See `LICENSE`
for the full CC0 1.0 legal code and how the two interact.

## Public-domain English sources

- Most Old Testament files and all 27 New Testament files: based on the World
  English Bible (public domain), obtained via the swvincent/BibleInJson
  dataset (Unlicense). "World English Bible" is a trademark of the Web Pub
  Ministry for the unmodified text; this corpus edits some books (e.g. Baruch
  is split, Daniel additions are separate files), so the wording is "based on
  the World English Bible". New Testament footnotes such as "NU omits …"
  confirm the WEB lineage. The Song of the Three, Susanna, and Bel and the
  Dragon are extracted from the WEB's Greek Daniel (chapters 3, 13, 14) and
  renumbered as standalone books.
- Jubilees and 1 Enoch: R. H. Charles's translations (1913 and 1917), public
  domain by age.
- 2 Enoch (supplementary, outside the canon): from *The Forgotten Books of
  Eden*, ed. R. H. Platt, Jr. (New York: Alpha Books, 1926), which reprints
  the Morfill/Charles translation lineage of the Slavonic *Secrets of Enoch*.
  Public domain by age.
- 1 Clement to the Corinthians (supplementary, outside the canon): *Ante-Nicene
  Fathers*, vol. 1 (*The Apostolic Fathers*; edited by Alexander Roberts and
  James Donaldson), public domain; text taken from the CCEL edition of ANF
  vol. 1. No modern (copyrighted) translation is used.
- Book of the Covenant slot (broader canon): the Ge'ez Mäṣafä Kidan itself has
  no public-domain English translation (the critical editions are French and
  copyrighted), so none is offered under that title. What is carried is a
  **labelled Syriac parallel**: James Cooper & A. J. Maclean, *The Testament of
  Our Lord* (Edinburgh: T. & T. Clark, 1902), an English translation of the
  *Syriac* Testamentum Domini — a parallel witness to Part 1 of the Mäṣafä
  Kidan, **not** a translation of the Ethiopic text, and not including Part 2
  (the Galilee discourse). Public domain by age (US: pre-1929 publication; UK:
  both translators' life+70 expired). The text was taken from
  the OCR of the archive.org scan (Cornell copy), corrected, and proofread page
  by page against the printed edition.
  M. R. James's 1924 *Epistula Apostolorum* translation was investigated for
  this slot and **excluded**: it is a distinct work often attached to the
  Testament in Ge'ez manuscripts, and maps to neither part of the Mäṣafä Kidan.
- Sinodos slot (broader canon): the full four-book Sinodos has no public-domain
  English translation and is **not yet available**. What is carried is the
  **Te'ezaz** (book of canons) alone — one of the four books — from George
  William Horner (rev.), *The Statutes of the Apostles, or Canones Ecclesiastici*
  (London: Williams & Norgate, 1904), pp. 127–232 "Translation of the Ethiopic
  Text". Public domain (US: pre-1929 publication; UK/EU: life+70 expired 2000,
  Horner d. 1930). The other three books have no verified PD English: Ser'ata
  Seyon none located; Gessew's only 19th-century edition (Fell 1871) is Latin;
  Abtelis unpublished as of Cowley 1974. Taken from the OCR of the
  1904 print (archive.org copy), corrected, and proofread page by page against
  the printed edition; transliterated names are given without Horner's
  diacritics;
  Horner's introduction, footnotes, collations, and the Arabic and Sahidic
  versions excluded. Filed as `books/broader-canon/01-sinodos-teezaz.md`.
- Didascalia slot (broader canon): the Ethiopic church-order text (Didesqelya,
  distinct from the Greek Didascalia Apostolorum) is carried from J. M. Harden,
  *The Ethiopic Didascalia* (London: SPCK; New York: Macmillan, 1920) — the
  complete edition, 43 chapters. Public domain (US: pre-1929 publication; UK/EU:
  life+70 expired 2002, Harden d. 1931). The earlier T. P. Platt edition
  (*The Ethiopic Didascalia*, London: Oriental Translation Fund / R. Bentley,
  1834; Platt d. 1852, also PD) is fragmentary and was investigated but not
  used. Taken from the OCR of the archive.org scan (Cornell copy), corrected,
  and proofread page by page against the printed edition, including the closing
  colophon's personal names (Băkaffa, Wăld Săala); Harden's bracketed section
  references are omitted, and three obvious misprints in the print are
  corrected ("trangress", "acording", "youselves"). Filed as
  `books/broader-canon/03-didascalia.md`.

## This project's own translations (CC0 1.0)

- Meqabyan I–III (arrangement positions 26–28): translated from the Ge'ez by
  Audel Rouhi (December 2026), pending independent review by a Ge'ez reader.
  The Ge'ez base is the Beta maṣāḥǝft text of each book (records LIT1819,
  LIT5840, LIT5839), digitized from printed Ethiopic editions, with manuscript
  EMML 515 (Qaċanē Dabra Salām Madḫānē Ālam Church, Addis Ababa; vHMML object
  202354) as reference witness and EMML 652 (vHMML object 202935) for
  2 Meqabyan 20:1–21:3. The translation was made verse by verse from the Ge'ez
  only, without consulting any published English translation, and keeps the
  base's verse numbering exactly (1,385 verses). It uses two uncertainty
  markers, `[uncertain: …]` and `[Ge'ez base incomplete]`; per-book counts are
  in the README. Obvious digitization errors in the base (split words, stray
  characters, clear misspellings) were repaired silently; anything less clear
  is marked. Line-level collation against the manuscripts is future work.
- 4 Baruch (arrangement position 42): translated from the Greek by Audel Rouhi,
  pending independent review, from the public-domain Greek text of the
  *Paralipomena of Jeremiah* (Longer Version) at Penn/CCAT
  (ccat.sas.upenn.edu). The CCAT text follows Kraft–Purintun (1972); that
  edition's copyright status in the United States is considered low risk but
  not conclusively established as public domain. The translation renders the
  ancient Greek content, not the editors' work.

## Ge'ez sources and manuscripts (not redistributed)

- **Ge'ez base text.** The Meqabyan translations are made from the Ge'ez text
  published by Beta maṣāḥǝft: Manuscripts of Ethiopia and Eritrea, University
  of Hamburg (betamasaheft.eu; records LIT1819, LIT5840 and LIT5839, accessed
  through bible-library.online). Beta maṣāḥǝft digitized it from modern printed
  Ethiopic editions; its TEI files carry a per-file licence of CC BY-SA 4.0.
  The underlying ancient text is public domain. This repository contains only
  the English translation: no Beta maṣāḥǝft text, TEI structure or apparatus is
  reproduced here. For the translation, word-separator dots were removed,
  duplicate verse-number splits merged, and verses renumbered sequentially.
- **Manuscripts.** EMML 515 and EMML 652 were consulted as images in the vHMML
  Reading Room (Hill Museum & Manuscript Library). Under vHMML's terms of use,
  manuscript metadata is CC BY 4.0, images owned by HMML/EMML are CC BY-NC 4.0,
  and partner-library images may not be copied or redistributed without
  authorization. **No manuscript images are included in this repository.**
- This is not a scholarly critical edition; line-level collation against the
  manuscripts remains future work.

## Known source quirks

- Obvious typographical slips in the sources are corrected without other
  change: missing spaces after punctuation (Matthew 11:5 and 24:15, Mark 10:8
  and 13:14, John 8:12 and 10:11, Revelation 2:27, five places in Jubilees),
  a doubled "from" in 1 Esdras, "ungodiness" (2 Esdras) and "acceptible"
  (Wisdom), and in Jubilees "approachcs", "rainment" and a stray markup pair
  around "savoury meat". The Didascalia's corrections are listed in its entry
  above.
- Sirach and the Greek-form Esther carry verse-number gaps that exist in the
  WEB source itself; the validator allowlists them.
- The Prayer of Manasses is incorporated into 2 Chronicles in the church's own
  arrangement; Psalm 151 is counted within Psalms; the Song of the Three,
  Susanna, and Bel and the Dragon are counted within Daniel. The `canon_book`
  frontmatter field maps every file to its canonical book; `CANON.md` explains
  the arrangement.
- The Ge'ez royal name ጺሩይዳን / ጺሩጻይዳን (the Chaldean/Parthian king of the
  Meqabyan narratives) is transliterated uniformly as **Tsiruṣaydan** across
  all three Meqabyan books. መቃብዮስ (and the variant መቃቢስ) is rendered
  Meqabyos, ጥልምያኮስ Tilmayakos, and ሰብላንዮስ / ሰብልያኖስ Sebliyanos throughout.
  Standalone እግዚአብሔር is rendered "the Lord God"; አምላክ is "God".
- The Meqabyan base text often has the word **እድ** in its plural and suffixed
  forms (እደዊሁ, እዴሁ, etc.), almost always in the formula ግብረ እደዊ…, "the work
  of (his/your/their) hands". It is rendered "hand(s)" throughout, following
  the standard Ge'ez lexicon.