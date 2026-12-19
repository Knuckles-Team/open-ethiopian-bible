#!/usr/bin/env python3
"""Render the Open Ethiopian Bible corpus.

Usage:
  render.py books/old-testament/01-genesis.md        # one book: clean Markdown body
  render.py books/old-testament/01-genesis.md --html # one book as a standalone HTML page
  render.py --html OUT.html                          # whole corpus as one HTML file
  render.py --stats                                 # corpus table (words counted without markup)
  render.py --stats --fix-words                      # also rewrite frontmatter `words` to match

Word counts: whitespace-separated tokens of the body after stripping Markdown
markup: verse markers (**N**), heading/emphasis characters (#, *, _), and
numeric footnote markers ([123]). The same count is written to the frontmatter
`words` field by --fix-words.
"""
import glob
import html as html_mod
import os
import re
import sys


def read_text(path):
    """Read a UTF-8 text file and close it."""
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_text(path, text):
    """Write a UTF-8 text file and close it."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Section ordering for the corpus: OT, NT, broader canon, supplementary.
SECTIONS = [
    ("old-testament", "ot", "Old Testament"),
    ("new-testament", "nt", "New Testament"),
    ("broader-canon", "bc", "Broader canon"),
    ("supplementary", "sup", "Supplementary (outside the canon)"),
]
SECTION_ABBR = {name: abbr for name, abbr, _ in SECTIONS}
SECTION_POS = {name: i for i, (name, _, _) in enumerate(SECTIONS)}

TITLE = "Open Ethiopian Bible"
DISCLAIMER = ("This project is not produced, approved, or endorsed by the "
              "Ethiopian Orthodox Tewahedo Church or any other religious "
              "authority. Texts are provided as-is, without warranty.")


# ---------------------------------------------------------------- parsing

def parse_frontmatter(text):
    """Split YAML-ish frontmatter from the body. Returns (meta dict, body str).

    Values are kept as strings; the literal `null` becomes None. Quoted
    values are unquoted. Only flat `key: value` lines are supported, which is
    all this corpus uses.
    """
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).split("\n"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        k, _, v = line.partition(":")
        v = v.strip()
        if v == "null":
            meta[k.strip()] = None
        elif len(v) >= 2 and v[0] == '"' and v[-1] == '"':
            meta[k.strip()] = v[1:-1]
        else:
            meta[k.strip()] = v
    return meta, text[m.end():]


def book_number(path):
    m = re.match(r"^(\d+)", os.path.basename(path))
    return int(m.group(1)) if m else 0


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "book"


def book_id(meta, path):
    """Unique anchor id for a book: <section-abbr>-<number>-<slug>."""
    folder = os.path.basename(os.path.dirname(path))
    abbr = SECTION_ABBR.get(folder, "bk")
    return f"{abbr}-{book_number(path)}-{slugify(meta.get('title', os.path.basename(path)))}"


def books():
    """All book files, ordered by section (OT, NT, broader, supplementary)
    then by file number."""
    out = []
    for p in glob.glob(os.path.join(ROOT, "books", "*", "*.md")):
        if os.path.basename(p) == "README.md":
            continue
        folder = os.path.basename(os.path.dirname(p))
        if folder not in SECTION_POS:
            continue
        out.append((SECTION_POS[folder], book_number(p), p))
    out.sort(key=lambda t: (t[0], t[1], t[2]))
    return [p for _, _, p in out]


# ---------------------------------------------------------------- word count

def strip_markup(body):
    """Remove Markdown markup so only reading text remains."""
    body = re.sub(r"\*\*\d+\*\*", " ", body)               # verse markers **N**
    body = re.sub(r"^\[\d+\]\s*", "", body, flags=re.M)   # footnote definition markers
    body = re.sub(r"\[\d+\]", " ", body)                   # inline numeric footnote refs
    body = re.sub(r"[#*_]", "", body)                      # headings + emphasis characters
    return body


def count_words(body):
    return len(re.findall(r"\S+", strip_markup(body)))


# ---------------------------------------------------------------- markdown -> HTML

def _inline(escaped, book_id_):
    """Apply inline Markdown to already-escaped text: bold, italics, footnote refs."""
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    s = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"(?<![\w>])\[(\d+)\](?!\()",
               lambda m: f'<sup class="fnref"><a href="#fn-{book_id_}-{m.group(1)}">[{m.group(1)}]</a></sup>',
               s)
    return s


def _slug_heading(text, used):
    base = slugify(re.sub(r"[^\w\s-]", "", text))
    sid, i = base, 2
    while sid in used:
        sid = f"{base}-{i}"
        i += 1
    used.add(sid)
    return sid


def body_to_html(body, book_id_, skip_first_h1=False):
    """Convert a book body (Markdown subset) to HTML fragment.

    Supported: # / ## / ### headings, paragraphs, --- rules, **bold**, *italics*,
    numeric footnote definitions ([123] text, possibly multi-line) and their
    inline references. Everything else is escaped. HTML comments are hidden
    metadata and are dropped before escaping, never shown as text.
    """
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    esc = html_mod.escape(body, quote=False)
    # Sources author indentation entities for quoted poetry; pass a small
    # whitelist through, everything else stays escaped.
    esc = esc.replace("&amp;emsp;", "&emsp;").replace("&amp;nbsp;", "&nbsp;")
    lines = esc.split("\n")
    out = []
    used_ids = set()
    para = []
    quote = []
    footnote = None  # (num, [lines]) while collecting a footnote definition

    def flush_para():
        nonlocal para
        if para:
            text = " ".join(l.strip() for l in para).strip()
            if text:
                out.append(f"<p>{_inline(text, book_id_)}</p>")
            para = []

    def flush_quote():
        nonlocal quote
        if quote:
            out.append("<blockquote>" + "<br>".join(_inline(l, book_id_) for l in quote) + "</blockquote>")
            quote = []

    def flush_footnote():
        nonlocal footnote
        if footnote:
            num, flines = footnote
            text = " ".join(l.strip() for l in flines).strip()
            out.append(f'<p class="footnote" id="fn-{book_id_}-{num}">'
                      f"<strong>[{num}]</strong> {_inline(text, book_id_)}</p>")
            footnote = None

    first_h1_done = not skip_first_h1
    for line in lines:
        stripped = line.strip()
        if footnote is not None:
            if stripped == "":
                flush_footnote()
            else:
                footnote[1].append(stripped)
            continue
        if stripped == "":
            flush_para()
            flush_quote()
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", stripped)
        if m:
            flush_para()
            flush_quote()
            level = len(m.group(1))
            text = m.group(2)
            if level == 1 and not first_h1_done:
                first_h1_done = True
                continue  # corpus mode: the anchored book title replaces it
            sid = _slug_heading(text, used_ids)
            # prefix with the book id so heading anchors stay unique document-wide
            out.append(f'<h{level} id="{book_id_}-{sid}">{_inline(html_mod.escape(text, quote=False), book_id_)}</h{level}>')
            continue
        if stripped == "---":
            flush_para()
            flush_quote()
            out.append("<hr />")
            continue
        m = re.match(r"^&gt;\s?(.*)$", stripped)
        if m:
            flush_para()
            quote.append(m.group(1))
            continue
        m = re.match(r"^\[(\d+)\]\s*(.*)$", stripped)
        if m:
            flush_para()
            flush_quote()
            footnote = (m.group(1), [m.group(2)] if m.group(2) else [])
            continue
        flush_quote()
        para.append(stripped)
    flush_footnote()
    flush_quote()
    flush_para()
    return "\n".join(out)


# ---------------------------------------------------------------- rendering

BOOK_META_STYLE = """
:root{--ink:#1a1a1a;--muted:#555;--rule:#ccc}
body{font-family:Georgia,'Times New Roman',serif;max-width:48em;margin:2em auto;
     padding:0 1em;line-height:1.55;color:var(--ink)}
h1{border-bottom:2px solid #444;padding-bottom:.2em}
h2{color:#333;margin-top:1.8em}
.meta{color:var(--muted);font-size:.92em;margin:.4em 0 1.2em}
.toc a{text-decoration:none}.toc a:hover{text-decoration:underline}
.footnote{font-size:.9em;color:var(--muted);border-top:1px dotted var(--rule);
          padding-top:.3em;margin-top:.6em}
sup.fnref a{color:#0645ad;text-decoration:none;font-size:.85em}
hr{border:none;border-top:1px solid var(--rule);margin:2em 0}
.disclaimer{font-size:.85em;color:var(--muted);border-top:1px solid var(--rule);
            margin-top:3em;padding-top:.6em}
"""


def _book_section_html(path, skip_first_h1=True):
    text = read_text(path)
    meta, body = parse_frontmatter(text)
    bid = book_id(meta, path)
    title = meta.get("title") or os.path.basename(path)
    parts = [f'<h1 id="{bid}">{html_mod.escape(title)}</h1>']
    meta_bits = []
    if meta.get("canon_book"):
        meta_bits.append(f"Canonical book: {html_mod.escape(meta['canon_book'])}")
    if meta.get("ethiopian_canon_order") is not None:
        meta_bits.append(f"Arrangement position: {meta['ethiopian_canon_order']}")
    if meta.get("text_source"):
        meta_bits.append(f"Source: {html_mod.escape(meta['text_source'])}")
    if meta.get("license"):
        meta_bits.append(f"License: {html_mod.escape(meta['license'])}")
    if meta_bits:
        parts.append(f'<p class="meta">{" &middot; ".join(meta_bits)}</p>')
    parts.append(body_to_html(body, bid, skip_first_h1=skip_first_h1))
    return "\n".join(parts)


def render_corpus_html():
    parts = [
        "<!DOCTYPE html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{TITLE}</title>",
        f"<style>{BOOK_META_STYLE}</style>",
        "</head>",
        "<body>",
        f"<h1>{TITLE}</h1>",
        "<p>An English Bible following the Ethiopian Orthodox Tewahedo canon. "
        "Public-domain source texts, plus new translations from the "
        "Ge&#x27;ez where noted; dedicated to the public domain (CC0 1.0).</p>",
        f'<p class="disclaimer">{DISCLAIMER}</p>',
        '<nav class="toc" aria-label="Table of contents">',
    ]
    by_section = {}
    for p in books():
        folder = os.path.basename(os.path.dirname(p))
        by_section.setdefault(folder, []).append(p)
    for name, _abbr, label in SECTIONS:
        if name not in by_section:
            continue
        parts.append(f"<h2>{label}</h2><ul>")
        for p in by_section[name]:
            meta, _ = parse_frontmatter(read_text(p))
            bid = book_id(meta, p)
            title = html_mod.escape(meta.get("title") or os.path.basename(p))
            parts.append(f'<li><a href="#{bid}">{title}</a></li>')
        parts.append("</ul>")
    parts.append("</nav>")
    for name, _abbr, label in SECTIONS:
        if name not in by_section:
            continue
        parts.append(f"<h1>{label}</h1>")
        for p in by_section[name]:
            parts.append(_book_section_html(p))
    parts.append("</body></html>")
    return "\n".join(parts)


def render_single_html(path):
    text = read_text(path)
    meta, _ = parse_frontmatter(text)
    title = html_mod.escape(meta.get("title") or os.path.basename(path))
    return ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            f"<title>{title} — {TITLE}</title>\n"
            f"<style>{BOOK_META_STYLE}</style>\n</head>\n<body>\n"
            + _book_section_html(path, skip_first_h1=False)
            + "\n</body></html>\n")


# ---------------------------------------------------------------- CLI

def cmd_stats(fix_words=False):
    rows = []
    tot_ch = tot_w = 0
    mismatch = []
    for p in books():
        text = read_text(p)
        meta, body = parse_frontmatter(text)
        ch = len(re.findall(r"^## Chapter\b", body, re.M))
        w = count_words(body)
        fm_w = meta.get("words")
        if fm_w is not None and str(fm_w) != str(w):
            mismatch.append((p, fm_w, w))
        rows.append((meta.get("ethiopian_canon_order"), os.path.relpath(p, ROOT),
                     meta.get("title", ""), ch, w, meta.get("license", "")))
        tot_ch += ch
        tot_w += w
        if fix_words and fm_w is not None and str(fm_w) != str(w):
            new = text.replace(f"words: {fm_w}\n", f"words: {w}\n", 1)
            write_text(p, new)
    sec_of = {p: os.path.basename(os.path.dirname(p)) for p in books()}
    print(f"{'section':<16} {'pos':>4} {'ch':>4} {'words':>7}  file")
    order = {p: (SECTION_POS[sec_of[p]], book_number(p), p) for p in books()}
    for p in sorted(books(), key=lambda p: order[p]):
        text = read_text(p)
        meta, body = parse_frontmatter(text)
        rel = os.path.relpath(p, ROOT)
        ch = len(re.findall(r"^## Chapter\b", body, re.M))
        w = count_words(body)
        pos = meta.get("ethiopian_canon_order")
        pos = "-" if pos is None else str(pos)
        print(f"{sec_of[p]:<16} {pos:>4} {ch:>4} {w:>7}  {rel}")
    print(f"\n{len(rows)} files, {tot_ch} chapters, {tot_w} words (markup excluded)")
    if mismatch and not fix_words:
        print(f"\nNOTE: frontmatter `words` differs from the recomputed count in "
              f"{len(mismatch)} files; run with --fix-words to sync.")
        for p, old, new in mismatch[:5]:
            print(f"  {os.path.relpath(p, ROOT)}: frontmatter {old} vs computed {new}")


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    if argv[0] == "--stats":
        cmd_stats(fix_words="--fix-words" in argv)
        return 0
    if argv[0] == "--html":
        if len(argv) > 1 and not argv[1].startswith("-"):
            out = argv[1]
            doc = render_corpus_html()
        else:
            out = "corpus.html"
            doc = render_corpus_html()
        with open(out, "w", encoding="utf-8") as f:
            f.write(doc)
        print(f"wrote {out} ({len(doc)} bytes)")
        return 0
    path = argv[0]
    if not os.path.isabs(path):
        path = os.path.join(ROOT, path) if os.path.exists(os.path.join(ROOT, path)) else path
    if not os.path.exists(path):
        print(f"error: no such file: {argv[0]}", file=sys.stderr)
        return 1
    if "--html" in argv:
        sys.stdout.write(render_single_html(path))
        return 0
    _meta, body = parse_frontmatter(read_text(path))
    sys.stdout.write(body.lstrip("\n"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))