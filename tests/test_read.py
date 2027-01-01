"""Reading the sources: what is left out, what is refused and what the user is told."""
import io
import json
import re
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


A = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="urn:p" xmlns:c="urn:c" xmlns:d="urn:d" xmlns:mc="urn:mc" xmlns:w="urn:w" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
RELS = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{}</Relationships>'


def para(*lines, props=""):
    return f"<a:p>{props}" + "<a:br><a:rPr/></a:br>".join(f"<a:r><a:rPr/><a:t>{line}</a:t></a:r>" for line in lines) + "</a:p>"


def shape(body, kind=""):
    place = f'<p:nvSpPr><p:nvPr><p:ph type="{kind}"/></p:nvPr></p:nvSpPr>' if kind else ""
    return f"<p:sp>{place}<p:txBody>{body}</p:txBody></p:sp>"


def points(values, code=""):
    return (f"<c:formatCode>{code}</c:formatCode>" if code else "") + "".join(f'<c:pt idx="{i}"><c:v>{v}</c:v></c:pt>' for i, v in enumerate(values))


def curve(name, across, up, code=""):
    return f"<c:ser><c:tx><c:strRef><c:strCache>{points([name])}</c:strCache></c:strRef></c:tx><c:cat><c:numRef><c:numCache>{points(across, code)}</c:numCache></c:numRef></c:cat><c:val><c:numRef><c:numCache>{points(up)}</c:numCache></c:numRef></c:val></c:ser>"


class Drawn(ForgeCase):
    """What stands on a slide or in a drawing beside plain paragraphs. Found on 881 real files (TRDD-AG1JTAC6)."""

    def slide(self, body, parts=None, rels=""):
        make_zip(self.tmp / "s.pptx", {"ppt/slides/slide1.xml": f"<p:sld {A}><p:cSld><p:spTree>{body}</p:spTree></p:cSld></p:sld>", "ppt/slides/_rels/slide1.xml.rels": RELS.format(rels), **(parts or {})})
        return convert.convert(self.tmp / "s.pptx")

    def test_a_line_break_parts_two_words(self):
        self.assertEqual(self.slide(shape(para("Automatic verification", "Fluctuat")))[0], "## Slide 1\n\nAutomatic verification\nFluctuat")

    def test_title_depth_and_raised_digits(self):
        raised = '<a:p><a:r><a:t>10</a:t></a:r><a:r><a:rPr baseline="30000"/><a:t>6</a:t></a:r></a:p>'
        self.assertEqual(self.slide(shape(para("Costs", "of it"), "title") + shape(para("Rows") + para("dead", props='<a:pPr lvl="1"/>') + raised))[0],
                         "## Slide 1: Costs of it\n\nRows\n  - dead\n10^6")
        self.assertEqual(self.slide(shape(para("Part two"), "ctrTitle"))[0], "## Slide 1: Part two\n\nPart two", "a title alone is text")

    def test_footers_dates_and_numbers_of_slides_stay_out(self):
        text, notes = self.slide(shape(para("Text")) + shape(para("ACME 2026"), "ftr") + shape(para("7"), "sldNum") + shape(para("1 May"), "dt"))
        self.assertEqual((text, notes), ("## Slide 1\n\nText", ['footers of slides, left out: 1, for example "ACME 2026" x1']))

    def test_a_table_on_a_slide_keeps_its_rows(self):
        rows = "".join("<a:tr>" + "".join(f"<a:tc><a:txBody>{para(c)}</a:txBody></a:tc>" for c in row) + "</a:tr>" for row in (("Mode", "Writers"), ("a|b", "one")))
        self.assertEqual(self.slide(f"<p:graphicFrame><a:graphic><a:graphicData><a:tbl>{rows}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>")[0],
                         "## Slide 1\n\n| Mode | Writers |\n| a\\|b | one |")

    def test_what_is_said_twice_for_old_programs_is_read_once(self):
        self.assertEqual(self.slide(f"<mc:AlternateContent><mc:Choice>{shape(para('New form'))}</mc:Choice><mc:Fallback>{shape(para('New form'))}</mc:Fallback></mc:AlternateContent>")[0], "## Slide 1\n\nNew form")

    def test_steps_of_a_slide_keep_their_numbers(self):
        def step(text, level=0, kind="arabicPeriod", more=""):
            return para(text, props=f'<a:pPr lvl="{level}"><a:buAutoNum type="{kind}"{more}/></a:pPr>')

        text = self.slide(shape(step("Measure") + step("Change one value") + para("the old one", props='<a:pPr lvl="1"/>') + step("in a copy", 1, "alphaLcParenR") + step("on the server", 1, "alphaLcParenR") + step("Measure again")
                                + para("Never") + step("Anew") + step("Fifth", more=' startAt="5"')) + shape(step("Other box", kind="romanUcPeriod") + step("Second", kind="arabicParenBoth")))[0]
        self.assertEqual(text, "## Slide 1\n\n1. Measure\n2. Change one value\n  - the old one\n  a) in a copy\n  b) on the server\n3. Measure again\nNever\n1. Anew\n2. Fifth\n\nI. Other box\n(2) Second")

    def test_the_author_describes_a_picture(self):
        for said, want in (("Plan of the vacuum process", "[image: Plan of the vacuum process]"), ("K:\\my projects\\cow\\pict.png", ""), ("logo", ""), ("A close up of a map&#10;&#10;Description automatically generated", "[image: A close up of a map]")):
            text = self.slide(shape(para("Text")) + f'<p:pic><p:nvPicPr><p:cNvPr id="1" descr="{said}"/></p:nvPicPr></p:pic>')[0]
            self.assertEqual(text, "## Slide 1\n\nText" + (f"\n\n{want}" if want else ""), said)

    def test_a_diagram_is_a_list(self):
        def point(key, text, kind=""):
            return f'<d:pt modelId="{key}" type="{kind}"><d:t>{para(text) if text else ""}</d:t></d:pt>'
        data = f'<d:dataModel {A}><d:ptLst>{point("1", "Analyze")}{point("0", "", "doc")}{point("2", "Vacuum")}{point("3", "dead rows")}{point("9", "Loose")}</d:ptLst><d:cxnLst><d:cxn srcId="0" destId="1" srcOrd="1"/><d:cxn srcId="0" destId="2" srcOrd="0"/><d:cxn srcId="2" destId="3" srcOrd="0"/><d:cxn srcId="3" destId="2" srcOrd="0"/><d:cxn type="presOf" srcId="1" destId="3" srcOrd="0"/></d:cxnLst></d:dataModel>'
        rel, frame = '<Relationship Id="rId2" Target="../diagrams/data1.xml"/>', '<p:graphicFrame><d:relIds r:dm="rId2"/></p:graphicFrame>'
        self.assertEqual(self.slide(frame, {"ppt/diagrams/data1.xml": data}, rel)[0], "## Slide 1\n\n- Vacuum\n  - dead rows\n- Analyze\n- Loose")
        self.assertEqual(self.slide(shape(para("Text")) + frame, {"ppt/diagrams/data1.xml": "<broken"}, rel)[0], "## Slide 1\n\nText\n\n[diagram that could not be read]")
        self.assertIn("diagram that could not be read", self.slide(frame, {}, rel)[0], "the file is not there")

    def chart(self, series, title="Rows per second"):
        data = f"<c:chartSpace {A}><c:chart><c:title><c:tx><c:rich>{para(title)}</c:rich></c:tx></c:title><c:plotArea><c:lineChart>{series}</c:lineChart><c:valAx><c:title>{para('ms')}</c:title></c:valAx></c:plotArea></c:chart></c:chartSpace>"
        return self.slide('<p:graphicFrame><c:chart r:id="rId3"/></p:graphicFrame>', {"ppt/charts/chart1.xml": data}, '<Relationship Id="rId3" Target="/ppt/charts/chart1.xml"/>')[0].split("\n\n", 1)[1]

    def test_a_chart_is_a_table(self):
        self.assertEqual(self.chart(curve("WAL", ["1", "8"], ["4.4000000000000004", "9"]) + curve("DELETE", ["1", "8"], ["2"])),
                         "[chart: Rows per second / ms]\n\n|  | WAL | DELETE |\n| 1 | 4.4 | 2 |\n| 8 | 9 |  |")
        self.assertIn("| 2026-05-01 | 3 |", self.chart(curve("a", ["46143"], ["3"], "m/d/yyyy")))
        self.assertEqual(self.chart(curve("a", ["1"], ["3"]) + curve("b", ["2"], ["4"])).count("\n\n"), 2, "two curves over other values are two tables")

    def test_a_long_chart_is_cut_and_says_so(self):
        n = convert.CHART_ROWS + 7
        text = self.chart(curve("a", range(n), range(n)))
        self.assertEqual((text.count("\n| "), text.endswith("[7 more rows of the chart are left out]")), (1 + convert.CHART_ROWS, True))

    def test_a_chart_in_a_word_document_follows_its_paragraph(self):
        body = f"<w:document {A}><w:body><w:p><w:r><w:t>Before.</w:t></w:r><w:r><w:drawing><c:chart r:id=\"rId3\"/></w:drawing></w:r></w:p><w:p><w:r><w:t>After.</w:t></w:r></w:p></w:body></w:document>"
        make_zip(self.tmp / "a.docx", {"word/document.xml": body, "word/_rels/document.xml.rels": RELS.format('<Relationship Id="rId3" Type="x/chart" Target="charts/chart1.xml"/>'),
                                       "word/charts/chart1.xml": f"<c:chartSpace {A}>{curve('WAL', ['1'], ['4'])}</c:chartSpace>"})
        self.assertEqual(convert.convert(self.tmp / "a.docx")[0], "Before.\n\n[chart]\n\n|  | WAL |\n| 1 | 4 |\n\nAfter.")

    def test_a_date_is_a_date_also_when_the_cell_says_that_it_is_a_number(self):
        """So LibreOffice writes them, and with it each .xls and .ods: dates came as 40118."""
        cells = "".join(f'<c r="{c}1" s="{s}"{kind}><v>{v}</v></c>' for c, s, kind, v in (("A", 1, ' t="n"', 40118), ("B", 1, "", 40118), ("C", 2, ' t="n"', 0.25), ("D", 0, ' t="n"', 7), ("E", 1, ' t="str"', 40118)))
        make_zip(self.tmp / "a.xlsx", {"xl/workbook.xml": f'<workbook {A}><sheets><sheet name="S" r:id="rId1"/></sheets></workbook>', "xl/_rels/workbook.xml.rels": RELS.format('<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'),
                                       "xl/styles.xml": '<styleSheet><numFmts><numFmt numFmtId="165" formatCode="DD/MM/YY"/></numFmts><cellXfs><xf numFmtId="0"/><xf numFmtId="165"/><xf numFmtId="10"/></cellXfs></styleSheet>',
                                       "xl/worksheets/sheet1.xml": f"<worksheet><sheetData><row>{cells}</row></sheetData></worksheet>"})
        self.assertIn("| 2009-11-01 | 2009-11-01 | 25% | 7 | 40118 |", convert.convert(self.tmp / "a.xlsx")[0])

    def test_a_text_box_on_a_sheet_is_read(self):
        make_zip(self.tmp / "a.xlsx", {"xl/workbook.xml": f'<workbook {A}><sheets><sheet name="Notes" r:id="rId1"/></sheets></workbook>', "xl/_rels/workbook.xml.rels": RELS.format('<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'),
                                       "xl/worksheets/sheet1.xml": "<worksheet><sheetData/></worksheet>", "xl/worksheets/_rels/sheet1.xml.rels": RELS.format('<Relationship Id="rId1" Target="../drawings/drawing1.xml"/>'),
                                       "xl/drawings/drawing1.xml": f"<x {A}>{shape(para('Read this first'))}</x>"})
        self.assertEqual(convert.convert(self.tmp / "a.xlsx")[0], "## Notes\n\nRead this first")

    def test_tables_inside_tables_without_end_get_a_clear_message(self):
        deep = 3000
        make_zip(self.tmp / "a.docx", {"word/document.xml": f"<w:document {A}><w:body>" + "<w:tbl><w:tr><w:tc>" * deep + "</w:tc></w:tr></w:tbl>" * deep + "</w:body></w:document>"})
        with self.assertRaisesRegex(convert.Unreadable, "too deeply"):
            convert.convert(self.tmp / "a.docx")


class Small(ForgeCase):
    """Faults of other formats that real files showed (TRDD-AG1JTAC6)."""

    def test_results_of_a_notebook_are_read_and_long_ones_counted(self):
        def result(**k):
            return json.dumps(k)
        outputs = ",".join((result(output_type="stream", text=["3 rows\n", "```\n"]), result(data={"text/plain": "<Figure size 640x480 with 1 Axes>"}), result(data={"text/plain": ["   n\n", "0  1"]}),
                            result(output_type="error", ename="ValueError", evalue="no rows"), result(text="x" * (convert.OUTPUT + 1)), "7", result(text=5)))
        write_text(self.tmp / "a.ipynb", '{"cells": [{"cell_type": "code", "source": "f()", "outputs": [' + outputs + "]}]}")
        self.assertEqual(convert.convert(self.tmp / "a.ipynb"), ("```python\nf()\n```\n\n````text\n3 rows\n```\n````\n\n```text\n   n\n0  1\n```\n\n```text\nValueError: no rows\n```", ["outputs of more than 2000 signs, left out: 1"]))

    def test_a_script_with_an_odd_end_does_not_hide_the_page(self):
        self.assertEqual(convert.from_html('<head><script lang="x">var a;</script language></head><body><p>This is a test.</p>'), "This is a test.")

    def test_a_first_letter_that_is_a_picture_stays(self):
        self.assertEqual(convert.from_html('<p><span><img alt="E" src="e.png"></span>LIZABETH passed.</p><p>Press <img alt="x"> now</p>'), "ELIZABETH passed.\n\nPress  now")

    @unittest.skipUnless(shutil.which("pandoc"), "needs pandoc")
    def test_rtf_is_read_in_the_letters_of_its_fonts(self):
        fonts = rb"{\fonttbl{\f0\fcharset238 A;}{\f1\fcharset128 B;}{\f2\fcharset0 C;}}"
        (self.tmp / "a.rtf").write_bytes(rb"{\rtf1\ansi\ansicpg1252\deff2" + fonts + rb"\f0 mo\'f8e, \f1\'82\'b1\'82\'f1, \f2 caf\'e9\par}")
        self.assertEqual(convert.convert(self.tmp / "a.rtf")[0].strip(), "moře, こん, café")

    @unittest.skipUnless(shutil.which("pandoc"), "needs pandoc")
    def test_code_in_rtf_is_not_cut_at_each_change_of_style(self):
        (self.tmp / "a.rtf").write_bytes(rb"{\rtf1\ansi\deff0{\fonttbl{\f0\fmodern\fcharset0 Courier;}{\f1\fmodern\fcharset128 MS Gothic;}{\f2\fcharset0 A;}}\f2 Run {\f0 VAC}{\f0\lang9 UUM}{\f0\lang7  FULL} at {\f1\'82\'b1}{\f1\'82\'f1}.\par}")
        self.assertEqual(convert.convert(self.tmp / "a.rtf")[0].strip(), "Run `VACUUM FULL` at こん.")

    def test_a_change_of_a_reader_ends_what_was_kept(self):
        write_text(self.tmp / "a.md", "x")
        before = convert.fingerprint(self.tmp / "a.md", "eng", True)
        write_text(self.tmp / "other.py", "# another version")
        with mock.patch.object(convert.rtf, "__file__", str(self.tmp / "other.py")):
            self.assertNotEqual(convert.fingerprint(self.tmp / "a.md", "eng", True), before)

    def test_letters_that_textutil_garbles_are_refused(self):
        """Word 6 and 95 in Cyrillic: 75,000 words of one file came out as Western letters."""
        (self.tmp / "a.doc").write_bytes(b"\xd0\xcf\x11\xe0")
        words = "Проверка установки программы и запуск на данном компьютере"
        for text, fine in ((words.encode("cp1251").decode("cp1252"), False), (words, True), ("Überprüfung der Größe: où êtes-vous", True)):
            def fake(args, *_, text=text, **__):
                make_zip(Path(args[4]), {"word/document.xml": f"<w:document {A}><w:body><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:body></w:document>"})
                return subprocess.CompletedProcess(args, 0, "", "")
            with mock.patch.object(convert, "office", return_value=None), mock.patch.object(convert.shutil, "which", return_value="/usr/bin/textutil"), mock.patch.object(convert, "run", side_effect=fake):
                if fine:
                    self.assertEqual(convert.convert(self.tmp / "a.doc")[0], text)
                else:
                    with self.assertRaisesRegex(convert.Unreadable, "LibreOffice"):
                        convert.convert(self.tmp / "a.doc")


class Known(ForgeCase):
    """One document with known content, written in 42 formats: what did not come back (TRDD-AG1JTAC6)."""
    TOC = '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/"><navMap>{}</navMap></ncx>'

    def book(self, page, points):
        """An epub of one chapter, as Calibre makes it from the old format of the Kindle: its titles are larger letters."""
        toc = "".join(f'<navPoint><navLabel><text>{name}</text></navLabel><content src="{src}"/>{"".join(inner)}</navPoint>' for name, src, *inner in points)
        make_zip(self.tmp / "a.epub", {
            "META-INF/container.xml": '<container><rootfiles><rootfile full-path="content.opf"/></rootfiles></container>', "one.html": f'<html><body class="x">{page}</body></html>', "toc.ncx": self.TOC.format(toc),
            "content.opf": '<package><manifest><item id="a" href="one.html" media-type="application/xhtml+xml"/><item id="n" href="toc.ncx" media-type="application/x-dtbncx+xml"/></manifest><spine toc="n"><itemref idref="a"/></spine></package>'})
        return convert.convert(self.tmp / "a.epub")[0]

    def test_a_book_without_titles_gets_those_of_its_contents(self):
        """Nine books of nine had no title at all, and each was one long section."""
        page = '<p> </p><p id="f1"><span><b>Tuning</b></span></p><p>Text.</p><p><a id="f2"></a><b>CHAPTER I</b></p><p>Costs &amp; <i>rows</i></p><p>More.</p><div id="f3"><p>No title here.</p></div>'
        points = [("Tuning", "one.html"), ("Chapter I. Costs &amp; rows", "one.html#f2", '<navPoint><navLabel><text>Left out</text></navLabel><content src="one.html#f3"/></navPoint>'), ("Gone", "one.html#f9")]
        self.assertEqual(self.book(page, points), "# Tuning\n\nText.\n\n# Chapter I. Costs & rows\n\nMore.\n\n## Left out\n\nNo title here.")
        self.assertEqual(self.book("<h2>Own</h2><p>Text.</p><p id='f1'>Tuning</p>", [("Tuning", "one.html#f1")]), "## Own\n\nText.\n\nTuning", "a book with titles keeps its own")
        self.assertEqual(self.book("<p> </p>Text", [("Cover", "one.html")]), "Text", "a title alone would hide that a page has no text")
        self.assertEqual(self.book("<p>Text.</p>", [("Part I", "one.html"), ("Text.", "one.html")]), "# Part I\n\n# Text.")

    def test_lines_in_typewriter_letters_are_a_listing(self):
        for page, want in (("<p><tt>def a():</tt><br/><span><tt>    </tt></span><tt><b>return</b></tt><tt>\n</tt><tt>1</tt></p>", "```\ndef a():\n    return 1\n```"),
                           ("<p><code>if x:<br>\n&nbsp;&nbsp;y()</code></p>", "```\nif x:\n  y()\n```"),
                           ("<p>Use <code>a</code><br>or <code>b</code></p>", "Use `a`\nor `b`"), ("<p><code>one line</code></p>", "`one line`")):
            self.assertEqual(convert.from_html(page), want, page)

    def test_a_fictionbook_keeps_tables_code_notes_and_depth(self):
        """Its tables were lost without a word."""
        write_text(self.tmp / "a.fb2", """<?xml version="1.0"?><FictionBook xmlns="http://www.gribuser.ru/xml/fictionbook/2.0" xmlns:l="http://www.w3.org/1999/xlink"><description><title-info><book-title>B</book-title></title-info></description>
<body><title><p>Tuning</p><p>the store</p></title><section><title><p>Values</p></title><p>In 2010<a l:href="#n1" type="note">1</a> it was 10<sup>6</sup> &lt; x.</p><table><tr><th>Name</th><th>Limit</th></tr><tr><td>cache</td><td>a|b</td></tr></table>
<p><code>def a():</code></p><p><code>    return 1</code></p><subtitle>* * *</subtitle><section><title><p>Deeper</p></title><p>Use <code>cache</code>.</p><poem><stanza><v>One</v><v>Two</v></stanza></poem></section></section></body>
<body name="notes"><section id="n1"><title><p>1</p></title><p>By hand.</p></section></body><binary id="x">AAAA</binary></FictionBook>""")
        self.assertEqual(convert.convert(self.tmp / "a.fb2")[0], "# Tuning the store\n\n## Values\n\nIn 2010[^n1] it was 10^6 < x.\n\n| Name | Limit |\n| cache | a\\|b |\n\n```\ndef a():\n    return 1\n```\n\n### Deeper\n\nUse `cache`.\n\nOne\n\nTwo\n\n[^n1]: By hand.")
        write_text(self.tmp / "a.fb2", "<FictionBook><body><p>open")
        with self.assertRaisesRegex(convert.Unreadable, "damaged XML"):
            convert.convert(self.tmp / "a.fb2")

    @unittest.skipUnless(shutil.which("pandoc"), "needs pandoc")
    def test_what_pandoc_adds_or_misses(self):
        write_text(self.tmp / "a.mediawiki", "== Tuning ==\nText.\n")
        self.assertEqual(convert.convert(self.tmp / "a.mediawiki")[0].strip(), "## Tuning\n\nText.")
        write_text(self.tmp / "a.textile", "h1. Tuning\n\nbc(python). def a():\n    return 1\n\nEnd.\n")
        self.assertIn("def a():\n        return 1\n", convert.convert(self.tmp / "a.textile")[0])


class PageEdges(unittest.TestCase):
    def test_a_sign_of_a_comment_at_the_edge_of_a_page_is_no_page_number(self):
        """One line with nothing but a # lost a whole book (TRDD-AG1JTAC6)."""
        words = "vacuum index lock plan cache page table query".split()
        pages = [f"#\nThe {w} comes first here.\nThen something about the {w} itself.\nThe last word on the {w} stands here." for w in words]
        self.assertEqual(convert.drop_running_lines([f"{p}\n{n}" for n, p in enumerate(pages, 1)]), pages)


class Manuals(unittest.TestCase):
    """The manual of Git as its authors write it and as its site shows it (TRDD-5V5GPHSI)."""

    def test_underlined_titles_of_asciidoc_are_no_listings(self):
        text = "git-gc(1)\n=========\n\nNAME\n----\ngit-gc - clean up\n\nOPTIONS\n-------\n\nUse it so:\n\n----\n# a comment\nTitle\n-----\n----\n\nNotes on it\n~~~~~~~~~~~\nText of the line\n\n....\nraw\n....\n"
        self.assertEqual(convert.adoc_headings(text), "# git-gc(1)\n\n## NAME\ngit-gc - clean up\n\n## OPTIONS\n\nUse it so:\n\n```\n# a comment\nTitle\n-----\n```\n\n### Notes on it\nText of the line\n\n```\nraw\n```\n")

    def test_a_menu_of_links_is_left_out_with_its_title(self):
        def menu(words):
            return "<ul>" + "".join(f'<li> <a href="/{n}">{w}</a> </li>' for n, w in enumerate(words)) + "</ul>"
        notes = []
        page = f"<h3>Setup</h3>{menu('git config help bugreport'.split())}<h3>Projects</h3>{menu(['init', 'clone'])}<h3>Basic</h3><p>Before.</p>{menu('add status diff commit'.split())}<h1>git-rebase</h1><p>Reapply commits.</p>"
        self.assertEqual(convert.from_html(page, notes=notes), "### Basic\n\nBefore.\n\n# git-rebase\n\nReapply commits.")
        self.assertEqual(notes, ["menus of links, left out: 3"])
        for kept in (menu("git config help".split()), menu(["Prefer reset over checkout here", "Never rewrite what others have already", "Keep the reflog for a while", "Stash before you pull from others"]),
                     "<ul><li><a>add</a>: puts a file into the index</li><li><a>log</a></li><li><a>mv</a></li><li><a>diff</a></li></ul>"):
            self.assertIn("- ", convert.from_html(kept), kept)


class Endings(ForgeCase):
    """Common endings that the forge did not know, or took for something else (TRDD-AG1JTAC6)."""

    def test_variants_of_office_files_have_the_reader_of_their_kind(self):
        word = {"word/document.xml": f"<w:document {A}><w:body><w:p><w:r><w:t>Vacuum early.</w:t></w:r></w:p></w:body></w:document>"}
        slides = {"ppt/slides/slide1.xml": f"<p:sld {A}>{shape(para('Vacuum early.'))}</p:sld>"}
        for name, parts in (("a.docm", word), ("a.dotx", word), ("a.ppsx", slides), ("a.PPTM", slides)):
            make_zip(self.tmp / name, parts)
            self.assertIn("Vacuum early.", convert.convert(self.tmp / name)[0], name)
        for name, tool in (("a.ods", "LibreOffice"), ("a.pages", "LibreOffice"), ("a.chm", "Calibre"), ("a.azw", "Calibre")):
            (self.tmp / name).write_bytes(b"x\0")
            with mock.patch.object(convert, "office", return_value=None), mock.patch.object(convert, "calibre", return_value=None), self.assertRaisesRegex(convert.Unreadable, tool, msg=name):
                convert.convert(self.tmp / name)

    def test_asciidoc_ends_in_three_ways_and_a_signature_is_none(self):
        for name in ("a.asc", "a.asciidoc", "a.adoc"):
            write_text(self.tmp / name, "== Vacuum\n\nText.")
            self.assertEqual(convert.convert(self.tmp / name)[0], "# Vacuum\n\nText.", name)
        write_text(self.tmp / "a.asc", "-----BEGIN PGP SIGNATURE-----\n\niQEz\n-----END PGP SIGNATURE-----\n")
        with self.assertRaisesRegex(convert.Unreadable, "PGP"):
            convert.convert(self.tmp / "a.asc")

    def test_a_saved_page_and_a_letter_are_read_without_their_names(self):
        page = ("From: <Saved by Blink>\r\nSubject: =?utf-8?Q?Vacuum_=E2=80=93_guide?=\r\nMIME-Version: 1.0\r\nContent-Type: multipart/related; boundary=\"x\"\r\n\r\n--x\r\nContent-Type: text/html\r\nContent-Transfer-Encoding: quoted-printable\r\n\r\n"
                "<meta charset=3D\"utf-8\"><h1>Vacuum</h1><p>Gr=C3=B6=C3=9Fe</p>\r\n--x\r\nContent-Type: image/png\r\n\r\nzz\r\n--x--\r\n")
        (self.tmp / "a.mhtml").write_bytes(page.encode())
        self.assertEqual(convert.convert(self.tmp / "a.mhtml")[0], "# Vacuum \u2013 guide\n\n# Vacuum\n\nGröße")
        (self.tmp / "a.eml").write_bytes("From: ann@example.org\r\nTo: bob@example.org\r\nSubject: Index\r\nContent-Type: text/plain; charset=\"iso-8859-1\"\r\n\r\nLes données\r\n".encode("latin-1"))
        self.assertEqual(convert.convert(self.tmp / "a.eml")[0], "# Index\n\nLes données")
        (self.tmp / "a.eml").write_bytes(b"Subject: x\r\nContent-Type: image/png\r\n\r\nzz")
        with self.assertRaisesRegex(convert.Unreadable, "no text"):
            convert.convert(self.tmp / "a.eml")

    def test_a_packed_fictionbook_is_copied_unpacked_and_is_a_book(self):
        book = "<FictionBook><body><section><p>Words.</p></section></body></FictionBook>"
        make_zip(self.tmp / "war.fb2.zip", {"war.fb2": book})
        sid = sources.add(self.ws, str(self.tmp / "war.fb2.zip"), {}).split()[0]
        self.assertEqual([f.name for f in (self.ws.sources / sid).iterdir()], ["war.fb2"])
        self.assertEqual({r["sid"]: r["kind"] for r in read_jsonl(self.ws.sources_db)}[sid], "book")
        make_zip(self.tmp / "two.fb2.zip", {"a.fb2": book, "b.fb2": book})
        sid = sources.add(self.ws, str(self.tmp / "two.fb2.zip"), {}).split()[0]
        self.assertEqual([f.name for f in (self.ws.sources / sid).iterdir()], ["two.fb2.zip"], "nobody can tell which one is meant, so it stays and is named as a gap")

    def test_a_book_is_a_book_in_every_format(self):
        for name in ("a.mobi", "a.azw3", "a.fb2", "a.epub"):
            (self.tmp / name).write_bytes(b"x")
            sid = sources.add(self.ws, str(self.tmp / name), {}).split()[0]
            row = next(r for r in read_jsonl(self.ws.sources_db) if r["sid"] == sid)
            self.assertEqual((row["kind"], row["reuse"]), ("book", "summarize"), name)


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
        text = "Ask ann@example.org or +1 202 555 0100."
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
            (self.tmp / name).write_bytes(b"\xd0\xcf\x11\xe0\0")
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
        self.assertEqual(sorted(re.findall(r"s\w+/([\w.-]+)", re.search(r"NOT READ: 4 licence files: (.*)", out)[1])), ["COPYING.txt", "LICENSE", "LICENSE-MIT", "licence.md"])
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
