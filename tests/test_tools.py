#!/usr/bin/env python3
"""Unit tests for tools/render.py and tools/validate.py (stdlib unittest).

Run: python3 -m unittest discover -s tests -v
"""
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(HERE), "tools")
sys.path.insert(0, TOOLS)

import render  # noqa: E402
import validate  # noqa: E402


class TestFrontmatter(unittest.TestCase):
    def test_parse(self):
        text = ('---\n'
                'title: "The Book of X"\n'
                'canon_book: null\n'
                'chapters: 3\n'
                'words: 100\n'
                '---\n'
                '# The Book of X\n')
        meta, body = render.parse_frontmatter(text)
        self.assertEqual(meta["title"], "The Book of X")
        self.assertIsNone(meta["canon_book"])
        self.assertEqual(meta["chapters"], "3")
        self.assertTrue(body.startswith("# The Book of X"))


class TestOrdering(unittest.TestCase):
    def test_section_order_then_number(self):
        with tempfile.TemporaryDirectory() as tmp:
            books_dir = os.path.join(tmp, "books")
            for sub, name in [("old-testament", "02-b.md"), ("old-testament", "01-a.md"),
                              ("new-testament", "01-c.md"), ("supplementary", "01-d.md")]:
                d = os.path.join(books_dir, sub)
                os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, name), "w") as f:
                    f.write('---\ntitle: "T"\n---\n\nbody\n')
            old_root = render.ROOT
            render.ROOT = tmp
            try:
                got = [os.path.relpath(p, tmp) for p in render.books()]
            finally:
                render.ROOT = old_root
        self.assertEqual(got, [
            os.path.join("books", "old-testament", "01-a.md"),
            os.path.join("books", "old-testament", "02-b.md"),
            os.path.join("books", "new-testament", "01-c.md"),
            os.path.join("books", "supplementary", "01-d.md"),
        ])

    def test_unique_book_ids(self):
        meta = {"title": "Same Title"}
        id_ot = render.book_id(meta, "books/old-testament/01-x.md")
        id_nt = render.book_id(meta, "books/new-testament/01-x.md")
        self.assertNotEqual(id_ot, id_nt)
        self.assertTrue(id_ot.startswith("ot-1-"))
        self.assertTrue(id_nt.startswith("nt-1-"))


class TestHtml(unittest.TestCase):
    def test_escapes_raw_html(self):
        out = render.body_to_html("<p>evil <script>alert(1)</script> & more</p>", "bk-1")
        self.assertNotIn("<script>", out)
        self.assertIn("&lt;script&gt;", out)
        self.assertIn("&amp;", out)

    def test_headings_and_verses(self):
        body = "## Chapter 1\n\n**1** In the beginning **2** God spoke.\n"
        out = render.body_to_html(body, "ot-1-genesis")
        self.assertRegex(out, r'<h2 id="[^"]+">Chapter 1</h2>')
        self.assertIn("<strong>1</strong>", out)
        self.assertIn("<strong>2</strong>", out)
        self.assertIn("<p>", out)

    def test_quoted_poetry(self):
        body = ("**42** Before.\n\n"
                "> 'Did you offer to me slain animals  \n"
                "> &emsp;forty years in the wilderness?  \n"
                "> **43** You took up the tabernacle of Moloch.  \n\n"
                "**44** After.\n")
        out = render.body_to_html(body, "bk-1")
        self.assertIn("<blockquote>", out)
        self.assertIn("<br>", out)
        self.assertNotIn("&gt;", out)
        self.assertNotIn("&amp;emsp;", out)
        self.assertIn("&emsp;", out)

    def test_footnote_refs_and_defs(self):
        body = ("The grace be multiplied [260].\n"
                "\n"
                "[260] Literally, \"an eternal throne.\"\n")
        out = render.body_to_html(body, "sup-2-1-clement")
        self.assertIn('href="#fn-sup-2-1-clement-260"', out)
        self.assertIn('id="fn-sup-2-1-clement-260"', out)
        self.assertIn("eternal throne", out)

    def test_first_h1_skipped_in_corpus_mode(self):
        body = "# The Book of X\n\n## Chapter 1\n\n**1** text\n"
        out = render.body_to_html(body, "ot-1-x", skip_first_h1=True)
        self.assertNotIn("<h1", out)
        self.assertIn("<h2", out)

    def test_uncertain_marker_not_treated_as_footnote(self):
        out = render.body_to_html("**1** a doubtful reading [uncertain: word X corrupt] here\n", "ot-1-x")
        self.assertIn("[uncertain: word X corrupt]", out)
        self.assertNotIn("fnref", out)


class TestWordCount(unittest.TestCase):
    def test_markup_excluded(self):
        body = "## Chapter 1\n\n**1** hello **2** world *emph* [3]\n\n[3] a note\n"
        # tokens: Chapter, 1?? -> verse markers removed; hello, world, emph, a, note
        w = render.count_words(body)
        self.assertEqual(w, 7)  # Chapter hello world emph a note + "1"? no: markers stripped
        self.assertNotIn("**", render.strip_markup(body))

    def test_verse_markers_not_counted(self):
        body = "**1** one **2** two **3** three\n"
        self.assertEqual(render.count_words(body), 3)


GOOD_BODY = "\n# The Book of Test\n\n## Chapter 1\n\n**1** one two three four\n"


class TestValidate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.books = os.path.join(self.tmp, "books", "old-testament")
        os.makedirs(self.books)
        self.path = os.path.join(self.books, "01-test.md")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write_file(self, body, **fm_over):
        """Write a synthetic book file; `words` is computed unless overridden."""
        fm = {
            "title": '"The Book of Test"',
            "canon_book": '"Test"',
            "canonical_section": '"old-testament"',
            "ethiopian_canon_order": "1",
            "ethiopian_canon": '"included"',
            "text_source": '"test source"',
            "license": '"Public domain"',
            "chapters": "1",
            "words": str(render.count_words(body)),
            "note": '"test"',
        }
        fm.update(fm_over)
        text = "---\n" + "\n".join(f"{k}: {v}" for k, v in fm.items()) + "\n---\n" + body
        with open(self.path, "w") as f:
            f.write(text)

    def run_check(self, path=None):
        self.rep = validate.Report()
        validate.check_file(path or self.path, self.rep)
        return self.rep.errors

    def test_good_file_passes(self):
        self.write_file(GOOD_BODY)
        self.assertEqual(self.run_check(), [])

    def test_missing_key(self):
        self.write_file(GOOD_BODY)
        with open(self.path) as f:
            txt = f.read()
        with open(self.path, "w") as f:
            f.write(txt.replace('license: "Public domain"\n', ""))
        self.assertTrue(any("missing frontmatter key: license" in e for e in self.run_check()))

    def test_bad_license(self):
        self.write_file(GOOD_BODY, license='"CC BY-NC"')
        self.assertTrue(any("bad license" in e for e in self.run_check()))

    def test_forbidden_marker(self):
        self.write_file(GOOD_BODY.replace("one two three four", "one two [obscure] four"))
        self.assertTrue(any("forbidden marker" in e for e in self.run_check()))

    def test_draft_marked_allows_markers(self):
        self.write_file(GOOD_BODY.replace("one two three four", "one two [obscure] four"),
                        status='"draft"')
        self.assertEqual(self.run_check(), [])

    def test_internal_reference(self):
        self.write_file(GOOD_BODY, text_source='"/home/someone/notes/source.txt"')
        self.assertTrue(any("internal reference" in e for e in self.run_check()))

    def test_verse_gap_flagged(self):
        self.write_file(GOOD_BODY.replace("**1** one two three four", "**1** one **3** two three four"))
        self.assertTrue(any("verse gap" in e for e in self.run_check()))

    def test_geez_outside_markers_flagged(self):
        self.write_file(GOOD_BODY.replace("one two three four", "one \u130d\u1315\u131d two three"))
        self.assertTrue(any("Ge'ez script" in e for e in self.run_check()))

    def test_geez_inside_uncertain_marker_ok(self):
        self.write_file(GOOD_BODY.replace("one two three four",
                                          "one [uncertain: \u130d\u1315\u131d corrupt] two three"))
        self.assertEqual(self.run_check(), [])

    def test_words_mismatch(self):
        self.write_file(GOOD_BODY, words="99")
        self.assertTrue(any("words=" in e for e in self.run_check()))

    def test_supplementary_rules(self):
        supp = os.path.join(self.tmp, "books", "supplementary")
        os.makedirs(supp, exist_ok=True)
        p = os.path.join(supp, "01-x.md")
        body = "\n# The Book of Test\n\n## Chapter 1\n\n**1** one two three four\n"
        text = ("---\n"
                'title: "The Book of Test"\n'
                "canon_book: null\n"
                'canonical_section: "supplementary"\n'
                "ethiopian_canon_order: null\n"
                'ethiopian_canon: "outside-canon"\n'
                'text_source: "test source"\n'
                'license: "Public domain"\n'
                "chapters: 1\n"
                f"words: {render.count_words(body)}\n"
                "---\n" + body)
        with open(p, "w") as f:
            f.write(text)
        self.assertEqual(self.run_check(p), [])


class TestCorpusRender(unittest.TestCase):
    """Smoke tests against the real corpus (run from the repo)."""

    def test_corpus_html_renders_and_orders(self):
        doc = render.render_corpus_html()
        self.assertIn("<title>Open Ethiopian Bible</title>", doc)
        self.assertNotIn("88 Books", doc)
        # OT comes before NT in the document
        i_ot = doc.find("Old Testament")
        i_nt = doc.find("New Testament")
        self.assertLess(i_ot, i_nt)
        # no raw markdown verse markers leaked into HTML
        self.assertNotIn("**1**", doc)
        # every book h1 id is unique
        ids = re.findall(r'<h1 id="([^"]+)"', doc)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreater(len(ids), 80)

    def test_stats_runs(self):
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            render.cmd_stats(fix_words=False)
        out = buf.getvalue()
        self.assertIn("files,", out)
        self.assertIn("words (markup excluded)", out)


if __name__ == "__main__":
    unittest.main()