"""RTF for pandoc: which bytes come out, and that nothing else moves."""
import unittest

import helper  # noqa: F401  (puts scripts/ on the path)

# isort: split
from forgekit import rtf


def doc(body, head=b"\\ansi"):
    return b"{\\rtf1" + head + b" " + body + b"}"


FONTS = (rb"\deff0{\fonttbl{\f0\fcharset0 Arial;}{\f1\fcharset238 Arial CE;}{\f2\fcharset204{\*\falt X}Cyr;}{\f3\fnil\fcharset128 MS;}"
         rb"{\f4\fcharset2 Symbol;}{\f5\fcharset0\cpg1251 A;}{\f6 Plain;}}")


class Case(unittest.TestCase):
    def turns(self, body, expected, head=b"\\ansi"):
        self.assertEqual(rtf.unicode_rtf(doc(body, head)), doc(expected, head))

    def stays(self, data):
        self.assertEqual(rtf.unicode_rtf(data), data)

    def said(self, body, head=b"\\ansi\\ansicpg1252"):
        """The signs that the body after the font table comes out as."""
        out = rtf.unicode_rtf(doc(FONTS + body, head))
        self.assertTrue(out.startswith(doc(b"", head)[:-1]))
        return out[out.index(b"Plain;}}") + 8:-1]


class CodePages(Case):
    def test_the_code_page_of_the_file_or_else_western(self):
        self.turns(rb"\'e8 x", rb"\u269? x", rb"\ansi\ansicpg1250")
        self.turns(rb"\'e8", rb"\u232?")
        self.turns(rb"\'8e", rb"\u233?", rb"\mac")
        self.turns(rb"\'82", rb"\u233?", rb"\pc")
        self.turns(rb"\'9e", rb"\u215?", rb"\pca")

    def test_the_code_page_of_the_font_comes_first(self):
        self.assertEqual(self.said(rb"\f1\'e8 \f2\'e8 \f0\'e8 \f5\'e8 \f6\'e8", rb"\ansi\ansicpg1253"), rb"\f1\u269? \f2\u1080? \f0\u232? \f5\u1080? \f6\u952?")

    def test_a_font_lasts_to_the_end_of_its_group_and_plain_goes_back(self):
        self.assertEqual(self.said(rb"{\f1\'e8}\'e8 \f2\'e8\plain\'e8"), rb"{\f1\u269?}\u232? \f2\u1080?\plain\u232?")

    def test_without_a_font_of_its_own_a_sign_takes_the_default_font(self):
        # \deff0 names a western font where the file says Greek
        self.assertEqual(self.said(rb"\'e8 \f1\plain\'e8", rb"\ansi\ansicpg1253"), rb"\u232? \f1\plain\u232?")

    def test_a_raw_byte_is_read_like_an_escaped_one(self):
        self.assertEqual(self.said(b"\\f1 a\xe8\xe8b"), rb"\f1 a\u269?\u269?b")

    def test_raw_utf_8_stays_whatever_the_file_names(self):
        self.stays(doc("ač 😀".encode(), rb"\ansi\ansicpg1252"))
        self.turns("č".encode() + rb"\'e9", "č".encode() + rb"\u233?")

    def test_utf_8_and_signs_above_ffff(self):
        self.turns(rb"\'c4\'8d \'f0\'9f\'98\'80", rb"\u269? \u-10179?\u-8704?", rb"\ansi\ansicpg65001")

    def test_a_font_name_is_read_with_the_code_page_of_that_font(self):
        self.turns(rb"{\fonttbl{\f3\fcharset128 \'82l\'82r;}}", rb"{\fonttbl{\f3\fcharset128 \u-211?\u-205?;}}")


class Fonts(Case):
    def test_an_eastern_font_of_one_width_is_no_code_font(self):
        self.turns(rb"{\fonttbl{\f3\fmodern\fprq1\fcharset128 M;}{\f4\fmodern\fcharset0 C;}}", rb"{\fonttbl{\f3\fnil \fprq1\fcharset128 M;}{\f4\fmodern\fcharset0 C;}}")


class DoubleBytes(Case):
    def test_two_bytes_make_one_sign(self):
        self.assertEqual(self.said(rb"\f3\'82\'b1\'82\'f1 \'b1"), rb"\f3\u12371?\u12435? \u-143?")

    def test_the_second_byte_may_be_ascii_escaped_or_after_a_line_break(self):
        self.assertEqual(self.said(b"\\f3\\'83e\\'83\\\\x\\'82\r\n\\'b1"), rb"\f3\u12486?\u12477?x\u12371?")

    def test_a_double_byte_run_may_name_its_font_as_the_associated_one(self):
        self.assertEqual(self.said(rb"\loch\af0\dbch\af3\f0\'82\'b1 \loch\f0\'e9"), rb"\loch\af0\dbch\af3\f0\u12371? \loch\f0\u233?")

    def test_a_lead_byte_without_a_second_one_stays(self):
        for body in (rb"\f3\'82", rb"\f3\'82 x", rb"\f3\'82{\'b1}", rb"\f3\'85\'fd"):
            out = self.said(body)
            self.assertIn(body[:7], out, body)


class Untouched(Case):
    def test_without_a_sign_above_ascii_every_byte_stays(self):
        self.stays(doc(FONTS + rb"\f1 a\'20b\'7b\par{\*\x y}\u269?" + b"\r\n"))

    def test_symbol_fonts_unknown_bytes_and_unknown_code_pages_stay(self):
        self.stays(doc(FONTS + rb"\f4\'b7"))
        self.stays(doc(rb"\'81"))
        self.stays(doc(rb"\'e8", rb"\ansi\ansicpg999"))

    def test_what_is_not_rtf_or_cannot_be_followed_stays(self):
        for data in (b"", b"plain \\'e8", b"{\\rtf1 {\\pict\\bin99 ab}\\'e8}", b"{\\rtf1\\uc999999999 \\'e8}"):
            self.stays(data)


class Unicode(Case):
    def test_the_stand_ins_of_a_unicode_sign_are_not_decoded(self):
        self.turns(rb"\u269\'e8 \'e8", rb"\u269\'e8 \u232?")
        self.turns(b"\\u269\xe8 x", rb"\u269? x")
        self.turns(rb"\uc2\u24180\'94\'4e\'e8", rb"\uc2\u24180\'94\'4e\uc1\u232?\uc2 ")
        self.turns(rb"{\uc0\u269 }\'e8", rb"{\uc0\u269 }\u232?")

    def test_the_count_is_said_again_after_pard(self):
        self.turns(rb"\uc2\pard\u269??", rb"\uc2\pard\uc2\u269??")
        self.stays(doc(rb"\pard\uc2\u269??"))


class OtherLosses(Case):
    def test_binary_data_is_stepped_over_and_left_alone(self):
        self.turns(b"{\\pict\\bin3 }\xff{}\\'e8", b"{\\pict\\bin3 }\xff{}\\u232?")

    def test_cells_without_a_row_become_tabs(self):
        self.turns(rb"a\cell b\cell", rb"a\tab b\tab")
        self.stays(doc(rb"\trowd\cellx9 \intbl a\cell\row"))
        self.stays(doc(rb"\intbl a\cell"))

    def test_a_file_that_ends_inside_a_group_is_closed(self):
        self.assertEqual(rtf.unicode_rtf(rb"{\rtf1 {\b a"), rb"{\rtf1 {\b a}}")

    def test_a_document_inside_a_document_loses_its_own_header(self):
        self.turns(rb"{\rtf1\ansi a}", rb"{\ansi a}")

    def test_a_field_of_a_mail_from_html_keeps_its_text(self):
        field = rb"\htmlrtf {\field{\*\fldinst{HYPERLINK x}}{\fldrslt\htmlrtf0 text\htmlrtf }%s}\htmlrtf0 "
        self.turns(field % rb"\htmlrtf0 \htmlrtf ", field % b"", rb"\ansi\fromhtml1")
        self.stays(doc(field % rb"\htmlrtf0 \htmlrtf "))


if __name__ == "__main__":
    unittest.main()
