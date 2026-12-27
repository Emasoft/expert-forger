"""Code and tables of a PDF: what is rebuilt from the layout, and what is left alone."""
import html
import re
import shutil
import subprocess
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

import helper  # noqa: F401  (puts scripts/ on the path)

# isort: split
from forgekit import convert, pages

PROSE = "This line of running text goes from one edge of the page to the other one."


def sheet(*runs, number=1):
    """One page as pdftohtml writes it. A run is (top, left, text) or (top, left, text, "code"); a sign is 8 wide in code and 6 in prose."""
    rows = [f'<text top="{r[0]}" left="{r[1]}" width="{len(r[2]) * (8 if len(r) > 3 else 6)}" height="16" font="{int(len(r) > 3)}">{html.escape(r[2])}</text>' for r in runs]
    fonts = '<fontspec id="0" size="14" family="ABCDEF+Times-Roman" color="#000000"/>\n<fontspec id="1" size="14" family="ABCDEF+LiberationMono" color="#000000"/>\n'
    return f'<page number="{number}" position="absolute" top="0" left="0" height="1262" width="892">\n{fonts if number == 1 else ""}' + "\n".join(rows) + "\n</page>\n"


def flat(*runs):
    """The same page as pdftotext writes it: each run on its own line, without the place where it stood."""
    return "\n".join(r[2].strip() for r in runs) + "\n"


def grid(top, step, lefts, rows):
    return [(top + step * i, left, cell) for i, row in enumerate(rows) for left, cell in zip(lefts, row) if cell]


class Layout(unittest.TestCase):
    def layout(self, xml, texts):
        return pages.layout(xml, texts)

    def one(self, *runs, text=None):
        after, blocks, _ = self.layout(sheet(*runs), [text or flat(*runs)])
        return after[0], blocks

    def untouched(self, *runs, text=None):
        text = text or flat(*runs)
        self.assertEqual(self.one(*runs, text=text), (text, []))


PROSE_LINES = [(60 + 20 * i, 90, PROSE) for i in range(8)]


class Raised(unittest.TestCase):
    """10 to the power of 6 came out as 106 (TRDD-AG1JTAC6)."""

    def powers(self, page, *runs):
        """A run is (left, text) or (left, text, "up"); a sign is 6 wide, a raised one 4."""
        made = [pages.Run(100, left, left + len(text) * (4 if up else 6), 108 if up else 116, False, text) for left, text, *up in runs]
        page, count = pages.powers(page, made)
        return page, dict(count), [r.text for r in made]

    def test_a_raised_number_gets_a_sign(self):
        self.assertEqual(self.powers("about 106 rows\n", (0, "about 10"), (48, "6", "up"), (52, " rows")), ("about 10^6 rows\n", {"marked": 1, "missed": 0}, ["about 10", "^6", " rows"]))
        self.assertEqual(self.powers("by 10−3 or 108, no more", (0, "by 10"), (30, "\u22123", "up"), (38, " or 10"), (74, "8", "up"), (78, ", no more"))[0], "by 10^\u22123 or 10^8, no more")
        self.assertEqual(self.powers("by 10−4)", (0, "by 10"), (30, "\u2212", "up"), (34, "4", "up"), (38, ")")), ("by 10^\u22124)", {"marked": 1, "missed": 0}, ["by 10", "^\u2212", "4", ")"]))
        self.assertEqual(self.powers("100002i/d", (0, "10000"), (30, "2", "up"), (34, "i/d", "up"))[0], "10000^2i/d")

    def test_one_on_a_line_of_its_own_goes_back(self):
        page, count, _ = self.powers("80\n\nis about 2\n\n(the 2 is 1.2 x 10\n24\nend\n", (0, "is about 2"), (60, "80", "up"), (68, " (the 2 is 1.2 x 10"), (182, "24", "up"))
        self.assertEqual((page, count), ("is about 2^80\n\n(the 2 is 1.2 x 10^24\nend\n", {"marked": 2, "missed": 0}))

    def test_without_proof_nothing_changes(self):
        for page, runs in (("a 106 and a 106\n", [(0, "a 10"), (24, "6", "up")]),  # one of them is a number of its own
                           ("at\u22121", [(0, "a"), (6, "t", "up"), (10, "\u2212", "up"), (14, "1", "up")]), ("7\nnothing like it\n", [(0, "a 10"), (24, "6", "up")]), ("a 1/2 of it", [(0, "a "), (12, "1", "up"), (16, "/2 of it")]),
                           ("a 31/2 inch", [(0, "a 3"), (18, "1", "up"), (22, "/"), (28, "2 inch")]), ("a 10   6", [(0, "a 10"), (60, "6", "up")]), ("a 10th", [(0, "a 10"), (24, "th", "up")])):
            self.assertEqual(self.powers(page, *runs)[0], page)

    def test_a_table_with_one_is_still_found(self):
        rows = [("Store", "Rows", "Limit"), ("small", "10", "none"), ("large", "10", "none"), ("huge", "10", "none")]
        runs = grid(200, 30, (90, 250, 400), rows)
        xml = sheet(*PROSE_LINES[:3], *runs)
        for top, power in ((230, "3"), (260, "6"), (290, "9")):
            xml = xml.replace(f'<text top="{top}" left="400"', f'<text top="{top}" left="262" width="4" height="8" font="0">{power}</text>\\n<text top="{top}" left="400"')
        text = "\n".join([PROSE] * 3 + ["Store", "Rows", "Limit", "small", "103", "none", "large", "106", "none", "huge", "109", "none"]) + "\n"
        after, blocks, notes = pages.layout(xml, [text])
        self.assertEqual(blocks, ["| Store | Rows | Limit |\n| small | 10^3 | none |\n| large | 10^6 | none |\n| huge | 10^9 | none |"])
        self.assertIn("raised numbers, written with ^: 3", notes)


class Code(Layout):
    LISTING = [(300, 98, "def read(path):", "code"), (318, 130, "for line in open(path):", "code"), (336, 162, "if line:", "code"), (354, 194, "yield line", "code"), (390, 98, "read(1)", "code")]

    def test_a_listing_gets_its_indentation_and_blank_lines_back(self):
        page, blocks = self.one(*PROSE_LINES, *self.LISTING, (440, 90, "After it."))
        self.assertEqual(blocks, ["```\ndef read(path):\n    for line in open(path):\n        if line:\n            yield line\n\nread(1)\n```"])
        self.assertEqual(page.split("\n")[-4:], [PROSE, "\ue0000", "After it.", ""])

    def test_the_gap_between_two_pieces_of_a_line_is_kept(self):
        _, blocks = self.one(*PROSE_LINES, (300, 98, "x = 1", "code"), (300, 178, "# one", "code"), (318, 98, "long = 2", "code"), (318, 178, "# two", "code"))
        self.assertEqual(blocks, ["```\nx = 1     # one\nlong = 2  # two\n```"])

    def test_the_order_of_the_page_text_does_not_matter_but_its_words_do(self):
        runs = [*PROSE_LINES, *self.LISTING]
        mixed = flat(*PROSE_LINES, *self.LISTING[::-1])
        self.assertEqual(len(self.one(*runs, text=mixed)[1]), 1)
        for a, b in (("yield", "yields"), ("for line", "forline"), ("if line:", "if line: and more")):
            page, blocks = self.one(*runs, text=mixed.replace(a, b))
            self.assertIn(b, page)  # that line stays, and so does everything the page says in other words
            self.assertNotIn(b, "".join(blocks))

    def test_code_in_a_sentence_is_no_listing(self):
        self.untouched(*PROSE_LINES, (220, 90, "Call it with"), (220, 165, "read(path)", "code"), (220, 250, "and wait."), (240, 90, "read(other)", "code"), (260, 90, PROSE))

    def test_a_document_in_typewriter_font_has_no_listings(self):
        self.untouched(*[(60 + 20 * i, 90, PROSE, "code") for i in range(20)], (600, 90, "Signed"))

    def test_the_fence_is_longer_than_the_ticks_inside(self):
        _, blocks = self.one(*PROSE_LINES, (300, 98, "```python", "code"), (318, 98, "```", "code"))
        self.assertEqual(blocks, ["````\n```python\n```\n````"])

    def test_a_listing_beside_prose_in_two_columns(self):
        left = [(60 + 20 * i, 90, "a column of prose that fills its whole width") for i in range(20)]
        right = [(60 + 20 * i, 500, "a column of prose that fills its whole width") for i in range(12)]
        code = [(330, 500, "if a:", "code"), (348, 532, "b()", "code"), (366, 500, "c()", "code")]
        page, blocks = self.one(*left, *right, *code)
        self.assertEqual(blocks, ["```\nif a:\n    b()\nc()\n```"])
        self.assertTrue(page.endswith("width\n\ue0000\n"))

    def test_numbers_of_lines_in_another_font_stay_with_them(self):
        _, blocks = self.one(*PROSE_LINES, (300, 82, "1"), (300, 98, "if a:", "code"), (318, 82, "2"), (318, 130, "b()", "code"))
        self.assertEqual(blocks, ["```\n1 if a:\n2     b()\n```"])

    def test_which_fonts_are_fixed(self):
        for name in ("CourierNewPSMT", "NimbusMonL-Regu", "CMTT10", "SFTT1000", "mplus1mn-regular", "SourceCodePro", "Inconsolatazi4-Regular", "Menlo"):
            self.assertTrue(pages.FIXED.search(name), name)
        for name in ("MonotypeCorsiva", "ArialUnicodeMS", "Times-Roman", "CMR10", "Barcode39", "CMMI10"):
            self.assertFalse(pages.FIXED.search(name), name)


class Tables(Layout):
    ROWS = [("Mode", "Reads", "Writes"), ("WAL", "many at once", "one"), ("DELETE", "one | none", "two"), ("OFF", "all", "three")]

    def test_a_table_is_written_as_markdown(self):
        table = grid(300, 24, (90, 250, 420), self.ROWS)
        page, blocks = self.one(*PROSE_LINES, *table, (420, 90, PROSE))
        self.assertEqual(blocks, ["| Mode | Reads | Writes |\n| WAL | many at once | one |\n| DELETE | one \\| none | two |\n| OFF | all | three |"])
        self.assertEqual(page.split("\n")[-4:], [PROSE, "\ue0000", PROSE, ""])

    def test_the_lines_of_a_wrapped_cell_are_joined(self):
        table = [(300, 90, "Code"), (300, 200, "Meaning"), (336, 90, "10"), (336, 200, "The first part of it"), (354, 200, "and the second"), (390, 90, "20"), (390, 200, "Short"), (426, 90, "30"), (426, 200, "Another long text"), (444, 200, "that goes on")]
        _, blocks = self.one(*PROSE_LINES, *table)
        self.assertEqual(blocks[0].split("\n")[1:], ["| 10 | The first part of it and the second |", "| 20 | Short |", "| 30 | Another long text that goes on |"])

    def test_a_name_between_two_rows_does_not_join_them(self):
        rows = grid(300, 20, (90, 200, 300, 400), [("Model", "Size", "First", "Second")] + [("" if n > 5 else f"Old {n}", f"{n}B", f"{n}.1", f"{n}.2") for n in range(1, 8)])
        self.untouched(*PROSE_LINES, *rows, (430, 90, "New"))

    def test_the_caption_stays_outside(self):
        table = [*grid(300, 36, (90, 250), [("Mode", "Reads"), ("WAL", "many at")]), (354, 250, "once"), *grid(390, 36, (90, 250), [("OFF", "all"), ("ON", "none")]), (444, 90, "Table 7")]
        page, blocks = self.one(*PROSE_LINES, *table)
        self.assertNotIn("Table 7", blocks[0])
        self.assertTrue(page.endswith("\ue0000\nTable 7\n"))

    def test_two_columns_of_prose_are_no_table(self):
        said = "the words of a column that runs on and on"
        self.untouched(*grid(60, 20, (90, 480), [(said, said)] * 30))
        self.untouched(*grid(60, 20, (90, 480), [(said, said)] * 5))  # too few lines to see the columns

    def test_a_table_beside_prose_takes_none_of_it(self):
        said = "the words of a column that runs on and on"
        prose = grid(60, 20, (90, 480), [(said, said)] * 14)
        table = grid(360, 20, (90, 200, 280), [(name, f"{n}.5", f"{n}.7", ) for n, name in enumerate(("Model", "Large", "Small", "Tiny"), 10)])
        beside = [(360 + 20 * i, 480, said) for i in range(4)]
        page, blocks = self.one(*prose, *table, *beside)
        self.assertEqual(len(blocks), 1)
        self.assertNotIn("words", blocks[0])
        self.assertEqual(page.count(said), 32)

    def test_lists_contents_index_and_scales_are_no_tables(self):
        self.untouched(*grid(60, 24, (90, 130), [(f"{n}.", "Do the next thing") for n in range(1, 9)]))
        self.untouched(*grid(60, 24, (90, 200), [("[Knuth]", "A book on programs"), ("[Codd]", "A paper on tables"), ("[Gray]", "A book on locks")]))
        self.untouched(*grid(60, 24, (90, 600), [("Name of a section", str(n * 7)) for n in range(1, 9)]))
        self.untouched(*grid(60, 24, (90, 130, 600), [(f"{n}.1", "Name of a section", str(n * 7)) for n in range(1, 9)]))
        self.untouched(*grid(60, 24, (90, 500), [("Name of a section . . . . . . .", str(n * 7)) for n in range(1, 9)]))
        self.untouched(*grid(60, 24, (90, 300), [(f"append, {n}", f"lambda, {n + 60}") for n in range(1, 9)]))
        self.untouched(*grid(60, 24, (90, 300), [(str(n), str(n * 10)) for n in range(1, 9)]))

    def test_a_cell_over_two_columns_ends_the_table(self):
        _, blocks = self.one(*PROSE_LINES, (276, 260, "Numbers of both of the two kinds here"), *grid(300, 24, (90, 250, 420), self.ROWS))
        self.assertTrue(blocks[0].startswith("| Mode |"))


class Trouble(Layout):
    def test_without_the_tool_or_when_it_fails_the_pages_come_back_with_a_note(self):
        with mock.patch.object(pages.shutil, "which", return_value=None):
            self.assertEqual(pages.layout(pages.drawn("a.pdf"), ["x"]), (["x"], [], ["code and tables are plain lines: pdftohtml is missing"]))
        done = subprocess.CompletedProcess([], 1, "", "it broke")
        with mock.patch.object(pages.shutil, "which", return_value="/bin/pdftohtml"), mock.patch.object(pages.subprocess, "run", return_value=done):
            self.assertEqual(pages.layout(pages.drawn("a.pdf"), ["x"]), (["x"], [], ["code and tables are plain lines: pdftohtml could not read the file"]))
        with mock.patch.object(pages, "rebuild", side_effect=ValueError("odd")):
            self.assertEqual(self.layout("<page", ["x"]), (["x"], [], ["code and tables are plain lines: ValueError: odd"]))

    def test_odd_input_changes_nothing(self):
        for xml in ("", "<page", '<page number="1" position="absolute" top="0" left="0" height="0" width="0">\n<text top="1" left="1" width="0" height="0" font="9">x</text>', sheet((10, 900, "outside"), (10, -50, "too"))):
            self.assertEqual(self.layout(xml, ["x\n", "y\n", ""])[:2], (["x\n", "y\n", ""], []), xml)

    def test_a_page_that_holds_the_mark_is_left_alone(self):
        text = "\ue0005\n" + flat(*PROSE_LINES, *Code.LISTING)
        after, blocks, notes = self.layout(sheet(*PROSE_LINES, *Code.LISTING), [text])
        self.assertEqual((after, blocks, len(notes)), ([text], [], 1))

    def test_a_line_in_two_pieces_above_short_lines_is_nothing(self):
        runs = [(60, 90, "Name"), (60, 400, "Date"), *[(60 + 24 * i, 90, "Other") for i in range(1, 5)]]
        self.assertEqual(self.layout(sheet(*runs), [flat(*runs)]), ([flat(*runs)], [], []))

    def test_one_page_that_fails_does_not_cost_the_others(self):
        runs, arranged = [*PROSE_LINES, *Code.LISTING], pages.arranged

        def fails(page, *rest):
            if "bad" in page:
                raise ValueError("odd page")
            return arranged(page, *rest)

        with mock.patch.object(pages, "arranged", fails):
            after, blocks, notes = self.layout(sheet(*runs) + sheet(*runs, number=2), ["bad\n", flat(*runs)])
        self.assertEqual((after[0], len(blocks)), ("bad\n", 1))
        self.assertIn("on page 1 (ValueError: odd page)", notes[-1])

    def test_blocks_are_numbered_over_all_pages(self):
        runs = [*PROSE_LINES, *Code.LISTING]
        after, blocks, notes = self.layout(sheet(*runs) + sheet(*runs, number=2), [flat(*runs)] * 2)
        self.assertEqual([re.findall("\ue000(\\d+)", p) for p in after], [["0"], ["1"]])
        self.assertEqual(len(blocks), 2)
        self.assertEqual(notes, ["2 listings rebuilt from the layout"])


def small_pdf(lines):
    """A PDF of one page. Each line is (font, x, y, text); F1 is Times, F2 is Courier."""
    stream = "\n".join(f"BT /{font} 10 Tf {x} {y} Td ({text}) Tj ET" for font, x, y, text in lines).encode()
    parts = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
             b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >>",
             b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream),
             b"<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>", b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>"]
    out, places = b"%PDF-1.4\n", []
    for n, part in enumerate(parts, 1):
        places.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (n, part)
    table = b"".join(b"%010d 00000 n \n" % at for at in places)
    return out + b"xref\n0 7\n0000000000 65535 f \n" + table + b"trailer << /Size 7 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % len(out)


@unittest.skipUnless(shutil.which("pdftohtml") and shutil.which("pdftotext"), "needs poppler")
class Real(unittest.TestCase):
    def test_a_real_pdf(self):
        lines = [("F1", 72, 720 - 13 * i, PROSE) for i in range(5)]
        lines += [("F2", 72 + 6 * by, 620 - 12 * i, text) for i, (by, text) in enumerate([(0, "for x in y:"), (4, "if x:"), (8, "go = 1")])]
        lines += [("F1", x, 540 - 16 * i, text) for i, row in enumerate([("Mode", "Reads"), ("WAL", "many at once"), ("OFF", "all of them")]) for x, text in zip((72, 200), row)]
        with TemporaryDirectory() as folder:
            path = Path(folder) / "a.pdf"
            path.write_bytes(small_pdf(lines))
            text = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True, encoding="utf-8").stdout.split("\f")
            after, blocks, _ = pages.layout(pages.drawn(path), text)
            whole = convert.convert(path)[0]
        self.assertIn("```\nfor x in y:\n    if x:\n        go = 1\n```", blocks)
        self.assertIn("| Mode | Reads |\n| WAL | many at once |\n| OFF | all of them |", blocks)
        self.assertIn(f"{PROSE}\n\n```\nfor x in y:\n    if x:\n        go = 1\n```\n\n| Mode | Reads |\n", re.sub(r"\n{3,}", "\n\n", whole), "the whole reader puts them back where they stood")
        rest = re.sub("\ue000\\d+", "", after[0]) + re.sub(r"```|---|\|", " ", " ".join(blocks))
        self.assertEqual(Counter(rest.split()), Counter(text[0].split()))


if __name__ == "__main__":
    unittest.main()
