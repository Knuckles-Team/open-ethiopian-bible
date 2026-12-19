#!/usr/bin/env python3
"""Tests for tools/build_site.py (the website generator).

Run: python3 -m unittest discover -s tests -v
"""
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))

import build_site  # noqa: E402


class TestBookParsing(unittest.TestCase):
    def build(self, body, slug="test"):
        return build_site.build_book("x.md", {}, body, "Test", slug)

    def test_verses_and_chapters(self):
        html, nav, entries, notes = self.build(
            "# Title\n\n## Chapter 1\n\n**1** In the beginning. **2** And then.\n\n## Chapter 2\n\n**1** Again.\n")
        self.assertEqual([n["id"] for n in nav], ["c1", "c2"])
        self.assertIn('id="c1v2"', html)
        self.assertIn('id="c2v1"', html)
        self.assertNotIn("**", html)
        self.assertIn(["c1v1", "1:1", "In the beginning."], entries)

    def test_titled_chapter_heading_becomes_rubric(self):
        html, nav, _, _ = self.build("## Chapter 63 — The Repentance of the Kings\n\nText.\n")
        self.assertEqual(nav[0]["id"], "c63")
        self.assertIn('<p class="rubric">The Repentance of the Kings</p>', html)

    def test_repeated_chapter_numbers_get_book_prefix(self):
        _, nav, _, _ = self.build(
            "## The First Book\n\n## Chapter 1\n\nA.\n\n## The Second Book\n\n## Chapter 1\n\nB.\n")
        ids = [n["id"] for n in nav if not n.get("part")]
        self.assertEqual(len(ids), len(set(ids)))

    def test_markers_are_styled(self):
        html, _, _, _ = self.build("## Chapter 1\n\n**1** He went [uncertain: ወሮ] home. [Ge'ez base incomplete]\n")
        self.assertIn('class="mk unc"', html)
        self.assertIn('lang="gez"', html)
        self.assertIn('class="mk gap"', html)

    def test_web_footnotes(self):
        html, _, _, notes = self.build("## Chapter 1\n\n**1** Text.[^1]\n\n[^1]: 1:1 A note.\n")
        self.assertIn('href="#fn1"', html)
        self.assertIn('id="fn1"', notes)

    def test_footnotes_are_search_indexed(self):
        _, _, entries, _ = self.build(
            "## Chapter 1\n\n**1** Text.[^1]\n\n[^1]: 1:1 Some editions read “Remphan”.\n")
        self.assertIn(["fn1", "Translation note", "1:1 Some editions read “Remphan”."], entries)

    def test_pseudo_chapter_lines(self):
        _, nav, _, _ = self.build("Chapter IV.--A title here.\n\nText.\n")
        self.assertEqual(nav[0]["id"], "c4")

    def test_quoted_poetry_blocks(self):
        html, _, entries, _ = self.build(
            "## Chapter 7\n\n**42** Text before.\n\n"
            "> 'Did you offer to me slain animals and sacrifices  \n"
            "> &emsp;forty years in the wilderness, O house of Israel?  \n"
            "> **43** You took up the tabernacle of Moloch,  \n"
            "> &emsp;the star of your god Rephan.  \n\n"
            "**44** After.\n")
        self.assertIn("<blockquote", html)
        self.assertIn("<br>", html)
        self.assertNotIn("&gt;", html)
        self.assertNotIn("&amp;emsp;", html)
        self.assertIn("&emsp;", html)  # indentation entity passes through
        self.assertIn('id="c7v43"', html)  # verse anchors inside the quote
        for e in entries:
            self.assertNotIn("&emsp;", e[2])
            self.assertFalse(e[2].startswith(">"))


class TestContextNotes(unittest.TestCase):
    def test_inject_sidenotes_places_note_after_anchored_verse(self):
        html = ('<p id="p3"><sup class="v" id="c7v42"><a href="#c7v42">42</a></sup> before. '
                '<sup class="v" id="c7v43"><a href="#c7v43">43</a></sup> Rephan.</p>')
        notes = [{"ch": 7, "v1": 43, "v2": None, "title": "The star-god",
                  "body": "See Amos 5:26.", "id": ""}]
        out, entries = build_site.inject_sidenotes(html, notes, "acts", {"7": "c7"}, None)
        self.assertIn('id="sn-acts-7-43"', out)
        self.assertLess(out.index('<p id="p3"'), out.index('id="sn-acts-7-43"'))
        self.assertEqual(entries, [["sn-acts-7-43", "Context note", "See Amos 5:26."]])

    def test_range_and_chapter_anchors(self):
        html = ('<p id="p1"><sup class="v" id="c8v26"><a href="#c8v26">26</a></sup> a.</p>\n'
                '<p id="p2"><sup class="v" id="c8v30"><a href="#c8v30">30</a></sup> b.</p>')
        notes = [{"ch": 8, "v1": 26, "v2": 35, "title": "", "body": "x", "id": ""},
                 {"ch": 8, "v1": None, "v2": None, "title": "", "body": "y", "id": ""}]
        out, entries = build_site.inject_sidenotes(html, notes, "acts", {"8": "c8"}, None)
        self.assertEqual([e[0] for e in entries], ["sn-acts-8-26", "sn-acts-8"])
        self.assertLess(out.index("sn-acts-8-26"), out.index('id="sn-acts-8"'))

    def test_invert_graph_refs_and_markers(self):
        cards = [{"slug": "titles", "title": "Knowledge graph: christological titles",
                  "body": "\n| Christ | 524 | Acts 7:43, Acts 2:36 | — |\nSee Acts 99:1.\n"}]
        by_slug = {"acts": {"short": "Acts", "meta": {"canon_book": "Acts"},
                            "chapter_ids": {"7": "c7", "2": "c2"},
                            "anchor_ids": {"c7v43", "c2v36"}}}
        refs = build_site.invert_graph_refs(cards, by_slug)
        self.assertEqual(refs["acts"]["c7v43"],
                         [("titles", "Knowledge graph: christological titles")])
        html = '<sup class="v" id="c7v43"><a href="#c7v43">43</a></sup>'
        out = build_site.inject_graph_markers(html, refs["acts"])
        self.assertIn('sup class="gk"', out)
        self.assertIn('href="../study/titles.html"', out)
        self.assertIn("Study graph:", out)

    def test_load_notes_reads_repo_seeds(self):
        notes = build_site.load_notes()
        acts = notes.get("acts", [])
        self.assertEqual([(n["ch"], n["v1"], n["v2"]) for n in acts],
                         [(7, 43, None), (8, 26, 35)])
        self.assertEqual(acts[0]["title"], "The star-god named")
        self.assertIn("amos", notes)

    def test_load_graph_covers_new_collections_and_skips_readme(self):
        with tempfile.TemporaryDirectory() as d:
            ref = os.path.join(d, "reference")
            os.makedirs(ref)
            for name in ("kg--a.md", "fathers--b.md", "gospels--README.md", "gospels--c.md",
                         "canon--d.md", "legal--e.md", "modern--f.md",
                         "scripture--new-testament--05-acts.md"):
                with open(os.path.join(ref, name), "w", encoding="utf-8") as f:
                    f.write(f"---\ntitle: T {name}\n---\n\n# t\n")
            names = {c["name"] for c in build_site.load_graph(d)}
            self.assertIn("fathers--b", names)
            self.assertIn("gospels--c", names)
            self.assertNotIn("gospels--README", names)
            self.assertNotIn("scripture--new-testament--05-acts", names)


class TestMarkdown(unittest.TestCase):
    def test_blocks(self):
        out = build_site.md_to_html("## Head\n\nPara *em* and **b**.\n\n- one\n- two\n\n| a | b |\n|---|---|\n| 1 | 2 |\n")
        self.assertIn('<h2 id="head">Head</h2>', out)
        self.assertIn("<em>em</em>", out)
        self.assertIn("<ul><li>one</li><li>two</li></ul>", out)
        self.assertIn("<td>1</td>", out)

    def test_timeline(self):
        out = build_site.md_to_html(":::timeline\n1773 | Bruce | Brings Enoch.\n:::\n")
        self.assertIn('class="timeline"', out)
        self.assertIn("<h3>Bruce</h3>", out)

    def test_html_comments_never_surface_as_text(self):
        out = build_site.md_to_html(
            "Para. <!-- Extracted from https://x.example on 2026-10-26. --> More.\n")
        self.assertNotIn("<!--", out)
        self.assertNotIn("&lt;!", out)
        self.assertIn("Para.", out)
        self.assertIn("More.", out)
        out2 = build_site.render.body_to_html("Book. <!-- hidden --> Tail.\n", "b0")
        self.assertNotIn("<!--", out2)
        self.assertIn("Book.", out2)
        self.assertIn("Tail.", out2)


class TestFullBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = os.path.join(cls.tmp.name, "site")
        cls.site, cls.books, _ = build_site.build(cls.out, None, "https://example.org/oeb/")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_book_has_a_page_and_search_data(self):
        for b in self.books:
            self.assertTrue(os.path.exists(os.path.join(self.out, "read", b["slug"] + ".html")), b["slug"])
            self.assertTrue(os.path.exists(os.path.join(self.out, "data", "text", b["slug"] + ".json")))
        with open(os.path.join(self.out, "data", "books.json"), encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)), len(self.books))

    def test_chapter_counts_match_frontmatter(self):
        for b in self.books:
            want = int(b["meta"].get("chapters") or 0)
            if want:
                got = len([n for n in b["nav"] if not n.get("part")])
                self.assertEqual(got, want, b["slug"])

    def test_every_book_has_an_introduction(self):
        for b in self.books:
            self.assertTrue(b["tagline"] and b["intro"], b["key"])

    def test_no_raw_markdown_or_broken_internal_links(self):
        ids = {}
        for rel in self.site.pages:
            with open(os.path.join(self.out, rel), encoding="utf-8") as f:
                ids[rel] = (f.read())
        for rel, page in ids.items():
            self.assertNotRegex(page, r"\*\*\d+\*\*", rel)
            for href in re.findall(r'href="([^"#:?]+\.html)(?:#([^"]+))?"', page):
                target = os.path.normpath(os.path.join(os.path.dirname(rel), href[0]))
                self.assertIn(target, ids, f"{rel} links to missing {href[0]}")
                if href[1]:
                    self.assertIn(f'id="{href[1]}"', ids[target], f"{rel} links to missing #{href[1]} in {target}")

    def test_sitemap(self):
        with open(os.path.join(self.out, "sitemap.xml"), encoding="utf-8") as f:
            self.assertIn("https://example.org/oeb/read/genesis.html", f.read())

    def test_no_escaped_quote_entities_in_reader_pages(self):
        for rel in self.site.pages:
            if not rel.startswith("read/"):
                continue
            with open(os.path.join(self.out, rel), encoding="utf-8") as f:
                page = f.read()
            self.assertNotIn("&amp;emsp;", page, rel)
            # a leaked blockquote marker would show up as a flattened
            # paragraph beginning with an escaped ">"; editorial angle
            # brackets inside text are legitimate and stay escaped
            self.assertNotRegex(page, r'<p id="p\d+">&gt;', rel)
        with open(os.path.join(self.out, "read", "acts.html"), encoding="utf-8") as f:
            page = f.read()
        self.assertIn("<blockquote", page)
        self.assertIn("Moloch", page)

    def test_translation_notes_are_searchable(self):
        # variant name spellings hidden in notes must be findable: the
        # Acts 7:43 note carries "Remphan", the Amos 5:26 note the chain
        with open(os.path.join(self.out, "data", "text", "acts.json"), encoding="utf-8") as f:
            rows = json.load(f)
        note_rows = [r for r in rows if r[0].startswith("fn")]
        self.assertTrue(note_rows)
        joined = " ".join(r[2] for r in note_rows)
        self.assertIn("Remphan", joined)
        self.assertIn("Kiyyun", joined)
        with open(os.path.join(self.out, "data", "text", "amos.json"), encoding="utf-8") as f:
            amos_rows = json.load(f)
        self.assertTrue(any(r[0] == "fn1" for r in amos_rows))
        with open(os.path.join(self.out, "read", "acts.html"), encoding="utf-8") as f:
            page = f.read()
        self.assertIn('id="fn15"', page)  # the new note kept sequential numbering

    def test_context_notes_in_reader(self):
        for slug, nid in (("acts", "sn-acts-7-43"), ("amos", "sn-amos-5-26")):
            with open(os.path.join(self.out, "read", slug + ".html"), encoding="utf-8") as f:
                page = f.read()
            self.assertIn(f'id="{nid}"', page)
            self.assertIn('class="sidenote"', page)
        with open(os.path.join(self.out, "data", "text", "acts.json"), encoding="utf-8") as f:
            self.assertIn("Context note", [r[1] for r in json.load(f)])
        # tests build without the study graph, so no graph markers appear
        with open(os.path.join(self.out, "read", "acts.html"), encoding="utf-8") as f:
            self.assertNotIn('sup class="gk"', f.read())

    def test_book_switcher_on_every_reader_page(self):
        for b in self.books:
            with open(os.path.join(self.out, "read", b["slug"] + ".html"), encoding="utf-8") as f:
                page = f.read()
            self.assertIn('<select id="book-jump">', page, b["slug"])
            # Every book is offered exactly once, grouped into sections.
            opts = re.findall(r'<option value="([^"]+)"', page)
            self.assertEqual(len(opts), len(self.books), b["slug"])
            self.assertEqual(len(set(opts)), len(opts), b["slug"])
            for sec in ("old-testament", "new-testament", "broader-canon", "supplementary"):
                self.assertIn(f'<optgroup label="{build_site.SECTION_LABEL[sec]}">', page, b["slug"])
            # The current book is selected.
            self.assertIn(f'<option value="{b["slug"]}" selected>', page, b["slug"])

    def test_bookmark_ui_on_every_reader_page(self):
        self.assertEqual(len(build_site.MARK_COLORS), 10)
        self.assertEqual(len(set(build_site.MARK_COLORS)), 10)
        for b in self.books:
            with open(os.path.join(self.out, "read", b["slug"] + ".html"), encoding="utf-8") as f:
                page = f.read()
            self.assertIn('data-action="markpop"', page, b["slug"])
            self.assertIn('id="markpop"', page, b["slug"])
            self.assertIn('id="marks"', page, b["slug"])
            self.assertIn('id="marks-list"', page, b["slug"])
            dots = re.findall(r'class="mk-dot c(\d)"', page)
            self.assertEqual([int(d) for d in dots], list(range(10)), b["slug"])

    def test_styles_and_script_cover_the_new_ui(self):
        with open(os.path.join(self.out, "assets", "style.css"), encoding="utf-8") as f:
            css = f.read()
        for i, color in enumerate(build_site.MARK_COLORS):
            self.assertIn(f"--mk-c{i}:", css, color)
        for sel in (".drawer-books select", ".mark-dots", ".mk-dot", ".drawer-books",
                    ".mark-row", ".popover.markpop", ".mark-badge", "sup.v.marked"):
            self.assertIn(sel, css)
        with open(os.path.join(self.out, "assets", "app.js"), encoding="utf-8") as f:
            js = f.read()
        self.assertIn("oeb:marks", js)
        self.assertIn("book-jump", js)
        self.assertIn("markpop", js)
        # The colour list in the script must match the generator's.
        m = re.search(r"MK_NAMES = \[([^\]]+)\]", js)
        self.assertIsNotNone(m)
        self.assertEqual([c.strip().strip('"') for c in m.group(1).split(",")],
                         build_site.MARK_COLORS)


    def test_context_note_chip_in_readbar(self):
        # the bar counts the book's context notes and jumps to the first;
        # books without notes carry no chip
        for slug, want in (("acts", "2 notes"), ("amos", "1 note"), ("genesis", None)):
            with open(os.path.join(self.out, "read", slug + ".html"), encoding="utf-8") as f:
                page = f.read()
            if want:
                self.assertIn('class="rb-notes"', page, slug)
                self.assertIn(want, page, slug)
            else:
                self.assertNotIn("rb-notes", page, slug)
        with open(os.path.join(self.out, "read", "acts.html"), encoding="utf-8") as f:
            self.assertIn('href="#sn-acts-7-43"', f.read())

    def test_ai_navigation_layer(self):
        # llms.txt maps the site for agents: licence, feeds, and the skill graph.
        with open(os.path.join(self.out, "llms.txt"), encoding="utf-8") as f:
            llms = f.read()
        self.assertTrue(llms.startswith("# Open Ethiopian Bible"))
        self.assertIn("CC0-1.0", llms)
        for feed in ("data/books.json", "data/text/<slug>.json", "sitemap.xml"):
            self.assertIn(feed, llms)
        for target in ("SKILL.md", "index.json", "notes/README.md", "study/index.html",
                       "history/index.html", "about.html"):
            self.assertIn(target, llms)
        # every book is offered as a markdown mirror, and the mirror exists and
        # is byte-identical to the repository source
        for b in self.books:
            self.assertIn(f"[{b['short']}](read/{b['slug']}.md)", llms)
            mirror = os.path.join(self.out, "read", b["slug"] + ".md")
            self.assertTrue(os.path.exists(mirror), b["slug"])
            with open(mirror, encoding="utf-8") as f, open(b["path"], encoding="utf-8") as src:
                self.assertEqual(f.read(), src.read(), b["slug"])
        # the About page points humans and machines at the same feeds
        with open(os.path.join(self.out, "about.html"), encoding="utf-8") as f:
            about = f.read()
        self.assertIn("llms.txt", about)
        self.assertIn("SKILL.md", about)


class TestGraphBuild(unittest.TestCase):
    """A minimal one-card graph: the reader gains markers, a citing-cards
    strip on the quoted book, and the study index renders the card."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = os.path.join(cls.tmp.name, "site")
        ref = os.path.join(cls.tmp.name, "graph", "reference")
        os.makedirs(ref)
        with open(os.path.join(ref, "kg--test-card.md"), "w", encoding="utf-8") as f:
            f.write('---\ntitle: "A test card quoting Acts"\n'
                    'source_name: "A test translation"\n'
                    'fetched: "2026-10-26"\n'
                    '---\n\n'
                    "# Test card\n\n"
                    "<!-- Fetched from https://example.org/src on 2026-10-26. -->\n"
                    "It quotes Acts 7:43 in its argument.\n")
        cls.site, cls.books, cls.cards = build_site.build(cls.out, ref, "https://example.org/oeb/")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_book_page_lists_citing_study_cards(self):
        with open(os.path.join(self.out, "read", "acts.html"), encoding="utf-8") as f:
            page = f.read()
        self.assertIn('class="book-cards"', page)
        self.assertIn('href="../study/test-card.html"', page)
        self.assertIn("A test card quoting Acts", page)
        self.assertIn('sup class="gk"', page)  # the verse marker still lands
        with open(os.path.join(self.out, "read", "genesis.html"), encoding="utf-8") as f:
            self.assertNotIn("book-cards", f.read())

    def test_study_index_renders_the_card(self):
        with open(os.path.join(self.out, "study", "index.html"), encoding="utf-8") as f:
            self.assertIn('href="test-card.html"', f.read())

    def test_provenance_facts_not_comments(self):
        with open(os.path.join(self.out, "study", "test-card.html"), encoding="utf-8") as f:
            page = f.read()
        self.assertNotIn("<!--", page)
        self.assertIn("A test translation", page)   # source_name fact
        self.assertIn("Fetched 2026-10-26", page)   # fetched fact


if __name__ == "__main__":
    unittest.main()
