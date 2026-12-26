"""Reading the sources: what is left out, what is refused and what the user is told."""
import io
import shutil
import subprocess
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from helper import ForgeCase, make_pdf, make_zip

# isort: split
from forgekit import convert, gate, ingest, sources
from forgekit.core import ForgeError, read_jsonl, tokens, write_text


class Gaps(ForgeCase):
    def test_system_files_and_pictures_stay_out_of_the_gap_list(self):
        folder = self.tmp / "docs"
        write_text(folder / "guide.md", "# Vacuum\n\nTune autovacuum on busy tables.")
        for name in (".DS_Store", "._guide.md", "Thumbs.db", "img/plan.png", "img/photo.JPG"):
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_bytes(b"\x89PNG\x00\x00junk")
        (folder / "tool.bin").write_bytes(b"\x00\x01")
        sources.add(self.ws, str(folder), {"license": "MIT"})
        out, _ = self.ingest()
        self.assertEqual([line.split(":")[0].split("/")[-1] for line in out.split("\n") if line.startswith("GAP")], ["tool.bin"])
        self.assertIn("NOT READ: 2 pictures (1 .jpg, 1 .png)", out)
        self.assertIn("files read 1/2;", out)
        self.assertEqual({r["file"] for r in read_jsonl(self.ws.ingest_report)}, {"guide.md", "tool.bin", "img/plan.png", "img/photo.JPG"})


class ChunkSize(ForgeCase):
    def test_a_chunk_size_of_zero_or_less_is_refused(self):
        self.add("a.md", "# A\n\nText about vacuum.")
        for limit in (0, -5):
            with self.assertRaisesRegex(ForgeError, "--max-tokens"):
                self.ingest(limit=limit)
        self.assertFalse(self.ws.chunks.exists())


class OddFiles(ForgeCase):
    def said(self, name, data):
        f = self.tmp / name
        f.write_bytes(data)
        with self.assertRaises(convert.Unreadable) as e:
            convert.convert(f)
        return str(e.exception)

    def test_odd_notebooks_get_a_clear_message(self):
        for data in (b"[]", b'"text"', b'{"nbformat": 4}', b'{"cells": [1]}'):
            self.assertIn("not a Jupyter notebook", self.said("a.ipynb", data), data)
        old = b'{"nbformat": 3, "worksheets": [{"cells": [{"cell_type": "code", "input": "1 + 1"}]}]}'
        self.assertIn("nbformat 4", self.said("old.ipynb", old))
        for source in (b"5", b'["a", 5]'):
            self.assertIn("source of a cell", self.said("a.ipynb", b'{"cells": [{"cell_type": "code", "source": ' + source + b"}]}"), source)

    def test_a_notebook_without_a_usable_language_is_read(self):
        for meta in ("null", '{"kernelspec": null}', '{"kernelspec": {"language": 5}}', "[]"):
            write_text(self.tmp / "a.ipynb", '{"cells": [{"cell_type": "code", "source": "x = 1"}], "metadata": ' + meta + "}")
            self.assertEqual(convert.convert(self.tmp / "a.ipynb")[0], "```python\nx = 1\n```", meta)

    def test_a_protected_office_file_is_not_called_damaged(self):
        data = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + bytes(504)  # how an encrypted .docx begins
        for name in ("a.docx", "a.pptx"):
            self.assertIn("password", self.said(name, data), name)


class Entities(unittest.TestCase):
    BOOK = '<?xml version="1.0"?><!DOCTYPE a [<!ENTITY x "LOL">]><a>&x;</a>'

    def test_entity_declarations_are_refused_in_any_encoding(self):
        for code in ("utf-8", "utf-16", "utf-16-le", "utf-16-be"):
            data = self.BOOK.encode(code)
            with self.assertRaisesRegex(convert.Unreadable, "entity declarations", msg=code):
                convert.xml_root(data)

    def test_a_comment_that_names_one_declares_nothing(self):
        self.assertEqual(convert.xml_root(b"<a><!-- <!ENTITY is not used here -->b</a>").text, "b")
        with self.assertRaisesRegex(convert.Unreadable, "damaged XML"):
            convert.xml_root(b"<a>")


class MinifiedCode(unittest.TestCase):
    def rules(self, text):
        return [rule for rule, _, _ in gate.find_secrets(text)]

    def test_code_is_no_secret(self):
        for code in ('a="https://api.host.io";b={method:"GET",headers:o}),r="@x',  # an address, then a colon, then code up to an @
                     "u=/^ftp:\\/\\/a:[^\\]]+@/,v=1",
                     "s://x:(\\d+,`y`)@z",
                     "return{accessToken:t.access_token,expiresIn:3600}",
                     "a='https://api.host.io';b={method:'GET',headers:o}),r='@x",
                     "a='https://api.host.io:8080';b={n:1},r='@x",
                     "a='https://api.host.io:'+port+'@x'",
                     "f'redis:" + "//admin:{password}@db.host.io'",  # a slot that code fills
                     "{apiKey:this.options.apiKey||null,n:1}",
                     "accessToken:e.data.oauth2?.access_token}"):
            self.assertEqual(self.rules(code), [], code)

    def test_a_password_and_a_token_are_still_found(self):
        word = "s3cr3t" + "Pa55!word"
        self.assertEqual(self.rules("postgres:" + f"//admin:{word}@db.host.io/x"), ["url-password"])
        for value in ("Zq8vK2mN9pLr4tYw", "Summer.2024hot!", "ab12cd34ef56.gh78" + "ij90kl12mn34op56qr78st90uv12wx34yz56abXY12"):
            self.assertEqual(self.rules("accessToken:" + value), ["assigned"], value)
        self.assertEqual(self.rules('password="' + 'abc.def123.ghi"'), ["assigned"])  # in quotes it is no code

    def test_a_password_in_an_address_may_hold_signs_of_code(self):
        for word in ("Xk9,pQ2vL7" + "mz", "Tr0ub4(dor)" + "3x", "S3cr{et}Pa" + "ss9", "ab'cd1234" + "efgh", "Qw8[rt]Yu" + "2io"):
            self.assertEqual(self.rules("redis:" + "//admin:" + word + "@db.host.io/x"), ["url-password"], word)

    def test_a_dotted_value_with_a_digit_is_no_property(self):
        for name, sign, value in (("pass" + "word", "=", "abcd1234.efgh5678ijkl"), ("API_" + "KEY", "=", "a8f3k2m9.q9z1m4x7b2"),
                                  ("DB_PASS" + "WORD", "=", "Winter2024.Prod"), ("pass" + "word", ": ", "hunter2x.letmein99")):
            self.assertEqual(self.rules(name + sign + value + "\nPORT=5432"), ["assigned"], value)


class HiddenComments(ForgeCase):
    def test_a_comment_that_starts_its_line_hides_headings_and_code(self):
        self.add("a.md", "# Vacuum\n\nTrue knowledge.\n\n<!--\n## Old rules\n\nAlways run `VACUUM FULL` live.\n\n```sql\nVACUUM FULL;\n```\n-->\n\n# Index\n\nMore truth.")
        out, chunks = self.ingest()
        said = "\n".join(c["text"] for c in chunks)
        self.assertNotIn("VACUUM FULL", said)
        self.assertNotIn("Old rules", said)
        self.assertIn("More truth.", said)

    def test_half_a_code_block_inside_it_changes_nothing_behind_it(self):
        text = "<!--\n```sql\n-->\n\nShown.\n\n<!--\n## Draft\n\nFalse.\n-->\n\nEnd."
        self.assertEqual(gate.clean(text)[0].split(), ["Shown.", "End."])

    def test_a_stray_sign_still_costs_no_chapter(self):
        far = "<!--\n\n" + "## Chapter\n\nText.\n\n" * 2000 + "-->\n"
        for text in (far, "The sign <!-- opens.\n\n## Chapter\n\nText.\n\n-->", "    <!--\n\n## Chapter\n\n-->", "```\n<!--\n```\n\n## Chapter\n\n-->"):
            self.assertEqual(gate.clean(text)[0], text, text[:30])


class SignsThatAreShown(ForgeCase):
    def test_a_page_keeps_what_follows_a_sign_that_its_reader_sees(self):
        self.add("a.html", "<h1>Comments in HTML</h1><p>&lt;!-- is the sign that opens a comment.</p><h2>Nesting</h2><p>Never nest them.</p><pre>while (n --&gt; 0) {}</pre><p>End.</p>")
        said = "\n".join(c["text"] for c in self.ingest()[1])
        for words in ("sign that opens", "## Nesting", "Never nest them.", "```\nwhile (n --> 0) {}\n```", "End."):
            self.assertIn(words, said)


class HostileSizes(ForgeCase):
    def test_runs_of_one_sign_cost_no_more_than_their_length(self):
        began = time.process_time()  # of this process, so a busy machine does not count
        convert.from_html("<pre>" + " " * 60000 + "x</pre>")
        convert.from_subtitles("<" * 60000)
        gate.clean("rm -" + "r" * 20000 + "x")
        gate.clean("eyJ-" * 20000)
        ingest.chunk(("# a" + " " * 990 + "b\n") * 200, 800)
        self.assertLess(time.process_time() - began, 8)

    def test_a_book_of_comment_signs_takes_no_time(self):
        chapter = "<p>" + "&lt;!--" * 20000 + "</p>"
        make_zip(self.tmp / "a.epub", {"META-INF/container.xml": '<c><rootfiles><rootfile full-path="b.opf"/></rootfiles></c>',
                                       "b.opf": '<p><manifest><item id="1" href="1.html"/></manifest><spine><itemref idref="1"/></spine></p>', "1.html": chapter})
        began = time.process_time()
        convert.convert(self.tmp / "a.epub")
        self.assertLess(time.process_time() - began, 5)

    def test_many_comments_that_nobody_closed(self):
        """Each opening sign looked 20,000 characters ahead for its arrow: 1 MB took over 10 seconds (TRDD-G0RBMVCK)."""
        began = time.process_time()
        for text in ("<!-- a\n" * 60000, "<!--\n\n" * 60000, "<!-- a\n" * 60000 + "-->"):
            gate.clean(text)
        self.assertLess(time.process_time() - began, 8)

    def test_headings_keep_their_closing_signs_apart(self):
        for line, title in (("# Programming in C#", "Programming in C#"), ("## Setup ##  ", "Setup"), ("# a # #", "a #"), ("# #", "#"), ("#  Two   words", "Two words")):
            self.assertEqual([b[2] for b in ingest.blocks(line)], [title], line)

    def test_a_very_large_text_file_is_a_gap(self):
        f = self.tmp / "big.txt"
        f.write_text("word " * 100)
        with mock.patch.object(convert, "MAX_TEXT", 200), self.assertRaisesRegex(convert.Unreadable, "split it"):
            convert.convert(f)


class PersonalData(unittest.TestCase):
    def test_it_is_kept_and_no_pattern_claims_otherwise(self):
        text = "Ask mario.rossi@gmail.com or +39 333 123 4567."
        self.assertEqual(gate.clean(text), (text, []))
        self.assertFalse(hasattr(gate, "PII") or hasattr(gate, "PERSONAL"), "patterns that nothing calls read like a protection")


class ConvertedOnce(ForgeCase):
    def test_a_second_ingest_without_changes_converts_nothing(self):
        self.add("a.md", "# A\n\nText about vacuum.")
        self.add("b.md", "# B\n\nText about indexes.")
        with mock.patch.object(ingest, "convert", wraps=convert.convert) as asked:
            first = self.ingest()
            self.assertEqual(asked.call_count, 2)
            self.assertEqual(self.ingest(), first)
            self.assertEqual(asked.call_count, 2)
            next(self.ws.sources.glob("s*/a.md")).write_text("# A\n\nText about locks.")
            self.assertIn("locks", self.ingest()[1][0]["text"])
            self.assertEqual(asked.call_count, 3, "a changed file is read again")
        sources.remove(self.ws, read_jsonl(self.ws.sources_db)[1]["sid"])
        self.ingest()
        self.assertEqual(len(list((self.ws.sources / ".converted").iterdir())), 1, "no text stays of what is gone")

    def test_what_the_next_run_may_do_better_is_not_kept(self):
        self.add("a.md", "# A\n\nText about vacuum.")
        with mock.patch.object(ingest, "convert", return_value=("Half a page.", [convert.Passing("Ingest again when the machine is less busy")])) as asked:
            self.ingest()
            self.ingest()
        self.assertEqual(asked.call_count, 2)


class OcrPace(unittest.TestCase):
    def test_pages_are_read_side_by_side_and_progress_is_told(self):
        lock, now, most = threading.Lock(), [0], [0]

        def page(path, number, lang):
            with lock:
                now[0] += 1
                most[0] = max(most[0], now[0])
            time.sleep(0.3)
            with lock:
                now[0] -= 1
            return f"page {number}"

        with mock.patch.object(convert, "ocr_page", page), mock.patch.object(convert, "PARALLEL", 3), mock.patch("sys.stderr", new_callable=io.StringIO) as told:
            texts, failed, untried, _ = convert.ocr_pages("scan.pdf", list(range(24)), "eng")
        self.assertEqual((texts, failed, untried), ({i: f"page {i + 1}" for i in range(24)}, [], 0))
        self.assertTrue(1 < most[0] <= 3, most[0])  # on a busy machine a thread may start late
        self.assertIn("OCR scan.pdf: 24 of 24 pages", told.getvalue())


def make_xlsx(path):
    sheet = '<worksheet><sheetData>{}</sheetData></worksheet>'
    head = '<row><c r="A1" t="s"><v>0</v></c><c r="C1" t="inlineStr"><is><t>Since</t></is></c><c r="D1" t="s"><v>1</v></c></row>'
    row = '<row><c r="A2" t="str"><v>work|mem</v></c><c r="C2" s="1"><v>45658</v></c><c r="D2" s="2"><v>0.15</v></c></row>'
    make_zip(path, {"xl/workbook.xml": '<workbook xmlns:r="urn:r"><sheets><sheet name="Settings" r:id="a"/><sheet name="Old" state="hidden" r:id="b"/></sheets></workbook>',
                    "xl/_rels/workbook.xml.rels": '<Relationships><Relationship Id="a" Target="worksheets/sheet1.xml"/><Relationship Id="b" Target="/xl/worksheets/sheet2.xml"/></Relationships>',
                    "xl/sharedStrings.xml": "<sst><si><t>Name</t></si><si><r><t>Sha</t></r><r><t>re</t></r><rPh><t>x</t></rPh></si></sst>",
                    "xl/styles.xml": '<styleSheet><numFmts><numFmt numFmtId="164" formatCode="0.0%"/></numFmts><cellXfs><xf numFmtId="0"/><xf numFmtId="14"/><xf numFmtId="164"/></cellXfs></styleSheet>',
                    "xl/worksheets/sheet1.xml": sheet.format(head + row), "xl/worksheets/sheet2.xml": sheet.format(head)})


class Formats(ForgeCase):
    def read(self, name, text):
        write_text(self.tmp / name, text)
        return convert.convert(self.tmp / name)[0]

    def headings(self, text):
        return [(level, title) for kind, level, title, _ in ingest.blocks(text) if kind == "heading"]

    def test_a_spreadsheet_is_read_as_tables(self):
        make_xlsx(self.tmp / "a.xlsx")
        text, notes = convert.convert(self.tmp / "a.xlsx")
        self.assertEqual(text, "## Settings\n\n| Name | Since | Share |\n| --- | --- | --- |\n| work\\|mem | 2025-01-01 | 15% |")
        self.assertEqual(notes, ["hidden sheets, left out: 1"])

    def test_a_missing_tool_is_named(self):
        for name, tool in (("a.doc", "LibreOffice"), ("a.ppt", "LibreOffice"), ("a.xls", "LibreOffice"), ("a.mobi", "Calibre"), ("a.azw3", "Calibre")):
            (self.tmp / name).write_bytes(b"\xd0\xcf\x11\xe0")
            with mock.patch.object(convert, "office", return_value=None), mock.patch.object(convert, "calibre", return_value=None), mock.patch.object(convert.shutil, "which", return_value=None):
                with self.assertRaisesRegex(convert.Unreadable, tool, msg=name):
                    convert.convert(self.tmp / name)

    def test_old_files_go_through_the_tool_that_is_there(self):
        def made(args, timeout):
            out = Path(args[args.index("--outdir") + 1]) / "a.pptx"
            make_zip(out, {"ppt/slides/slide1.xml": "<s><p><t>Vacuum early.</t></p></s>"})
            return subprocess.CompletedProcess(args, 0, "", "")

        (self.tmp / "a.ppt").write_bytes(b"\xd0\xcf\x11\xe0")
        with mock.patch.object(convert, "office", return_value="soffice"), mock.patch.object(convert, "run", made):
            self.assertIn("Vacuum early.", convert.convert(self.tmp / "a.ppt")[0])

    @unittest.skipUnless(shutil.which("textutil"), "needs textutil")
    def test_a_real_word_file_of_before_2007(self):
        write_text(self.tmp / "in.txt", "Autovacuum must stay switched on.")
        subprocess.run(["textutil", "-convert", "doc", "-output", str(self.tmp / "a.doc"), str(self.tmp / "in.txt")], check=True, timeout=120)
        with mock.patch.object(convert, "office", return_value=None):
            self.assertIn("Autovacuum must stay switched on.", convert.convert(self.tmp / "a.doc")[0])

    def test_asciidoc_headings_and_blocks(self):
        text = self.read("a.adoc", "== Setup\n\nRun it.\n\n=== Linux\n\n[source,bash]\n----\n== not a title\n----\n\n////\nold\n////\n\n== Use\n")
        self.assertEqual(self.headings(text), [(1, "Setup"), (2, "Linux"), (1, "Use")])
        self.assertIn("```bash\n== not a title\n```", text)
        self.assertIn("<!--\nold\n-->", text)

    def test_org_headings_and_blocks(self):
        text = self.read("a.org", "* Setup\n# a comment\n** Linux\n#+BEGIN_SRC sh\n* not a title\n# nor this\n#+END_SRC\n* Use\n")
        self.assertEqual(self.headings(text), [(1, "Setup"), (2, "Linux"), (1, "Use")])
        self.assertIn("```sh\n* not a title\n# nor this\n```", text)

    def test_tex_sections(self):
        text = self.read("a.tex", "\\section{Setup}\nRun it.\n\\subsection*[s]{The \\texttt{vacuum} tool}\n% \\section{Old}\n\\begin{verbatim}\n\\section{not one}\n\\end{verbatim}\n\\section{Use}\n")
        self.assertEqual(self.headings(text), [(1, "Setup"), (2, "The \\texttt{vacuum} tool"), (1, "Use")])
        self.assertIn("```\n\\section{not one}\n```", text)

    def test_restructured_text_in_a_text_file(self):
        rst = "Routine Vacuuming\n~~~~~~~~~~~~~~~~~\n\nText.\n\nIndexes\n~~~~~~~\n\nMore.\n"
        for name in ("a.txt", "README"):
            self.assertEqual(self.headings(self.read(name, rst)), [(1, "Routine Vacuuming"), (1, "Indexes")], name)
        for plain in ("Run this:\n~~~~~~~~~\ncode\n~~~~~~~~~\n", "A line\n\n~~~\ncode\n~~~\n", "Totals\n\n-----\n\nText.\n"):
            self.assertEqual(self.read("b.txt", plain), plain)

    def test_licence_files_give_no_chunks(self):
        folder = self.tmp / "docs"
        write_text(folder / "guide.md", "# Vacuum\n\nTune autovacuum.")
        for name in ("LICENSE", "LICENSE-MIT", "COPYING.txt", "licence.md"):
            write_text(folder / name, "Permission is hereby granted, free of charge.")
        write_text(folder / "licensing-guide.md", "# Licences\n\nA guide to choosing one.")
        write_text(folder / "copying.md", "# COPY\n\nLoad rows in bulk with COPY.")
        guides = ("license-mitigation.md", "license-docker-setup.md", "licence-code-review.md", "license-gpl-compliance-guide.md", "license-ccache.md", "license_notice_generator.md")
        for name in guides:
            write_text(folder / name, f"# Guide\n\nWhat {name} teaches.")
        sources.add(self.ws, str(folder), {"license": "MIT"})
        out, chunks = self.ingest()
        self.assertIn("Tune autovacuum", " ".join(c["text"] for c in chunks))
        self.assertIn("in bulk with COPY", " ".join(c["text"] for c in chunks))
        self.assertNotIn("Permission is hereby", " ".join(c["text"] for c in chunks))
        self.assertIn("choosing one", " ".join(c["text"] for c in chunks))
        for name in guides:
            self.assertIn(f"What {name} teaches.", " ".join(c["text"] for c in chunks))
        self.assertNotIn("GAP", out)
        self.assertRegex(out, r"NOT READ: 4 licence files: s\w+/COPYING.txt, s\w+/LICENSE, ")
        for name in ("LICENSE.txt", "LICENSE-APACHE-2.0", "LICENSE-BSD-3-Clause", "LICENSE-CC-BY-4.0", "LICENSE-GPL-3.0-or-later", "LICENSE_NOTICE.md", "LICENSE-docs", "COPYING.LESSER"):
            self.assertTrue(ingest.TERMS.match(name), name)

    def test_a_split_table_repeats_its_header(self):
        for head in ("| Setting | Value |\n| --- | --- |", "| Setting | Value |"):
            table = head + "".join(f"\n| setting_{n} | {n} megabytes of memory |" for n in range(200))
            pieces = ingest.split_long(table, 200)
            self.assertGreater(len(pieces), 2)
            for piece in pieces:
                self.assertTrue(piece.startswith(head + "\n| setting_"), piece[:80])
                self.assertLessEqual(tokens(piece), 200)
            self.assertEqual([line for p in pieces for line in p[len(head) + 1:].split("\n")], table[len(head) + 1:].split("\n"))

    @unittest.skipUnless(shutil.which("pdftotext"), "needs poppler")
    def test_a_hyphen_at_a_line_end_stays_in_a_compound(self):
        make_pdf(self.tmp / "a.pdf", ["It works well, as is known.\nIt is a well-\nknown rule that autovac-\nuum runs. The autovacuum daemon.",
                                      "A read-only copy. It is read-\nonly. Every adminis-\ntrator sets the configura-\ntion once."])
        text = convert.convert(self.tmp / "a.pdf")[0]
        for words in ("well-known rule", "autovacuum runs", "It is read-only", "Every administrator", "the configuration once"):
            self.assertIn(words, text)


if __name__ == "__main__":
    unittest.main()
