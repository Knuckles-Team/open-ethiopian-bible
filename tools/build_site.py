#!/usr/bin/env python3
"""Build the Open Ethiopian Bible website (a static site for GitHub Pages).

    python3 tools/build_site.py                       # writes _site/
    python3 tools/build_site.py --out /tmp/site       # another folder
    python3 tools/build_site.py --graph PATH          # add the study graph

The site is plain HTML, CSS and a little JavaScript, generated from the book
files under books/, the reader notes under site/ and, optionally, the
knowledge-graph cards of the `jesus-christ-ethiopian-bible-docs` skill graph
(Knuckles-Team/skill-graphs). Every book is its own page, readable without
JavaScript; scripts add reading settings, "continue reading", verse links and
full-text search. Standard library only.
"""

import argparse
import glob
import hashlib
import html
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render  # noqa: E402  (shared parsing helpers)

ROOT = render.ROOT
SITE_SRC = os.path.join(ROOT, "site")
REPO_URL = "https://github.com/Knuckles-Team/open-ethiopian-bible"
GRAPH_REPO_URL = "https://github.com/Knuckles-Team/skill-graphs"
GRAPH_DIR_IN_REPO = "skill_graphs/skills/jesus-christ-ethiopian-bible-docs"
GRAPH_GROUPS = [
    # (file prefix, section title, blurb)
    ("kg", "Knowledge graph",
     "Connections mined across the texts: people, titles, places, genealogies "
     "and the writers who mention them."),
    ("witnesses", "Ancient witnesses",
     "What writers outside the New Testament said about Jesus and the first "
     "Christians, in public-domain translations."),
    ("fathers", "The Fathers",
     "How the early church's own writers — Clement, Ignatius, Irenaeus, "
     "Origen, Eusebius and others — quote and comment on the text."),
    ("gospels", "Gospels beyond the four",
     "Apocryphal, gnostic and infancy gospels: what each preserves, and how "
     "it relates to the four the church reads."),
    ("canon", "Canon registers",
     "Registers of the Ethiopian canon, and of the books weighed and set aside."),
    ("legal", "Roman records",
     "Letters and rescripts from Roman governors and emperors that touch the "
     "earliest Christians."),
    ("modern", "Modern claims",
     "Later claims examined against the evidence: what each can and cannot bear."),
    ("archaeology", "Archaeology",
     "Inscriptions, buildings and objects from the world of the New Testament, "
     "with what each can and cannot show."),
    ("registry", "Registers",
     "Reference tables gathered from the sources."),
]

SECTION_LABEL = {
    "old-testament": "Old Testament",
    "new-testament": "New Testament",
    "broader-canon": "Broader canon",
    "supplementary": "Outside the canon",
}
SECTION_BLURB = {
    "old-testament": "The Law, the histories, the wisdom books and the prophets, "
                     "with the books the Ethiopian church reads alongside them: "
                     "1 Enoch, Jubilees, Meqabyan and more.",
    "new-testament": "The Gospels, Acts, the letters and Revelation.",
    "broader-canon": "Books of church order counted in the church's traditional "
                     "list of 81: how the church is governed, how it prays.",
    "supplementary": "Two works often associated with the Ethiopian Bible but not "
                     "part of its canon, kept here for reference.",
}

# Short names for the library and navigation, keyed by file stem without its number.
SHORT_NAMES = {
    "genesis": "Genesis", "exodus": "Exodus", "leviticus": "Leviticus",
    "numbers": "Numbers", "deuteronomy": "Deuteronomy", "joshua": "Joshua",
    "judges": "Judges", "ruth": "Ruth", "1-samuel": "1 Samuel", "2-samuel": "2 Samuel",
    "1-kings": "1 Kings", "2-kings": "2 Kings", "1-chronicles": "1 Chronicles",
    "2-chronicles": "2 Chronicles", "prayer-of-manasses": "Prayer of Manasseh",
    "jubilees": "Jubilees", "book-of-enoch": "1 Enoch", "ezra": "Ezra",
    "nehemiah": "Nehemiah", "1-esdras": "1 Esdras", "2-esdras": "2 Esdras",
    "tobit": "Tobit", "judith": "Judith", "esther": "Esther",
    "esther-greek": "Esther (Greek)", "meqabyan-i": "1 Meqabyan",
    "meqabyan-ii": "2 Meqabyan", "meqabyan-iii": "3 Meqabyan", "job": "Job",
    "psalms": "Psalms", "psalm-151": "Psalm 151", "proverbs": "Proverbs",
    "wisdom-of-solomon": "Wisdom", "ecclesiastes": "Ecclesiastes",
    "song-of-songs": "Song of Songs", "sirach": "Sirach", "isaiah": "Isaiah",
    "jeremiah": "Jeremiah", "lamentations": "Lamentations", "baruch": "Baruch",
    "letter-of-jeremiah": "Letter of Jeremiah", "4-baruch": "4 Baruch",
    "ezekiel": "Ezekiel", "daniel": "Daniel", "song-of-the-three": "Song of the Three",
    "susanna": "Susanna", "bel-and-the-dragon": "Bel and the Dragon",
    "hosea": "Hosea", "joel": "Joel", "amos": "Amos", "obadiah": "Obadiah",
    "jonah": "Jonah", "micah": "Micah", "nahum": "Nahum", "habakkuk": "Habakkuk",
    "zephaniah": "Zephaniah", "haggai": "Haggai", "zechariah": "Zechariah",
    "malachi": "Malachi", "matthew": "Matthew", "mark": "Mark", "luke": "Luke",
    "john": "John", "acts": "Acts", "romans": "Romans", "1-corinthians": "1 Corinthians",
    "2-corinthians": "2 Corinthians", "galatians": "Galatians", "ephesians": "Ephesians",
    "philippians": "Philippians", "colossians": "Colossians",
    "1-thessalonians": "1 Thessalonians", "2-thessalonians": "2 Thessalonians",
    "1-timothy": "1 Timothy", "2-timothy": "2 Timothy", "titus": "Titus",
    "philemon": "Philemon", "hebrews": "Hebrews", "james": "James", "1-peter": "1 Peter",
    "2-peter": "2 Peter", "1-john": "1 John", "2-john": "2 John", "3-john": "3 John",
    "jude": "Jude", "revelation": "Revelation", "sinodos-teezaz": "Sinodos: Te'ezaz",
    "book-of-the-covenant-syriac-parallel": "Testament of Our Lord",
    "didascalia": "Didascalia", "2-enoch": "2 Enoch", "1-clement": "1 Clement",
}

# Books featured on the home page as distinctive to the Ethiopian Bible.
FEATURED = ["book-of-enoch", "jubilees", "meqabyan-i", "4-baruch", "didascalia",
            "sinodos-teezaz"]

# Bookmark colours offered in the reader (order is stable; CSS uses --mk-c0..9).
MARK_COLORS = ["red", "rust", "gold", "green", "teal", "blue", "indigo", "violet", "plum", "sepia"]

# Extra abbreviations for linking scripture references in notes and cards.
REF_ALIASES = {
    "Gen": "genesis", "Ex": "exodus", "Exod": "exodus", "Lev": "leviticus",
    "Num": "numbers", "Deut": "deuteronomy", "Dt": "deuteronomy", "Josh": "joshua",
    "Judg": "judges", "1 Sam": "1-samuel", "2 Sam": "2-samuel", "1 Kgs": "1-kings",
    "2 Kgs": "2-kings", "1 Chr": "1-chronicles", "2 Chr": "2-chronicles",
    "Neh": "nehemiah", "Esth": "esther", "Ps": "psalms", "Psalm": "psalms",
    "Pss": "psalms", "Prov": "proverbs", "Eccl": "ecclesiastes", "Isa": "isaiah",
    "Is": "isaiah", "Jer": "jeremiah", "Lam": "lamentations", "Ezek": "ezekiel",
    "Dan": "daniel", "Hos": "hosea", "Mic": "micah", "Hab": "habakkuk",
    "Zeph": "zephaniah", "Hag": "haggai", "Zech": "zechariah", "Mal": "malachi",
    "Mt": "matthew", "Matt": "matthew", "Mk": "mark", "Lk": "luke", "Jn": "john",
    "Rom": "romans", "1 Cor": "1-corinthians", "2 Cor": "2-corinthians",
    "Gal": "galatians", "Eph": "ephesians", "Phil": "philippians", "Col": "colossians",
    "1 Thess": "1-thessalonians", "2 Thess": "2-thessalonians", "1 Tim": "1-timothy",
    "2 Tim": "2-timothy", "Heb": "hebrews", "Jas": "james", "1 Pet": "1-peter",
    "2 Pet": "2-peter", "1 Jn": "1-john", "2 Jn": "2-john", "3 Jn": "3-john",
    "Rev": "revelation", "Song of Solomon": "song-of-songs", "Song": "song-of-songs",
    "Wis": "wisdom-of-solomon", "Wisdom": "wisdom-of-solomon", "Sir": "sirach",
    "Ecclesiasticus": "sirach", "Bar": "baruch", "Tob": "tobit", "Jdt": "judith",
    "1 Enoch": "book-of-enoch", "Enoch": "book-of-enoch", "Jub": "jubilees",
    "1 Esd": "1-esdras", "2 Esd": "2-esdras", "4 Ezra": "2-esdras",
    "1 Meq": "meqabyan-i", "2 Meq": "meqabyan-ii", "3 Meq": "meqabyan-iii",
    "Qoheleth": "ecclesiastes", "Canticles": "song-of-songs",
}

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def roman_to_int(s):
    total, prev = 0, 0
    for ch in reversed(s.upper()):
        v = ROMAN.get(ch, 0)
        total = total - v if v < prev else total + v
        prev = max(prev, v)
    return total


def esc(s):
    return html.escape(s or "", quote=True)


def stem_slug(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    return re.sub(r"^\d+-", "", stem)


# ---------------------------------------------------------------- inline text

FN_REF_CARET = re.compile(r"\[\^(\d+)\]")


def inline_book(text, ctx):
    """Escape and mark up one paragraph of book text.

    ctx carries: chapter id (for verse anchors), whether numeric [n] refs are
    footnotes in this book, and a list that collects verse ids seen.
    """
    s = html.escape(text, quote=False)
    # Sources author indentation entities for quoted poetry; pass a small
    # whitelist through, everything else stays escaped.
    s = s.replace("&amp;emsp;", "&emsp;").replace("&amp;nbsp;", "&nbsp;")

    def verse(m):
        n = m.group(1)
        cid = ctx.get("chapter_id")
        if cid is None:
            return f'<sup class="v">{n}</sup>'
        vid = f"{cid}v{n}"
        if vid in ctx["used_ids"]:
            return f'<sup class="v">{n}</sup>'
        ctx["used_ids"].add(vid)
        return f'<sup class="v" id="{vid}"><a href="#{vid}">{n}</a></sup>'

    s = re.sub(r"\*\*(\d+)\*\*\s*", lambda m: verse(m) + " ", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\*\w])\*([^*\n]+?)\*(?![\*\w])", r"<em>\1</em>", s)
    s = re.sub(r"\[uncertain: ([^\]]*)\]",
               r'<span class="mk unc" title="Uncertain reading: the Ge&#x27;ez word is shown">'
               r'[uncertain: <span lang="gez">\1</span>]</span>', s)
    s = s.replace("[Ge'ez base incomplete]",
                  '<span class="mk gap" title="The Ge&#x27;ez base text breaks off here">'
                  "[Ge'ez base incomplete]</span>")
    s = FN_REF_CARET.sub(lambda m: f'<sup class="fn"><a href="#fn{m.group(1)}" '
                                   f'id="fr{m.group(1)}">{m.group(1)}</a></sup>', s)
    if ctx.get("numeric_footnotes"):
        s = re.sub(r"(?<![\w>])\[(\d+)\](?!\()",
                   lambda m: f'<sup class="fn"><a href="#fn{m.group(1)}">{m.group(1)}</a></sup>', s)
    return s


def plain(text):
    """Text for search: markup removed."""
    t = re.sub(r"\*\*\d+\*\*", " ", text)
    t = FN_REF_CARET.sub("", t)
    t = re.sub(r"[*_#]", "", t)
    t = t.replace("&emsp;", " ").replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- book parsing

def split_blocks(body):
    """Split a body into blocks separated by blank lines, keeping raw lines."""
    blocks, cur = [], []
    for line in body.split("\n"):
        if line.strip() == "":
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(line)
    if cur:
        blocks.append(cur)
    return blocks


CH_HEAD = re.compile(r"^Chapter\s+([0-9]+|[IVXLC]+)\.?(?:\s*[—–-]+\s*(.+))?\s*$", re.I)
CH_PSEUDO = re.compile(r"^Chapter\s+([IVXLC]+)\.\s*--\s*(.+)$")


def build_book(path, meta, body, short, slug):
    """Return (article_html, nav, search_entries, footnote_html)."""
    is_psalms = slug == "psalms"
    numeric_fn = bool(re.search(r"^\[\d+\]\s", body, re.M))
    ctx = {"chapter_id": None, "used_ids": set(), "numeric_footnotes": numeric_fn}
    out, nav, entries, notes = [], [], [], []
    group_count = 0
    groups_with_chapters = set()
    # first pass: detect whether chapter numbers repeat (multi-book files)
    seen, repeats = set(), False
    for line in body.split("\n"):
        m = re.match(r"^##\s+(.*)$", line.strip())
        if m:
            cm = CH_HEAD.match(m.group(1).strip())
            if cm:
                n = cm.group(1)
                if n in seen:
                    repeats = True
                seen.add(n)
    has_h2_chapters = bool(seen)
    para_no = 0
    section_open = False
    prev_was_heading = False
    title_skipped = False

    def open_section(sid, cls="chapter"):
        nonlocal section_open
        if section_open:
            out.append("</section>")
        out.append(f'<section class="{cls}" id="{sid}" aria-labelledby="{sid}-h">')
        section_open = True

    def unique(sid):
        base, i = sid, 2
        while sid in ctx["used_ids"]:
            sid = f"{base}-{i}"
            i += 1
        ctx["used_ids"].add(sid)
        return sid

    for block in split_blocks(body):
        first = block[0].strip()
        hm = re.match(r"^(#{1,3})\s+(.*)$", first)
        # footnote definitions
        if re.match(r"^\[\^(\d+)\]:", first):
            for line in block:
                fm = re.match(r"^\[\^(\d+)\]:\s*(.*)$", line.strip())
                if fm:
                    notes.append((fm.group(1), fm.group(2)))
                elif notes:
                    n, t = notes[-1]
                    notes[-1] = (n, t + " " + line.strip())
            continue
        if numeric_fn and re.match(r"^\[(\d+)\]\s", first):
            fm = re.match(r"^\[(\d+)\]\s*(.*)$", " ".join(l.strip() for l in block))
            notes.append((fm.group(1), fm.group(2)))
            continue
        if first == "---" and len(block) == 1:
            continue
        pseudo = CH_PSEUDO.match(first) if len(block) == 1 else None
        if hm or pseudo:
            if pseudo:
                level, text = 2, f"Chapter {roman_to_int(pseudo.group(1))}"
                rubric_after = pseudo.group(2).strip()
            else:
                level, text = len(hm.group(1)), hm.group(2).strip()
                rubric_after = None
                extra = [l.strip() for l in block[1:]]
            if level == 1:
                if not title_skipped:
                    title_skipped = True
                    continue
                level = 2
            cm = CH_HEAD.match(text.rstrip("."))  if level == 2 else None
            if level == 2 and (cm or pseudo):
                num_raw = cm.group(1) if cm else str(roman_to_int(pseudo.group(1)))
                num = int(num_raw) if num_raw.isdigit() else roman_to_int(num_raw)
                prefix = f"b{group_count}" if repeats and group_count else ""
                cid = unique(f"{prefix}c{num}")
                ctx["chapter_id"] = cid
                label = f"Psalm {num}" if is_psalms else f"Chapter {num}"
                open_section(cid)
                out.append(f'<h2 class="ch" id="{cid}-h"><span class="ch-word">'
                           f'{"Psalm" if is_psalms else "Chapter"}</span> '
                           f'<span class="ch-num">{num}</span></h2>')
                nav.append({"id": cid, "n": str(num), "label": label,
                            "group": group_count})
                groups_with_chapters.add(group_count)
                rub = rubric_after or (cm.group(2) if cm else None)
                if not pseudo and len(block) > 1:
                    rub = " ".join(([rub] if rub else []) + extra)
                if rub:
                    out.append(f'<p class="rubric">{inline_book(rub, ctx)}</p>')
                prev_was_heading = True
                continue
            if level == 2:
                group_count += 1
                gid = unique("g-" + render.slugify(text))
                ctx["chapter_id"] = None
                if section_open:
                    out.append("</section>")
                    section_open = False
                out.append(f'<h2 class="part" id="{gid}">{inline_book(text, ctx)}</h2>')
                nav.append({"id": gid, "label": text, "group": group_count, "part": True})
                if len(block) > 1:
                    out.append(f'<p class="rubric">{inline_book(" ".join(extra), ctx)}</p>')
                prev_was_heading = True
                continue
            # level 3 heading
            stm = re.match(r"^Statute\s+(\d+)", text)
            sid = unique(f"statute-{stm.group(1)}" if stm else render.slugify(text.rstrip("."))[:48].rstrip("-"))
            ctx["chapter_id"] = sid if not has_h2_chapters else ctx["chapter_id"]
            if not has_h2_chapters:
                open_section(sid, "chapter minor")
                sm = re.match(r"^Statute\s+(\d+)\.?\s*(.*)$", text)
                nav.append({"id": sid, "n": sm.group(1) if sm else "",
                            "label": text.rstrip("."), "group": group_count, "minor": True})
            tm = re.match(r"^(Statute\s+\d+\.?)\s*(.*)$", text)
            if tm and tm.group(2):
                out.append(f'<h3 id="{sid}-h"><span class="st">{esc(tm.group(1).rstrip("."))}</span>'
                           f'<span class="st-t">{inline_book(tm.group(2), ctx)}</span></h3>')
            else:
                out.append(f'<h3 id="{sid}-h">{inline_book(re.sub(r"^(Statute\s+\d+)\.$", r"\1", text), ctx)}</h3>')
            if len(block) > 1:
                out.append(f'<p class="rubric">{inline_book(" ".join(l.strip() for l in block[1:]), ctx)}</p>')
            prev_was_heading = True
            continue

        # paragraph
        raw_lines = block
        quoted = all(re.match(r"^\s*>", l) for l in raw_lines)
        if quoted:
            qlines = [re.sub(r"^\s*>\s?", "", l).rstrip() for l in raw_lines]
            qlines = [l for l in qlines if l.strip()]
            text = " ".join(qlines)
        else:
            text = " ".join(l.strip() for l in raw_lines)
        if prev_was_heading and text.isupper() is False and re.fullmatch(r"[^a-z]+", text) \
                and len(text) > 8:
            out.append(f'<p class="rubric">{inline_book(text, ctx)}</p>')
            prev_was_heading = False
            continue
        prev_was_heading = False
        para_no += 1
        pid = f"p{para_no}"
        poetry = len(raw_lines) > 1 and all(re.match(r"^\s{3,}\S", l) for l in raw_lines)
        if quoted:
            # A quoted passage (scripture within scripture): keep its lines.
            inner = "<br>".join(inline_book(l, ctx) for l in qlines)
            out.append(f'<blockquote id="{pid}">{inner}</blockquote>')
        elif poetry:
            inner = "<br>".join(inline_book(l.strip(), ctx) for l in raw_lines)
            out.append(f'<p class="poetry" id="{pid}">{inner}</p>')
        else:
            out.append(f'<p id="{pid}">{inline_book(text, ctx)}</p>')
        # search entries: per verse where verses exist, else per paragraph
        cid = ctx.get("chapter_id")
        chap_label = next((n["label"] for n in reversed(nav) if n["id"] == cid), "") if cid else ""
        parts = re.split(r"\*\*(\d+)\*\*", text)
        if len(parts) > 1 and cid:
            if parts[0].strip():
                entries.append([pid, chap_label, plain(parts[0])])
            for i in range(1, len(parts), 2):
                v, t = parts[i], parts[i + 1] if i + 1 < len(parts) else ""
                cnum = next((n["n"] for n in nav if n["id"] == cid), "")
                lab = f"{cnum}:{v}" if cnum else v
                entries.append([f"{cid}v{v}", lab, plain(t)])
        else:
            if plain(text):
                entries.append([pid, chap_label, plain(text)])
    if section_open:
        out.append("</section>")
    # Translation notes join the search index, so variant spellings and
    # cross-references tucked inside notes are discoverable like any verse.
    for n, t in notes:
        txt = plain(t)
        if txt:
            entries.append([f"fn{n}", "Translation note", txt])
    foot = ""
    if notes:
        items = []
        for n, t in notes:
            back = f' <a class="fn-back" href="#fr{n}" aria-label="Back to text">↩</a>' \
                if f'id="fr{n}"' in "".join(out) else ""
            items.append(f'<li id="fn{n}" value="{esc(n)}">{inline_book(t, {"used_ids": set()})}{back}</li>')
        foot = ('<details class="notes"><summary>Translation notes '
                f'<span class="count">{len(notes)}</span></summary><ol>' + "".join(items) + "</ol></details>")
    return "\n".join(out), nav, entries, foot


# ---------------------------------------------------------------- Markdown (notes, essays, cards)

class RefLinker:
    """Turn scripture references such as "Mt 1:1-17" or "Genesis 3:15" into
    links to the reader."""

    def __init__(self, books_by_slug, root_rel):
        self.books = books_by_slug
        self.root = root_rel
        names = {}
        for slug, b in books_by_slug.items():
            names[b["short"]] = slug
            if b["meta"].get("canon_book"):
                names.setdefault(b["meta"]["canon_book"], slug)
        names["Psalms"] = "psalms"
        names["Song of Songs"] = "song-of-songs"
        for k, v in REF_ALIASES.items():
            if v in books_by_slug:
                names.setdefault(k, v)
        names = {k: v for k, v in names.items() if v in books_by_slug and len(k) >= 2}
        self.names = names
        alts = sorted(names, key=len, reverse=True)
        self.rx = re.compile(
            r"(?<![\w>])(" + "|".join(re.escape(a) for a in alts) + r")\.?\s+(\d{1,3})(?::(\d{1,3})(?:[-–]\d{1,3}(?::\d{1,3})?)?|(?=[\s,;.)]|$))")
        # continuation like "; 2:1-3" after a reference uses the previous book
        self.cont = re.compile(r"^(\s*[;,]\s*)(\d{1,3}):(\d{1,3})((?:[-–]\d{1,3})?)")

    def target(self, slug, ch, v):
        b = self.books[slug]
        cid = b["chapter_ids"].get(str(ch))
        if not cid:
            return None
        frag = f"{cid}v{v}" if v and f"{cid}v{v}" in b["anchor_ids"] else cid
        return f"{self.root}read/{slug}.html#{frag}"

    def link(self, escaped):
        out, pos = [], 0
        for m in self.rx.finditer(escaped):
            slug = self.names[m.group(1)]
            url = self.target(slug, m.group(2), m.group(3))
            if not url:
                continue
            out.append(escaped[pos:m.start()])
            out.append(f'<a class="ref" href="{url}">{m.group(0)}</a>')
            pos = m.end()
            # continuations: "; 3:4-6"
            while True:
                c = self.cont.match(escaped, pos) if False else self.cont.match(escaped[pos:])
                if not c:
                    break
                u2 = self.target(slug, c.group(2), c.group(3))
                if not u2:
                    break
                out.append(c.group(1))
                out.append(f'<a class="ref" href="{u2}">{c.group(0)[len(c.group(1)):]}</a>')
                pos += c.end()
        out.append(escaped[pos:])
        return "".join(out)


def md_inline(text, linker=None, link_map=None):
    """Inline Markdown for essays and cards: links, code, bold, italics,
    scripture references."""
    store = []

    def keep(fragment):
        store.append(fragment)
        return f"\x00{len(store) - 1}\x00"

    def mdlink(m):
        label, url = m.group(1), m.group(2).strip()
        if link_map:
            url = link_map(url)
        if url is None:
            return keep(md_inline(label, linker))
        ext = url.startswith("http")
        attr = ' rel="noopener" target="_blank"' if ext else ""
        return keep(f'<a href="{esc(url)}"{attr}>{md_inline(label, None)}</a>')

    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", mdlink, text)
    t = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{html.escape(m.group(1))}</code>"), t)
    t = re.sub(r"<(https?://[^>\s]+)>", lambda m: keep(
        f'<a href="{esc(m.group(1))}" rel="noopener" target="_blank">{html.escape(m.group(1))}</a>'), t)
    t = html.escape(t, quote=False)
    if linker:
        t = linker.link(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\*\w])\*([^*\n]+?)\*(?![\*\w])", r"<em>\1</em>", t)
    t = re.sub(r"(?<![\w])_([^_\n]+?)_(?![\w])", r"<em>\1</em>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: store[int(m.group(1))], t)


def md_to_html(md, linker=None, link_map=None, heading_offset=0, toc=None):
    """Block Markdown: headings, paragraphs, lists, quotes, tables, rules, and
    two custom blocks: ':::timeline' (rows 'when | title | text') and
    ':::note' (a highlighted aside)."""
    # HTML comments are hidden metadata (fetch provenance in graph cards and
    # elsewhere); they are not content and must never surface as escaped text.
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = md.split("\n")
    out, i = [], 0
    used = set()
    il = lambda s: md_inline(s, linker, link_map)  # noqa: E731

    def is_block_start(s):
        return (re.match(r"^(#{1,6})\s", s) or re.match(r"^\s*([-*+]|\d+\.)\s", s)
                or s.startswith(">") or s.startswith("|") or s.startswith(":::")
                or re.match(r"^-{3,}\s*$", s))

    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith(":::"):
            kind = s[3:].strip()
            body = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                body.append(lines[i])
                i += 1
            i += 1
            if kind == "timeline":
                items = []
                for row in body:
                    if not row.strip():
                        continue
                    when, _, rest = row.partition("|")
                    title, _, text = rest.partition("|")
                    items.append(f'<li><div class="tl-when">{il(when.strip())}</div>'
                                 f'<div class="tl-body"><h3>{il(title.strip())}</h3>'
                                 f'<p>{il(text.strip())}</p></div></li>')
                out.append('<ol class="timeline">' + "".join(items) + "</ol>")
            else:
                out.append(f'<aside class="callout">{md_to_html(chr(10).join(body), linker, link_map)}</aside>')
            continue
        hm = re.match(r"^(#{1,6})\s+(.*)$", s)
        if hm:
            level = min(6, len(hm.group(1)) + heading_offset)
            text = hm.group(2).strip()
            sid = render.slugify(re.sub(r"[`*_]", "", text))
            base, k = sid, 2
            while sid in used:
                sid = f"{base}-{k}"
                k += 1
            used.add(sid)
            if toc is not None and level == 2:
                toc.append((sid, re.sub(r"[`*_]", "", text)))
            out.append(f'<h{level} id="{sid}">{il(text)}</h{level}>')
            i += 1
            continue
        if re.match(r"^-{3,}\s*$", s):
            out.append("<hr>")
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            head, body_rows = cells[0], [r for r in cells[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
            def table(hd, rows_):
                th = "".join(f"<th>{il(c)}</th>" for c in hd)
                trs = "".join("<tr>" + "".join(f"<td>{il(c)}</td>" for c in r) + "</tr>" for r in rows_)
                return f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'
            sec_col = next((k for k, c in enumerate(head) if c.strip().lower() == "section"), None)
            if sec_col is not None and len(body_rows) > 8:
                # long tables grouped by a "Section" column: one heading per section
                hd = head[:sec_col] + head[sec_col + 1:]
                groups = []
                for r in body_rows:
                    key = r[sec_col] if sec_col < len(r) else ""
                    if not groups or groups[-1][0] != key:
                        groups.append((key, []))
                    groups[-1][1].append(r[:sec_col] + r[sec_col + 1:])
                for key, rows_ in groups:
                    sid = render.slugify(key)[:60].rstrip("-") or "section"
                    base, k = sid, 2
                    while sid in used:
                        sid = f"{base}-{k}"
                        k += 1
                    used.add(sid)
                    if toc is not None:
                        toc.append((sid, key))
                    out.append(f'<h3 class="tbl-sec" id="{sid}">{il(key)}</h3>' + table(hd, rows_))
                continue
            out.append(table(head, body_rows))
            continue
        if s.startswith(">"):
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote>{md_to_html(chr(10).join(q), linker, link_map)}</blockquote>")
            continue
        lm = re.match(r"^\s*([-*+]|\d+\.)\s+(.*)$", line)
        if lm:
            ordered = lm.group(1)[0].isdigit()
            items = []
            while i < len(lines):
                cur = lines[i]
                m2 = re.match(r"^\s*([-*+]|\d+\.)\s+(.*)$", cur)
                if m2:
                    items.append(m2.group(2).strip())
                elif cur.strip() and cur.startswith((" ", "\t")) and items:
                    items[-1] += " " + cur.strip()
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{il(it)}</li>" for it in items) + f"</{tag}>")
            continue
        para = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not is_block_start(lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{il(' '.join(para))}</p>")
    return "\n".join(out)


def read_md_with_meta(path):
    meta, body = render.parse_frontmatter(render.read_text(path))
    return meta, body


# ---------------------------------------------------------------- page chrome

ICONS = {
    "cross": ('<svg class="logo" viewBox="0 0 64 64" aria-hidden="true"><g fill="none" '
              'stroke="currentColor" stroke-width="3.2" stroke-linejoin="round">'
              '<path d="M32 4l6 6-6 6-6-6z"/><path d="M32 48l6 6-6 6-6-6z"/>'
              '<path d="M4 32l6-6 6 6-6 6z"/><path d="M48 32l6-6 6 6-6 6z"/>'
              '<path d="M28 16h8v12h12v8H36v12h-8V36H16v-8h12z"/>'
              '<circle cx="32" cy="32" r="3.2"/></g></svg>'),
    "settings": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 18h3.2L12 5l4.8 13H20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M8.5 13.5h7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "list": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 6h14M5 12h14M5 18h9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M16 16l4.5 4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "theme": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    "left": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 5.5L8 12l6.5 6.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "right": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 5.5L16 12l-6.5 6.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "close": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "bookmark": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5h10V19.5l-5-3.4-5 3.4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
}

THEME_BOOT = ("<script>(function(){try{var s=JSON.parse(localStorage.getItem('oeb:settings')||'{}');"
              "var d=document.documentElement;if(s.theme)d.dataset.theme=s.theme;"
              "if(s.size)d.style.setProperty('--read-size',s.size+'px');"
              "if(s.font)d.dataset.font=s.font;if(s.width)d.dataset.width=s.width;"
              "if(s.verses===false)d.dataset.verses='off';}catch(e){}})();</script>")


class Site:
    def __init__(self, out, base_url, has_study):
        self.out = out
        self.base_url = base_url.rstrip("/") + "/" if base_url else ""
        self.has_study = has_study
        self.pages = []
        h = hashlib.sha256()
        for name in ("style.css", "app.js"):
            with open(os.path.join(SITE_SRC, "assets", name), "rb") as f:
                h.update(f.read())
        self.version = h.hexdigest()[:10]

    def nav(self, root, active):
        items = [("index.html#library", "Books", "books"), ("history/index.html", "History", "history")]
        if self.has_study:
            items.append(("study/index.html", "Study", "study"))
        items += [("search.html", "Search", "search"), ("about.html", "About", "about")]
        links = "".join(
            f'<a href="{root}{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a>'
            for href, label, key in items)
        return links

    def write(self, rel, title, body, *, root, active="", description="", body_class="",
              header_extra="", full_title=None):
        page_title = full_title or (f"{title} · Open Ethiopian Bible" if title else "Open Ethiopian Bible")
        canon = f'<link rel="canonical" href="{self.base_url}{rel}">' if self.base_url else ""
        og = (f'<meta property="og:title" content="{esc(page_title)}">'
              f'<meta property="og:description" content="{esc(description)}">'
              f'<meta property="og:type" content="website">'
              + (f'<meta property="og:url" content="{self.base_url}{rel}">' if self.base_url else ""))
        doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(page_title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#7d1d14">
{canon}{og}
<link rel="icon" href="{root}assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}assets/style.css?v={self.version}">
{THEME_BOOT}
</head>
<body class="{body_class}" data-root="{root}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <div class="site-head-in">
    <a class="brand" href="{root}index.html" aria-label="Open Ethiopian Bible">{ICONS["cross"]}<span>Open Ethiopian Bible</span></a>
    <nav class="site-nav" id="site-nav" aria-label="Main">{self.nav(root, active)}</nav>
    <div class="head-tools">
      <a class="icon-btn" href="{root}search.html" aria-label="Search">{ICONS["search"]}</a>
      <button class="icon-btn" type="button" data-action="theme" aria-label="Change colour theme">{ICONS["theme"]}</button>
      <button class="icon-btn menu-btn" type="button" data-action="menu" aria-label="Menu" aria-expanded="false" aria-controls="site-nav">{ICONS["menu"]}</button>
    </div>
  </div>
  {header_extra}
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="site-foot">
  <div class="band" aria-hidden="true"></div>
  <div class="foot-in">
    <div class="foot-brand">{ICONS["cross"]}<div><strong>Open Ethiopian Bible</strong>
      <p>An English Bible following the canon of the Ethiopian Orthodox Tewahedo Church.
      Every text is in the public domain: read it, copy it, share it, build on it.</p></div></div>
    <div class="foot-links">
      <a href="{root}index.html#library">All books</a>
      <a href="{root}history/index.html">History</a>
      {'<a href="' + root + 'study/index.html">Study</a>' if self.has_study else ''}
      <a href="{root}about.html">About this edition</a>
      <a href="{REPO_URL}" rel="noopener">Source on GitHub</a>
    </div>
    <p class="fine">Public domain (CC0 1.0). {esc(render.DISCLAIMER)}</p>
  </div>
</footer>
<script src="{root}assets/app.js?v={self.version}" defer></script>
</body>
</html>
"""
        dest = os.path.join(self.out, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(doc)
        self.pages.append(rel)


# ---------------------------------------------------------------- content loading

def load_intros():
    path = os.path.join(SITE_SRC, "book-intros.md")
    intros = {}
    if not os.path.exists(path):
        return intros
    text = render.read_text(path)
    for chunk in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, rest = chunk.partition("\n")
        key = head.strip()
        tag = ""
        tm = re.match(r"\s*tagline:\s*(.+)\n", rest)
        if tm:
            tag = tm.group(1).strip()
            rest = rest[tm.end():]
        intros[key] = {"tagline": tag, "intro": rest.strip()}
    return intros


def load_books(intros):
    books = []
    for path in render.books():
        meta, body = render.parse_frontmatter(render.read_text(path))
        section = os.path.basename(os.path.dirname(path))
        slug = stem_slug(path)
        short = SHORT_NAMES.get(slug, meta.get("title", slug))
        key = f"{section}/{os.path.splitext(os.path.basename(path))[0]}"
        intro = intros.get(key, {})
        books.append({"path": path, "meta": meta, "body": body, "section": section,
                      "slug": slug, "short": short, "key": key,
                      "tagline": intro.get("tagline", ""), "intro": intro.get("intro", ""),
                      "words": int(meta.get("words") or render.count_words(body))})
    slugs = [b["slug"] for b in books]
    dupes = {s for s in slugs if slugs.count(s) > 1}
    if dupes:
        raise SystemExit(f"duplicate book slugs: {sorted(dupes)}")
    return books


def source_short(meta):
    s = meta.get("text_source", "")
    for key, label in [("World English Bible", "World English Bible"),
                       ("Charles", "R. H. Charles"), ("Horner", "G. W. Horner, 1904"),
                       ("Cooper", "Cooper & Maclean, 1902"), ("Harden", "J. M. Harden, 1920"),
                       ("Platt", "R. H. Platt, 1926"), ("Ante-Nicene", "Ante-Nicene Fathers"),
                       ("ANF", "Ante-Nicene Fathers")]:
        if key in s:
            if key == "Charles":
                return "R. H. Charles, 1917" if "1917" in s else "R. H. Charles, 1913"
            return label
    if "Translated from the Ge'ez by Audel Rouhi" in s:
        return "New translation from the Ge'ez"
    if "Translated from the Greek by Audel Rouhi" in s:
        return "New translation from the Greek"
    return s[:60]


def badges(b):
    out = []
    m = b["meta"]
    if m.get("license") == "CC0-1.0":
        out.append('<span class="badge new">New translation</span>')
    if b["slug"] in ("book-of-enoch", "jubilees", "meqabyan-i", "meqabyan-ii", "meqabyan-iii",
                     "4-baruch"):
        out.append('<span class="badge eth">Ethiopian canon</span>')
    if b["section"] == "supplementary":
        out.append('<span class="badge out">Outside the canon</span>')
    return "".join(out)


# ---------------------------------------------------------------- page builders

def reading_minutes(words):
    m = max(1, round(words / 230))
    if m < 60:
        return f"{m} min read"
    h, r = divmod(m, 60)
    return f"{h} h {r} min read" if r else f"{h} h read"


def nav_drawer(b):
    """The contents drawer (also a no-JS details list)."""
    groups, cur = [], None
    for n in b["nav"]:
        if n.get("part"):
            cur = {"title": n["label"], "id": n["id"], "items": []}
            groups.append(cur)
            continue
        if cur is None:
            cur = {"title": "", "id": "", "items": []}
            groups.append(cur)
        cur["items"].append(n)
    html_parts = []
    for g in groups:
        if g["title"]:
            html_parts.append(f'<h3><a href="#{g["id"]}">{esc(g["title"])}</a></h3>')
        if not g["items"]:
            continue
        numeric = all(it.get("n") for it in g["items"]) and not any(it.get("minor") for it in g["items"])
        if numeric:
            html_parts.append('<div class="ch-grid">' + "".join(
                f'<a href="#{it["id"]}" data-ch="{it["id"]}">{esc(it["n"])}</a>' for it in g["items"]) + "</div>")
        else:
            html_parts.append('<ul class="ch-list">' + "".join(
                f'<li><a href="#{it["id"]}" data-ch="{it["id"]}">{esc(it["label"])}</a></li>'
                for it in g["items"]) + "</ul>")
    return "".join(html_parts)


def book_switcher(cur, books):
    """The 'switch book' picker shown at the top of the contents drawer."""
    parts = []
    for sec in ("old-testament", "new-testament", "broader-canon", "supplementary"):
        grp = [x for x in books if x["section"] == sec]
        if not grp:
            continue
        opts = "".join(
            f'<option value="{x["slug"]}"{" selected" if x["slug"] == cur["slug"] else ""}>{esc(x["short"])}</option>'
            for x in grp)
        parts.append(f'<optgroup label="{esc(SECTION_LABEL[sec])}">{opts}</optgroup>')
    return ('<div class="drawer-books"><label for="book-jump">Switch book</label>'
            f'<select id="book-jump">{"".join(parts)}</select></div>')


def build_reader(site, b, prev_b, next_b, linker, all_books):
    root = "../"
    m = b["meta"]
    facts = [SECTION_LABEL[b["section"]], source_short(m),
             "Public domain" if m.get("license") != "CC0-1.0" else "CC0 public domain",
             reading_minutes(b["words"])]
    chapters = [n for n in b["nav"] if not n.get("part")]
    if chapters and not chapters[0].get("minor"):
        facts.insert(2, f'{len(chapters)} {"psalms" if b["slug"] == "psalms" else "chapters"}')
    intro_html = md_to_html(b["intro"], linker) if b["intro"] else ""
    marker_key = ""
    if "[uncertain:" in b["body"]:
        marker_key = ('<aside class="callout key"><p><strong>Reading the markers.</strong> '
                      '<span class="mk unc">[uncertain: …]</span> follows a word or phrase whose reading '
                      'is doubtful, with the Ge\'ez in question; <span class="mk gap">[Ge\'ez base incomplete]</span> '
                      'marks a verse where the Ge\'ez base itself breaks off.</p></aside>')
    note = m.get("note")
    source_line = esc(m.get("text_source", ""))
    about = f"""
<details class="about-book"{' open' if b["section"] != "new-testament" and b["slug"] in FEATURED else ''}>
  <summary>About this book</summary>
  <div class="about-in">
    {intro_html}
    <dl class="facts">
      <div><dt>Source</dt><dd>{source_line}</dd></div>
      {f'<div><dt>Note</dt><dd>{esc(note)}</dd></div>' if note else ''}
      <div><dt>Licence</dt><dd>{'Dedicated to the public domain (CC0 1.0)' if m.get('license') == 'CC0-1.0' else 'Public domain'}</dd></div>
      <div><dt>File</dt><dd><a href="{REPO_URL}/blob/main/books/{b['section']}/{os.path.basename(b['path'])}" rel="noopener">books/{b['section']}/{os.path.basename(b['path'])}</a></dd></div>
    </dl>
  </div>
</details>"""
    drawer = nav_drawer(b)
    has_toc = bool(chapters) and len(b["nav"]) > 1
    pager = []
    if prev_b:
        pager.append(f'<a class="pager-prev" href="{prev_b["slug"]}.html"><span>Previous book</span><strong>{esc(prev_b["short"])}</strong></a>')
    else:
        pager.append("<span></span>")
    if next_b:
        pager.append(f'<a class="pager-next" href="{next_b["slug"]}.html"><span>Next book</span><strong>{esc(next_b["short"])}</strong></a>')
    switcher = book_switcher(b, all_books)
    dots = "".join(f'<button type="button" class="mk-dot c{i}" data-c="{i}" aria-label="Bookmark in {name}"></button>'
                   for i, name in enumerate(MARK_COLORS))
    marks_ui = f"""
<div class="drawer" id="marks" role="dialog" aria-modal="true" aria-label="Your bookmarks" hidden>
  <div class="drawer-panel">
    <div class="drawer-head"><strong>Your bookmarks</strong><button class="icon-btn" type="button" data-action="close" aria-label="Close">{ICONS["close"]}</button></div>
    <div class="drawer-body">
      <p class="marks-empty" id="marks-empty" hidden>No bookmarks yet. While reading, open the bookmark button in the bar above and choose a colour for the verse you are on.</p>
      <div id="marks-list"></div>
    </div>
  </div>
</div>
<div class="popover markpop" id="markpop" role="dialog" aria-label="Bookmark this verse" hidden>
  <p class="markpop-ref" id="markpop-ref">Scroll to a verse, then choose a colour.</p>
  <div class="mark-dots" role="group" aria-label="Bookmark colours">{dots}</div>
  <p class="markpop-state" id="markpop-state" hidden></p>
  <button type="button" class="markpop-all" data-action="marks-open">Your bookmarks <span id="markpop-count"></span></button>
</div>"""
    notes = b.get("context_notes") or []
    note_chip = ""
    if notes:
        n = len(notes)
        href = f' href="#{notes[0]["id"]}"' if notes[0].get("id") else ""
        note_chip = (f'<a class="rb-notes"{href} title="Context notes written for this book — '
                     f'jump to the first">{n} note{"s" if n != 1 else ""}</a>')
    cite = b.get("cite_cards") or []
    cards_strip = ""
    if cite:
        items = "".join(f'<li><a href="../study/{cs}.html">{esc(t.replace("Knowledge graph: ", ""))}</a></li>'
                        for cs, t in cite)
        cards_strip = (f'<aside class="book-cards"><h2>In the study graph</h2>'
                       f'<p class="fine">Evidence cards that quote verses in this book — '
                       f'the verses carry a ◈ marker in the text above, and each card links its sources.</p>'
                       f'<ul>{items}</ul></aside>')
    bar = f"""
<div class="readbar" id="readbar">
  <div class="readbar-in">
    <button class="rb-btn" type="button" data-action="contents" aria-controls="contents" aria-expanded="false"{'' if has_toc else ' hidden'}>{ICONS["list"]}<span class="rb-label"><span class="rb-book">{esc(b["short"])}</span> <span class="rb-ch" id="rb-ch"></span></span></button>
    <span class="rb-title"{' hidden' if has_toc else ''}>{esc(b["short"])}</span>
    <div class="rb-right">
      {note_chip}
      <button class="icon-btn" type="button" data-action="prev-ch" aria-label="Previous chapter"{'' if has_toc else ' hidden'}>{ICONS["left"]}</button>
      <button class="icon-btn" type="button" data-action="next-ch" aria-label="Next chapter"{'' if has_toc else ' hidden'}>{ICONS["right"]}</button>
      <button class="icon-btn marks-btn" type="button" data-action="markpop" aria-label="Bookmark this verse" aria-controls="markpop" aria-expanded="false">{ICONS["bookmark"]}<span class="mark-badge" id="mark-badge" hidden></span></button>
      <button class="icon-btn" type="button" data-action="settings" aria-label="Reading settings" aria-controls="settings" aria-expanded="false">{ICONS["settings"]}</button>
    </div>
  </div>
  <div class="progress" aria-hidden="true"><span id="progress"></span></div>
</div>"""
    body = f"""
<div class="reader" data-book="{b['slug']}" data-title="{esc(b['short'])}">
  <header class="book-head">
    <p class="eyebrow">{esc(SECTION_LABEL[b['section']])}</p>
    <h1>{esc(m.get('title', b['short']))}</h1>
    {f'<p class="tagline">{esc(b["tagline"])}</p>' if b['tagline'] else ''}
    <div class="badges">{badges(b)}</div>
    <ul class="book-facts">{''.join(f'<li>{esc(f)}</li>' for f in facts)}</ul>
  </header>
  {about}
  {marker_key}
  {f'<details class="toc-inline"><summary>Contents</summary><div class="drawer-body">{drawer}</div></details>' if has_toc else ''}
  <article class="text" id="text" lang="en">
{b['html']}
  </article>
  {b['notes']}
  {cards_strip}
  <nav class="pager" aria-label="Books">{''.join(pager)}</nav>
</div>
<div class="drawer" id="contents" role="dialog" aria-modal="true" aria-label="Contents of {esc(b['short'])}" hidden>
  <div class="drawer-panel">
    <div class="drawer-head"><strong>{esc(b['short'])}</strong><button class="icon-btn" type="button" data-action="close" aria-label="Close">{ICONS["close"]}</button></div>
    {switcher}
    <div class="drawer-body">{drawer}</div>
  </div>
</div>
{marks_ui}
<div class="popover settings" id="settings" role="dialog" aria-label="Reading settings" hidden>
  <div class="set-row"><span>Theme</span><div class="seg" data-setting="theme">
    <button type="button" data-value="parchment">Parchment</button><button type="button" data-value="light">Light</button><button type="button" data-value="dark">Dark</button></div></div>
  <div class="set-row"><span>Text size</span><div class="seg"><button type="button" data-action="size-down" aria-label="Smaller text">A−</button><button type="button" data-action="size-up" aria-label="Larger text">A+</button></div></div>
  <div class="set-row"><span>Typeface</span><div class="seg" data-setting="font"><button type="button" data-value="serif">Serif</button><button type="button" data-value="sans">Sans</button></div></div>
  <div class="set-row"><span>Line length</span><div class="seg" data-setting="width"><button type="button" data-value="narrow">Narrow</button><button type="button" data-value="wide">Wide</button></div></div>
  <div class="set-row"><span>Verse numbers</span><div class="seg" data-setting="verses"><button type="button" data-value="on">Show</button><button type="button" data-value="off">Hide</button></div></div>
</div>
<div class="toast" id="toast" role="status" aria-live="polite" hidden></div>
"""
    desc = b["tagline"] or f"Read {b['short']} in the Open Ethiopian Bible."
    site.write(f"read/{b['slug']}.html", b["short"], body, root=root, active="books",
               description=desc, body_class="page-reader", header_extra=bar)


def book_tile(b, root, show_section=False):
    chapters = len([n for n in b["nav"] if not n.get("part") and not n.get("minor")])
    meta_bits = [f"{chapters} ch." if chapters else "", reading_minutes(b["words"])]
    return (f'<a class="tile" href="{root}read/{b["slug"]}.html" data-name="{esc((b["short"] + " " + b["meta"].get("title", "")).lower())}">'
            f'<span class="tile-name">{esc(b["short"])}</span>'
            f'<span class="tile-tag">{esc(b["tagline"])}</span>'
            f'<span class="tile-meta">{badges(b)}<span>{" · ".join(x for x in meta_bits if x)}</span></span></a>')


OT_GROUPS = [
    ("The Law", ["genesis", "exodus", "leviticus", "numbers", "deuteronomy"]),
    ("History", ["joshua", "judges", "ruth", "1-samuel", "2-samuel", "1-kings", "2-kings",
                 "1-chronicles", "2-chronicles", "prayer-of-manasses", "jubilees", "book-of-enoch",
                 "ezra", "nehemiah", "1-esdras", "2-esdras", "tobit", "judith", "esther",
                 "esther-greek", "meqabyan-i", "meqabyan-ii", "meqabyan-iii"]),
    ("Wisdom and poetry", ["job", "psalms", "psalm-151", "proverbs", "wisdom-of-solomon",
                           "ecclesiastes", "song-of-songs", "sirach"]),
    ("The prophets", None),  # everything else
]
NT_GROUPS = [
    ("Gospels and Acts", ["matthew", "mark", "luke", "john", "acts"]),
    ("Letters", None),
    ("Prophecy", ["revelation"]),
]


def grouped(books, groups):
    rest = [b for b in books]
    named = {}
    for title, slugs in groups:
        if slugs:
            named[title] = [b for b in books if b["slug"] in slugs]
            rest = [b for b in rest if b["slug"] not in slugs]
    out = []
    for title, slugs in groups:
        out.append((title, named[title] if slugs else rest))
    return out


def build_home(site, books, by_slug, essays):
    root = ""
    total_words = sum(b["words"] for b in books)
    featured = []
    for slug in FEATURED:
        b = by_slug.get(slug)
        if not b:
            continue
        name = "Meqabyan I–III" if slug == "meqabyan-i" else b["short"]
        featured.append(f'<a class="feature" href="read/{slug}.html"><span class="feature-k">{esc(SECTION_LABEL[b["section"]])}</span>'
                        f'<h3>{esc(name)}</h3><p>{esc(b["tagline"])}</p><span class="more">Read {esc(name)} →</span></a>')
    lib = []
    for sec in ["old-testament", "new-testament", "broader-canon", "supplementary"]:
        sbooks = [b for b in books if b["section"] == sec]
        if not sbooks:
            continue
        if sec == "old-testament":
            parts = grouped(sbooks, OT_GROUPS)
        elif sec == "new-testament":
            parts = grouped(sbooks, NT_GROUPS)
        else:
            parts = [("", sbooks)]
        inner = []
        for title, bl in parts:
            if not bl:
                continue
            if title:
                inner.append(f'<h4 class="lib-sub">{esc(title)}</h4>')
            inner.append('<div class="tiles">' + "".join(book_tile(b, root) for b in bl) + "</div>")
        lib.append(f'<section class="lib-sec" id="lib-{sec}"><header><h3>{esc(SECTION_LABEL[sec])}</h3>'
                   f'<p>{esc(SECTION_BLURB[sec])}</p></header>{"".join(inner)}</section>')
    essay_cards = "".join(
        f'<a class="essay-card" href="history/{e["slug"]}.html"><span class="ek">{esc(e["kicker"])}</span>'
        f'<h3>{esc(e["title"])}</h3><p>{esc(e["summary"])}</p></a>' for e in essays[:4])
    body = f"""
<section class="hero">
  <div class="hero-in">
    <p class="hero-geez" lang="gez" aria-hidden="true">መጽሐፍ ቅዱስ</p>
    <h1>The Ethiopian Bible, <em>free for everyone</em></h1>
    <p class="lede">An English Bible following the 81-book canon of the Ethiopian Orthodox Tewahedo Church,
      one of the oldest churches in the world. Every word is in the public domain, including a new
      translation of Meqabyan from the Ge'ez.</p>
    <div class="cta">
      <a class="btn primary" href="read/genesis.html">Start reading</a>
      <a class="btn" href="#library">Browse the books</a>
      <a class="btn ghost" href="history/index.html">Discover the history</a>
    </div>
    <div class="continue" id="continue" hidden></div>
  </div>
</section>
<div class="band" aria-hidden="true"></div>
<section class="stats" aria-label="This edition in numbers">
  <div><strong>81</strong><span>books in the Ethiopian canon</span></div>
  <div><strong>{len(books)}</strong><span>texts to read</span></div>
  <div><strong>{total_words / 1e6:.2f}M</strong><span>words</span></div>
  <div><strong>CC0</strong><span>no copyright, no permission needed</span></div>
</section>
<section class="wrap block">
  <header class="block-head"><p class="eyebrow">Found in this Bible</p>
    <h2>Books most Bibles leave out</h2>
    <p>The Ethiopian canon keeps ancient books that survive complete only in Ge'ez, the classical
      language of Ethiopia, and books of church order read nowhere else.</p></header>
  <div class="features">{"".join(featured)}</div>
</section>
<section class="wrap block" id="library">
  <header class="block-head"><p class="eyebrow">The library</p><h2>Every book</h2>
    <p>In this edition's reading order. Select a book to start reading.</p>
    <label class="filter"><span class="sr">Find a book</span>{ICONS["search"]}<input type="search" id="book-filter" placeholder="Find a book" autocomplete="off"></label>
  </header>
  {"".join(lib)}
  <p class="lib-empty" id="lib-empty" hidden>No book matches that name.</p>
</section>
<section class="wrap block">
  <header class="block-head"><p class="eyebrow">Context</p><h2>The story behind the text</h2>
    <p>Where these books came from, how they were kept, and the church that kept them.</p></header>
  <div class="essays">{essay_cards}</div>
  <p class="more-link"><a href="history/index.html">All history pages →</a></p>
</section>
<section class="wrap block free">
  <div class="free-in">
    <h2>Free, in every sense</h2>
    <p>Every text here is in the public domain, and this project's own translations are dedicated to
      it under CC0. Quote it at any length, print it, share it, translate it, build an app on it, or
      sell it, without asking anyone. Each book names its source, and the whole collection can be
      downloaded as plain text files.</p>
    <div class="cta"><a class="btn" href="about.html">About this edition</a>
      <a class="btn ghost" href="{REPO_URL}" rel="noopener">Download from GitHub</a></div>
  </div>
</section>
"""
    site.write("index.html", "", body, root=root, active="home",
               description="A free, public-domain English Bible following the canon of the Ethiopian "
                           "Orthodox Tewahedo Church, with 1 Enoch, Jubilees, Meqabyan and the church-order books.",
               body_class="page-home", full_title="Open Ethiopian Bible: the Ethiopian Bible in English, free for everyone")


def load_essays():
    essays = []
    for path in sorted(glob.glob(os.path.join(SITE_SRC, "history", "*.md"))):
        meta, body = read_md_with_meta(path)
        slug = re.sub(r"^\d+-", "", os.path.splitext(os.path.basename(path))[0])
        essays.append({"slug": slug, "title": meta.get("title", slug), "summary": meta.get("summary", ""),
                       "kicker": meta.get("kicker", "History"), "body": body})
    return essays


def build_essays(site, essays, linker_factory):
    root = "../"
    linker = linker_factory(root)
    for i, e in enumerate(essays):
        toc = []
        content = md_to_html(e["body"], linker, toc=toc)
        toc_html = ""
        if len(toc) > 2:
            toc_html = '<nav class="page-toc" aria-label="On this page"><p>On this page</p><ul>' + "".join(
                f'<li><a href="#{sid}">{esc(t)}</a></li>' for sid, t in toc) + "</ul></nav>"
        nxt = essays[i + 1] if i + 1 < len(essays) else None
        prv = essays[i - 1] if i > 0 else None
        pager = '<nav class="pager" aria-label="History pages">' + (
            f'<a class="pager-prev" href="{prv["slug"]}.html"><span>Previous</span><strong>{esc(prv["title"])}</strong></a>' if prv else "<span></span>") + (
            f'<a class="pager-next" href="{nxt["slug"]}.html"><span>Next</span><strong>{esc(nxt["title"])}</strong></a>' if nxt else "") + "</nav>"
        body = f"""
<article class="essay wrap-narrow">
  <header class="page-head"><p class="eyebrow"><a href="index.html">History</a> · {esc(e['kicker'])}</p>
    <h1>{esc(e['title'])}</h1><p class="lede">{esc(e['summary'])}</p></header>
  {toc_html}
  <div class="prose">{content}</div>
  {pager}
</article>"""
        site.write(f"history/{e['slug']}.html", e["title"], body, root=root, active="history",
                   description=e["summary"])
    cards = "".join(
        f'<a class="essay-card" href="{e["slug"]}.html"><span class="ek">{esc(e["kicker"])}</span>'
        f'<h3>{esc(e["title"])}</h3><p>{esc(e["summary"])}</p></a>' for e in essays)
    body = f"""
<div class="wrap">
  <header class="page-head"><p class="eyebrow">History</p><h1>The story behind the text</h1>
    <p class="lede">The Ethiopian Bible is the work of many centuries: ancient Jewish writings, the
    first Christian communities, a kingdom on the Red Sea, and generations of scribes who copied the
    books by hand. These pages tell that story for readers meeting it for the first time.</p></header>
  <div class="essays">{cards}</div>
</div>"""
    site.write("history/index.html", "History", body, root=root, active="history",
               description="The history of the Ethiopian Bible: Aksum, Ge'ez, the canon, Enoch and Jubilees, and the Tewahedo church.")


# ---------------------------------------------------------------- context notes

NOTE_HEAD = re.compile(r"^##\s+(\d+(?::(\d+)(?:-(\d+))?)?)(?:\s+[—–]\s*(.+?))?\s*$", re.M)
PARA_LINE = re.compile(r'<(p|blockquote)(?: class="[^"]*")? id="(p\d+)"')
VERSE_IN_LINE = re.compile(r'<sup class="v" id="([a-z0-9]+?)v(\d+)">')


def load_notes():
    """Curated context notes: notes/<slug>.md with one '## <ref> — title' per note.

    Returns {slug: [{"ch", "v1", "v2", "title", "body", "id"}]}.
    """
    folder = os.path.join(ROOT, "notes")
    out = {}
    if not os.path.isdir(folder):
        return out
    for path in sorted(glob.glob(os.path.join(folder, "*.md"))):
        base = os.path.splitext(os.path.basename(path))[0]
        if base.lower() == "readme":
            continue
        meta, body = read_md_with_meta(path)
        slug = meta.get("book") or base
        heads = list(NOTE_HEAD.finditer(body))
        for i, m in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
            out.setdefault(slug, []).append({
                "ch": int(m.group(1).split(":")[0]),
                "v1": int(m.group(2)) if m.group(2) else None,
                "v2": int(m.group(3)) if m.group(3) else None,
                "title": (m.group(4) or "").strip(),
                "body": body[m.end():end].strip("\n"),
            })
    return out


def _note_plain(md):
    """Search-index text for a note: links unwrapped, markdown marks removed."""
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", md)
    t = re.sub(r"[*_`#>|]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def inject_sidenotes(html, notes, slug, chapter_ids, linker):
    """Place curated notes after the passage they anchor to.

    Returns (html, search_entries). Notes keep working without JS: each is a
    collapsed <details>; the reader JS opens them in the margin on wide screens.
    """
    if not notes:
        return html, []
    vpid, cfirst = {}, {}
    for line in html.split("\n"):
        m = PARA_LINE.match(line)
        if not m:
            continue
        for cid, v in VERSE_IN_LINE.findall(line):
            vpid.setdefault((cid, int(v)), m.group(2))
            cfirst.setdefault(cid, m.group(2))
    used, by_pid = set(), {}
    for note in notes:
        cid = chapter_ids.get(str(note["ch"]))
        pid = None
        if note["v1"]:
            for v in range(note["v1"], (note["v2"] or note["v1"]) + 1):
                pid = vpid.get((cid, v))
                if pid:
                    break
        if pid is None:
            pid = cfirst.get(cid)
        if pid is None:
            continue  # anchor outside this book; validate.py and tests watch this
        nid = f"sn-{slug}-{note['ch']}" + (f"-{note['v1']}" if note["v1"] else "")
        while nid in used:
            nid += "x"
        used.add(nid)
        note["id"] = nid
        title = note["title"] or f"Chapter {note['ch']}"
        inner = md_to_html(note["body"], linker)
        by_pid.setdefault(pid, []).append(
            f'<aside class="sidenote" id="{nid}"><details><summary>'
            f'<span class="sn-tag">Context</span>{esc(title)}</summary>'
            f'<div class="sn-body">{inner}</div></details></aside>')
    lines = html.split("\n")
    for i, line in enumerate(lines):
        m = PARA_LINE.match(line)
        if m and m.group(2) in by_pid:
            lines[i] = line + "".join(by_pid.pop(m.group(2)))
    entries = [[n["id"], "Context note", _note_plain(n["body"])]
               for n in notes if n.get("id")]
    return "\n".join(lines), entries


def invert_graph_refs(cards, by_slug):
    """Map scripture references cited in graph cards onto reader verse anchors.

    The knowledge-graph cards quote verses ("Matthew 8:20, Matthew 9:6, …");
    inverting that index lets the reader mark the verses with a link to the
    card, so the notes keep themselves updated when the graph grows.
    """
    if not cards:
        return {}
    names = {}
    for slug, b in by_slug.items():
        names[b["short"]] = slug
        if b["meta"].get("canon_book"):
            names.setdefault(b["meta"]["canon_book"], slug)
    names.setdefault("Psalms", "psalms")
    names.setdefault("Song of Songs", "song-of-songs")
    for k, v in REF_ALIASES.items():
        if v in by_slug:
            names.setdefault(k, v)
    names = {k: v for k, v in names.items() if v in by_slug and len(k) >= 2}
    alts = sorted(names, key=len, reverse=True)
    rx = re.compile(
        r"(?<![\w>])(" + "|".join(re.escape(a) for a in alts) + r")\.?\s+(\d{1,3}):(\d{1,3})")
    refs = {}
    for c in cards:
        body = re.sub(r"^#\s+.*\n", "", c["body"].lstrip(), count=1)
        seen = set()
        for m in rx.finditer(body):
            slug = names[m.group(1)]
            b = by_slug[slug]
            cid = b["chapter_ids"].get(str(int(m.group(2))))
            vid = f"{cid}v{int(m.group(3))}" if cid else None
            if not vid or vid not in b["anchor_ids"]:
                continue
            if (slug, vid) in seen:
                continue
            seen.add((slug, vid))
            refs.setdefault(slug, {}).setdefault(vid, []).append((c["slug"], c["title"]))
    return refs


def inject_graph_markers(html, refs):
    """Add a small study-graph marker after each referenced verse number."""
    for vid, cards_ in refs.items():
        titles = "; ".join(t.replace("Knowledge graph: ", "") for _, t in cards_)
        marker = (f'<sup class="gk"><a href="../study/{cards_[0][0]}.html" '
                  f'title="Study graph: {esc(titles)}" '
                  f'aria-label="Study graph: {esc(titles)}">◈</a></sup>')
        html = re.sub(re.escape(f'<sup class="v" id="{vid}"><a href="#{vid}">') + r"(\d+)</a></sup>",
                      lambda m: m.group(0) + marker, html, count=1)
    return html


# ---------------------------------------------------------------- study graph

def load_graph(graph_dir):
    if not graph_dir:
        return None
    ref = os.path.join(graph_dir, "reference") if os.path.isdir(os.path.join(graph_dir, "reference")) else graph_dir
    cards = []
    for prefix, gtitle, _blurb in GRAPH_GROUPS:
        for path in sorted(glob.glob(os.path.join(ref, f"{prefix}--*.md"))):
            if os.path.basename(path) == f"{prefix}--README.md":
                continue  # the folder's own guide, not a card
            meta, body = read_md_with_meta(path)
            name = os.path.splitext(os.path.basename(path))[0]
            cards.append({"group": prefix, "name": name, "slug": name.split("--", 1)[1],
                          "title": meta.get("title", name), "meta": meta, "body": body,
                          "path": path})
    return cards or None


def build_study(site, cards, books_by_slug, linker_factory, graph_ref):
    root = "../"
    linker = linker_factory(root)
    rendered = {c["name"] for c in cards}

    def link_map(url):
        if url.startswith(("http://", "https://", "#", "mailto:")):
            return url
        target = os.path.basename(url.split("#")[0])
        name = os.path.splitext(target)[0]
        if name in rendered:
            return f"{name.split('--', 1)[1]}.html"
        sm = re.match(r"^scripture--[a-z-]+--(?:\d+-)?(.+)$", name)
        if sm:
            slug = sm.group(1)
            if slug in books_by_slug:
                return f"{root}read/{slug}.html"
            alias = {"book-of-enoch": "book-of-enoch", "2-enoch": "2-enoch"}.get(slug)
            if alias in books_by_slug:
                return f"{root}read/{alias}.html"
        if name.endswith("1-clement") and "1-clement" in books_by_slug:
            return f"{root}read/1-clement.html"
        return f"{GRAPH_REPO_URL}/blob/{graph_ref}/{GRAPH_DIR_IN_REPO}/reference/{target}"

    by_group = {}
    for c in cards:
        by_group.setdefault(c["group"], []).append(c)
    for c in cards:
        body_md = re.sub(r"^#\s+.*\n", "", c["body"].lstrip(), count=1)
        toc = []
        content = md_to_html(body_md, linker, link_map, toc=toc)
        toc_html = ""
        if len(toc) > 2:
            toc_html = '<nav class="page-toc" aria-label="On this page"><p>On this page</p><ul>' + "".join(
                f'<li><a href="#{sid}">{esc(tt)}</a></li>' for sid, tt in toc) + "</ul></nav>"
        gtitle = next(t for p, t, _ in GRAPH_GROUPS if p == c["group"])
        src = c["meta"].get("source_url")
        lic = c["meta"].get("license")
        facts = []
        name = c["meta"].get("source_name")
        if name:
            facts.append(esc(name))
        if src:
            facts.append(f'<a href="{esc(src)}" rel="noopener" target="_blank">Source record</a>')
        fetched = c["meta"].get("fetched")
        if fetched:
            facts.append(f"Fetched {esc(fetched)}")
        if lic:
            facts.append(esc(lic))
        facts.append(f'<a href="{GRAPH_REPO_URL}/blob/{graph_ref}/{GRAPH_DIR_IN_REPO}/reference/{c["name"]}.md" rel="noopener" target="_blank">Card in the skill graph</a>')
        body = f"""
<article class="essay study wrap-wide">
  <header class="page-head"><p class="eyebrow"><a href="index.html">Study</a> · {esc(gtitle)}</p>
    <h1>{esc(c['title'])}</h1><p class="card-facts">{' · '.join(facts)}</p></header>
  {toc_html}
  <div class="prose">{content}</div>
</article>"""
        site.write(f"study/{c['slug']}.html", c["title"], body, root=root, active="study",
                   description=f"{c['title']}: from the study graph of the Open Ethiopian Bible.")
    sections = []
    for prefix, gtitle, blurb in GRAPH_GROUPS:
        group = by_group.get(prefix)
        if not group:
            continue
        def nice(title):
            s = re.sub(r"^Knowledge graph:\s*", "", title)
            return s[:1].upper() + s[1:]
        items = "".join(f'<a class="study-card" href="{c["slug"]}.html"><h3>{esc(nice(c["title"]))}</h3></a>' for c in group)
        sections.append(f'<section class="study-sec"><h2>{esc(gtitle)}</h2><p>{esc(blurb)}</p><div class="study-grid">{items}</div></section>')
    body = f"""
<div class="wrap">
  <header class="page-head"><p class="eyebrow">Study</p><h1>Study the evidence</h1>
    <p class="lede">A knowledge graph of the world around the Bible: the people, titles and places of
    the Gospels, and what ancient writers outside the Bible said about Jesus and the first
    Christians. Every scripture reference opens in the reader.</p>
    <p class="fine">These pages are generated from the <a href="{GRAPH_REPO_URL}/tree/{graph_ref}/{GRAPH_DIR_IN_REPO}" rel="noopener">jesus-christ-ethiopian-bible-docs</a>
    skill graph and update when it does. The whole graph is also an agent skill: its
    <a href="{GRAPH_REPO_URL}/blob/{graph_ref}/{GRAPH_DIR_IN_REPO}/SKILL.md" rel="noopener">SKILL.md</a>
    entry point and machine-readable index live in the same folder.</p></header>
  {''.join(sections)}
</div>"""
    site.write("study/index.html", "Study", body, root=root, active="study",
               description="A knowledge graph of the evidence around the Bible: chronology, prophecy, witnesses and archaeology.")


# ---------------------------------------------------------------- other pages

def build_search(site):
    body = f"""
<div class="wrap-narrow search-page">
  <header class="page-head"><p class="eyebrow">Search</p><h1>Search the whole Bible</h1></header>
  <form class="search-form" id="search-form" role="search" onsubmit="return false">
    <label for="q" class="sr">Search for words or phrases</label>
    {ICONS["search"]}<input id="q" type="search" placeholder='Words or a "quoted phrase"' autocomplete="off" autofocus>
    <select id="scope" aria-label="Where to search">
      <option value="all">All books</option><option value="old-testament">Old Testament</option>
      <option value="new-testament">New Testament</option><option value="broader-canon">Broader canon</option>
      <option value="supplementary">Outside the canon</option></select>
  </form>
  <p class="search-status" id="search-status" role="status" aria-live="polite">Type at least three letters. Search runs in your browser.</p>
  <div id="search-results" class="search-results"></div>
  <noscript><p>Search needs JavaScript. Every book can also be read and searched as a text file on
  <a href="{REPO_URL}">GitHub</a>.</p></noscript>
</div>"""
    site.write("search.html", "Search", body, root="", active="search", body_class="page-search",
               description="Search the full text of the Open Ethiopian Bible.")


def build_about(site, books):
    readme = render.read_text(os.path.join(SITE_SRC, "about.md"))
    meta, body = render.parse_frontmatter(readme)
    rows = "".join(
        f'<tr><td><a href="read/{b["slug"]}.html">{esc(b["short"])}</a></td><td>{esc(SECTION_LABEL[b["section"]])}</td>'
        f'<td>{esc(source_short(b["meta"]))}</td></tr>' for b in books)
    content = md_to_html(body)
    page = f"""
<article class="essay wrap-narrow">
  <header class="page-head"><p class="eyebrow">About</p><h1>{esc(meta.get('title', 'About this edition'))}</h1>
    <p class="lede">{esc(meta.get('summary', ''))}</p></header>
  <div class="prose">{content}
  <h2 id="sources-of-every-book">Sources of every book</h2>
  <div class="table-wrap"><table><thead><tr><th>Book</th><th>Section</th><th>Source</th></tr></thead><tbody>{rows}</tbody></table></div>
  </div>
</article>"""
    site.write("about.html", "About this edition", page, root="", active="about",
               description=meta.get("summary", ""))


def build_404(site):
    body = """
<div class="wrap-narrow page-head notfound"><p class="eyebrow">Page not found</p><h1>This page is not here</h1>
<p class="lede">It may have moved. Try the <a href="index.html#library">list of books</a> or <a href="search.html">search</a>.</p></div>"""
    site.write("404.html", "Page not found", body, root="", description="Page not found.")


# ---------------------------------------------------------------- main

def write_llms(path, books, graph_ref="main"):
    """llms.txt (https://llmstxt.org): a map of the site for language models."""
    L = ["# Open Ethiopian Bible", "",
         "> An English Bible following the canon of the Ethiopian Orthodox Tewahedo "
         "Church: 91 books, every text in the public domain (CC0-1.0). The site is "
         "static: every page reads without JavaScript.", "",
         "This file maps the site for language models and other agents. Copy, quote, "
         "adapt and publish any text here freely, without permission.", "",
         "## Reading a book", "",
         "- Each book exists twice: `read/<slug>.md` is its plain markdown source "
         "(verse numbers as `**N**`, chapters as `## Chapter N`), `read/<slug>.html` "
         "the same text as a reading page.",
         "- `data/books.json`: every book with its section and chapter map.",
         "- `data/text/<slug>.json`: the full text of one book as rows "
         "`[anchor, reference, text]`; anchors like `c7v43` are stable deep links.",
         "- `sitemap.xml`: every page URL. The site search runs only in a browser; "
         "for programmatic search fetch the JSON rows and match substrings.", ""]
    for sec, label in SECTION_LABEL.items():
        group = [b for b in books if b["section"] == sec]
        if not group:
            continue
        L.append(f"## {label}")
        L.append("")
        L.extend(f"- [{b['short']}](read/{b['slug']}.md)" for b in group)
        L.append("")
    L += ["## Study and context", "",
          "- [Study index](study/index.html): the evidence graph around the Bible — "
          "ancient witnesses, the Fathers, gospels beyond the four, canon registers, "
          "Roman records, modern claims — each card linking its sources.",
          "- [History index](history/index.html): essays from Aksum to today, the canon, "
          "1 Enoch and Jubilees, Ge'ez, the Tewahedo church.",
          "- [About this edition](about.html): sources and licences of every book.",
          "- Context notes written for passages: `notes/` in the repository "
          "(https://github.com/Knuckles-Team/open-ethiopian-bible), CC0, format in "
          "notes/README.md.", "",
          "## Knowledge graph", "",
          "- The evidence graph is maintained as a complete agent skill, "
          "`jesus-christ-ethiopian-bible-docs` (Knuckles-Team/skill-graphs): "
          f"[SKILL.md]({GRAPH_REPO_URL}/blob/{graph_ref}/{GRAPH_DIR_IN_REPO}/SKILL.md) "
          "is its entry point, with a machine-readable `index.json` and `sources.json` "
          "beside it and the reference cards under `reference/`. Study pages are generated "
          "from it, and verses it quotes are marked in the reader.", ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def build(out, graph_dir=None, base_url="", graph_ref="main"):
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    shutil.copytree(os.path.join(SITE_SRC, "assets"), os.path.join(out, "assets"))
    intros = load_intros()
    books = load_books(intros)
    for b in books:
        b["html"], b["nav"], b["entries"], b["notes"] = build_book(b["path"], b["meta"], b["body"], b["short"], b["slug"])
        b["chapter_ids"] = {n["n"]: n["id"] for n in b["nav"] if n.get("n") and not n.get("minor") and n["id"].startswith("c")}
        b["anchor_ids"] = set(re.findall(r'id="([^"]+)"', b["html"]))
    by_slug = {b["slug"]: b for b in books}
    cards = load_graph(graph_dir)
    site = Site(out, base_url, bool(cards))

    def linker_factory(root):
        return RefLinker(by_slug, root)

    reader_linker = linker_factory("../")
    notes_by_slug = load_notes()
    graph_refs = invert_graph_refs(cards, by_slug) if cards else {}
    # invert the verse->cards map once per book: which study cards cite this book
    cards_by_book = {}
    for slug, by_vid in graph_refs.items():
        citing, seen = [], set()
        for cards_ in by_vid.values():
            for cs, ct in cards_:
                if cs not in seen:
                    seen.add(cs)
                    citing.append((cs, ct))
        cards_by_book[slug] = citing
    for b in books:
        b["html"], extra = inject_sidenotes(b["html"], notes_by_slug.get(b["slug"], []),
                                            b["slug"], b["chapter_ids"], reader_linker)
        if extra:
            b["entries"].extend(extra)
        if graph_refs.get(b["slug"]):
            b["html"] = inject_graph_markers(b["html"], graph_refs[b["slug"]])
        b["context_notes"] = notes_by_slug.get(b["slug"], [])
        b["cite_cards"] = cards_by_book.get(b["slug"], [])
    for i, b in enumerate(books):
        build_reader(site, b, books[i - 1] if i else None, books[i + 1] if i + 1 < len(books) else None, reader_linker, books)
    essays = load_essays()
    build_home(site, books, by_slug, essays)
    build_essays(site, essays, linker_factory)
    if cards:
        build_study(site, cards, by_slug, linker_factory, graph_ref)
    build_search(site)
    build_about(site, books)
    build_404(site)
    # data for search and "continue reading"
    data_dir = os.path.join(out, "data", "text")
    os.makedirs(data_dir, exist_ok=True)
    index = []
    for b in books:
        with open(os.path.join(data_dir, f"{b['slug']}.json"), "w", encoding="utf-8") as f:
            json.dump(b["entries"], f, ensure_ascii=False, separators=(",", ":"))
        index.append({"slug": b["slug"], "name": b["short"], "section": b["section"],
                      "chapters": {n["id"]: n["label"] for n in b["nav"] if not n.get("part")}})
    # plain markdown mirrors beside the reading pages, and the agent map
    for b in books:
        with open(b["path"], encoding="utf-8") as src, \
                open(os.path.join(out, "read", f"{b['slug']}.md"), "w", encoding="utf-8") as dst:
            dst.write(src.read())
    write_llms(os.path.join(out, "llms.txt"), books, graph_ref)
    with open(os.path.join(out, "data", "books.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(out, ".nojekyll"), "w") as f:
        f.write("")
    if site.base_url:
        urls = "".join(f"<url><loc>{site.base_url}{p}</loc></url>" for p in site.pages if p != "404.html")
        with open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                    f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
        with open(os.path.join(out, "robots.txt"), "w", encoding="utf-8") as f:
            f.write(f"User-agent: *\nAllow: /\nSitemap: {site.base_url}sitemap.xml\n")
    return site, books, cards


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "_site"), help="output folder (default: _site)")
    ap.add_argument("--graph", default=os.environ.get("OEB_GRAPH_DIR", ""),
                    help="path to the jesus-christ-ethiopian-bible-docs skill graph folder (optional)")
    ap.add_argument("--graph-ref", default=os.environ.get("OEB_GRAPH_REF", "main"),
                    help="git ref of the skill graph, for links back to it")
    ap.add_argument("--base-url", default=os.environ.get("OEB_BASE_URL", ""),
                    help="public URL of the site, for canonical links and the sitemap")
    a = ap.parse_args(argv)
    if a.graph and not os.path.isdir(a.graph):
        print(f"note: graph folder {a.graph} not found; building without the study section", file=sys.stderr)
        a.graph = ""
    site, books, cards = build(a.out, a.graph or None, a.base_url, a.graph_ref)
    print(f"wrote {len(site.pages)} pages for {len(books)} books"
          f"{f' and {len(cards)} study cards' if cards else ''} to {a.out}")


if __name__ == "__main__":
    main()
