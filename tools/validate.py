#!/usr/bin/env python3
"""Validate the Open Ethiopian Bible corpus.

Checks, per book file under books/:
  1. Frontmatter parses and carries the required keys:
     title, canon_book, canonical_section, ethiopian_canon_order,
     ethiopian_canon, text_source, license, chapters, words.
  2. canonical_section matches the folder and is one of the known sections.
  3. ethiopian_canon / ethiopian_canon_order / canon_book are consistent:
     included books have an integer order equal to the file number and a
     non-null canon_book; supplementary files have null order and null
     canon_book and ethiopian_canon "outside-canon".
  4. license is "Public domain" or "CC0-1.0".
  5. `chapters` equals the number of "## Chapter" headings.
  6. `words` equals the recomputed word count (markup excluded, as in
     tools/render.py --stats).
  7. Chapter headings are sequential; verse numbers within each chapter are
     sequential from 1. Known source anomalies are allowlisted:
       - verse gaps in 36-sirach.md and 25-additions-to-esther.md (WEB
         source gaps in Sirach and the Greek Esther),
       - files without bold verse markers (Jubilees, 1 Enoch, 1 Clement)
         are checked for chapters only.
  8. No internal references (private repo names, local paths, upstream
     scrape metadata, "88" claims in titles).
  9. No draft markers ([obscure], [?], "[verse incomplete") unless the file
     declares `status: "draft"` in frontmatter. Ellipsis placeholders ("...")
     are additionally policed in this project's own translations (license
     CC0-1.0); printed "..." in public-domain sources is allowed.
 10. No Ge'ez script in the body, except inside [uncertain: ...] markers.
 11. notes/*.md context notes name books, chapters and verses that exist.

Exit code 0 if the corpus is clean, 1 otherwise.
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

sys.path.insert(0, HERE)
from render import parse_frontmatter, count_words, books  # noqa: E402

REQUIRED_KEYS = ["title", "canon_book", "canonical_section", "ethiopian_canon_order",
                 "ethiopian_canon", "text_source", "license", "chapters", "words"]

VALID_SECTIONS = {"old-testament", "new-testament", "broader-canon", "supplementary"}
VALID_LICENSES = {"Public domain", "CC0-1.0"}
VALID_CANON = {"included", "broader-canon", "outside-canon"}

# Files whose source text legitimately contains verse-number gaps.
VERSE_GAP_ALLOWLIST = {"36-sirach.md", "25-additions-to-esther.md"}

# Files whose SOURCE chapter numbering is kept verbatim and therefore has
# per-book restarts (the 1902 Cooper & Maclean Testament numbers each of its
# two books separately). These files are exempt from the sequential-chapter rule.
CHAPTER_SEQ_ALLOWLIST = {"02-book-of-the-covenant-syriac-parallel.md"}

# Leftovers that must never reach the public corpus: local paths and
# metadata keys from the pipeline that assembled the texts.
INTERNAL_PATTERNS = [
    r"upstream_",
    r"cited_by",
    r"/home/",
    r"/Users/",
    r"/tmp/",
    r"private repo",
]

FORBIDDEN_MARKERS_ALL = [r"\[obscure\]", r"\[\?\]", r"\[verse incomplete"]
# Ellipses as placeholders are only policed in this project's own translations
# (license CC0-1.0); source texts (WEB, Charles, ANF, Platt) may legitimately
# contain "..." as printed punctuation.
FORBIDDEN_MARKERS_TRANSLATION = [r"\.\.\."]

GEEZ_RE = re.compile(r"[\u1200-\u137F\u1380-\u139F]")


class Report:
    def __init__(self):
        self.errors = []

    def err(self, path, msg):
        self.errors.append(f"{os.path.relpath(path, ROOT)}: {msg}")


def strip_uncertain_spans(body):
    """Remove [uncertain: ...] marker contents (Ge'ez quotations allowed there)."""
    return re.sub(r"\[uncertain:[^\]]*\]", "", body)


def check_file(path, rep):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        rep.err(path, "missing frontmatter")
        return
    meta, body = parse_frontmatter(text)
    fn = os.path.basename(path)
    folder = os.path.basename(os.path.dirname(path))

    # 1. required keys
    for k in REQUIRED_KEYS:
        if k not in meta:
            rep.err(path, f"missing frontmatter key: {k}")

    # 2. section
    sec = meta.get("canonical_section")
    if sec not in VALID_SECTIONS:
        rep.err(path, f"bad canonical_section: {sec!r}")
    elif sec != folder:
        rep.err(path, f"canonical_section {sec!r} != folder {folder!r}")

    # 3. canon fields
    order = meta.get("ethiopian_canon_order")
    canon = meta.get("ethiopian_canon")
    cbook = meta.get("canon_book")
    if canon not in VALID_CANON:
        rep.err(path, f"bad ethiopian_canon: {canon!r}")
    if folder == "supplementary":
        if order is not None:
            rep.err(path, "supplementary file must have ethiopian_canon_order: null")
        if cbook is not None:
            rep.err(path, "supplementary file must have canon_book: null")
        if canon != "outside-canon":
            rep.err(path, "supplementary file must have ethiopian_canon: \"outside-canon\"")
    else:
        try:
            n = int(str(order))
        except (TypeError, ValueError):
            rep.err(path, f"ethiopian_canon_order must be an integer, got {order!r}")
            n = None
        if n is not None:
            fnum = int(re.match(r"^(\d+)", fn).group(1))
            if n != fnum:
                rep.err(path, f"ethiopian_canon_order {n} != file number {fnum}")
        if not cbook:
            rep.err(path, "canonical file must have a non-null canon_book")

    # 4. license
    if meta.get("license") not in VALID_LICENSES:
        rep.err(path, f"bad license: {meta.get('license')!r}")

    # 5. chapters count
    ch_heads = re.findall(r"^## Chapter\b[^\n]*$", body, re.M)
    try:
        fm_ch = int(str(meta.get("chapters")))
    except (TypeError, ValueError):
        fm_ch = -1
    if fm_ch != len(ch_heads):
        rep.err(path, f"frontmatter chapters={meta.get('chapters')} but body has {len(ch_heads)} chapter headings")

    # 6. words count
    try:
        fm_w = int(str(meta.get("words")))
    except (TypeError, ValueError):
        fm_w = -1
    real_w = count_words(body)
    if fm_w != real_w:
        rep.err(path, f"frontmatter words={fm_w} but recomputed {real_w} (run: python3 tools/render.py --stats --fix-words)")

    # 7. chapter/verse sequence
    if ch_heads:
        nums = [int(re.match(r"^## Chapter (\d+)", h).group(1)) for h in ch_heads]
        if fn not in CHAPTER_SEQ_ALLOWLIST:
            for i, (a, b) in enumerate(zip(nums, nums[1:])):
                if b != a + 1:
                    rep.err(path, f"chapter sequence: {a} followed by {b}")
            if nums and nums[0] != 1:
                rep.err(path, f"first chapter is {nums[0]}, expected 1")

    chapters = re.split(r"^## Chapter (\d+)[^\n]*$", body, flags=re.M)
    has_markers = False
    for i in range(1, len(chapters), 2):
        chnum, content = chapters[i], chapters[i + 1]
        vs = [int(x) for x in re.findall(r"\*\*(\d+)\*\*", content)]
        if not vs:
            continue
        has_markers = True
        if vs[0] != 1:
            rep.err(path, f"ch{chnum}: first verse is {vs[0]}, expected 1")
        for a, b in zip(vs, vs[1:]):
            if b < a:
                rep.err(path, f"ch{chnum}: verse numbers decrease {a} -> {b}")
            elif b > a + 1:
                if fn not in VERSE_GAP_ALLOWLIST:
                    rep.err(path, f"ch{chnum}: verse gap {a} -> {b}")
            # b == a (repeated number) is tolerated: it occurs in the WEB source

    # 8. internal references
    for pat in INTERNAL_PATTERNS:
        if re.search(pat, text, re.I):
            rep.err(path, f"internal reference pattern: {pat}")
    title = meta.get("title") or ""
    if "88" in title:
        rep.err(path, "title still contains '88'")

    # 9. forbidden markers
    draft = str(meta.get("status", "")).lower() == "draft"
    if not draft:
        pats = list(FORBIDDEN_MARKERS_ALL)
        if meta.get("license") == "CC0-1.0":
            pats += FORBIDDEN_MARKERS_TRANSLATION
        for pat in pats:
            if re.search(pat, body):
                rep.err(path, f"forbidden marker '{pat.replace(chr(92), '')}' (file is not marked status: draft)")

    # 10. Ge'ez script outside [uncertain: ...] markers
    stripped = strip_uncertain_spans(body)
    if GEEZ_RE.search(stripped):
        rep.err(path, "Ge'ez script outside [uncertain: ...] markers")


def check_docs(rep):
    """Top-level Markdown docs: no internal references, no '88 books' claims."""
    for p in glob.glob(os.path.join(ROOT, "*.md")):
        if os.path.basename(p) == "RELEASE_PLAN.md":
            continue  # internal working document, not shipped
        with open(p, encoding="utf-8") as f:
            text = f.read()
        for pat in INTERNAL_PATTERNS:
            if re.search(pat, text, re.I):
                rep.err(p, f"internal reference pattern: {pat}")
        if re.search(r"\b88 (books|book|canonical|canonical books)\b", text, re.I):
            rep.err(p, "'88 books' claim in public doc")


def check_notes(rep):
    """Context notes: known book slugs, and anchors that exist in the book."""
    import build_site
    folder = os.path.join(ROOT, "notes")
    if not os.path.isdir(folder):
        return
    slugs = {}
    for p in books():
        slugs[re.sub(r"^\d+-", "", os.path.splitext(os.path.basename(p))[0])] = p
    for slug, notes_list in sorted(build_site.load_notes().items()):
        if slug not in slugs:
            rep.err(os.path.join(folder, slug + ".md"),
                    f"note file for unknown book '{slug}'")
            continue
        with open(slugs[slug], encoding="utf-8") as f:
            body = f.read()
        chapters = {}
        parts = re.split(r"^## Chapter (\d+)[^\n]*$", body, flags=re.M)
        for i in range(1, len(parts), 2):
            vs = [int(x) for x in re.findall(r"\*\*(\d+)\*\*", parts[i + 1])]
            chapters[int(parts[i])] = max(vs) if vs else 0
        for n in notes_list:
            where = f"notes/{slug}.md anchor {n['ch']}" + (f":{n['v1']}" if n["v1"] else "")
            if n["ch"] not in chapters:
                rep.err(os.path.join(folder, slug + ".md"),
                       f"{where}: no such chapter")
                continue
            for v in (n["v1"], n["v2"]):
                if v and v > chapters[n["ch"]]:
                    rep.err(os.path.join(folder, slug + ".md"),
                           f"{where}: verse {v} outside chapter {n['ch']}")


def main():
    rep = Report()
    paths = books()
    if not paths:
        print("error: no book files found", file=sys.stderr)
        return 1
    for p in paths:
        check_file(p, rep)
    check_docs(rep)
    check_notes(rep)
    if rep.errors:
        for e in rep.errors:
            print("ERROR:", e)
        print(f"\n{len(rep.errors)} error(s) across the corpus")
        return 1
    print(f"OK: {len(paths)} book files + docs pass all checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())