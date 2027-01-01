"""Turn one file into Markdown-like text. Pages of a PDF are separated by a form feed. Nothing is executed."""
import codecs
import datetime
import difflib
import email.policy
import hashlib
import html
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse
import zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree
from xml.parsers import expat

from . import pages as pages_of_pdf
from . import rtf
from .core import write_text
from .pages import drawn, layout, put_back
from .rtf import unicode_rtf

ASCIIDOC = {".adoc", ".asciidoc", ".asc"}
TEXT = {".md", ".mdx", ".markdown", ".rmd", ".qmd", ".txt", ".rst", ".org", ".tex", ""} | ASCIIDOC
CODE = {".py": "python", ".sh": "bash", ".bash": "bash", ".zsh": "bash", ".js": "javascript", ".mjs": "javascript", ".ts": "typescript",
        ".tsx": "tsx", ".jsx": "jsx", ".swift": "swift", ".kt": "kotlin", ".java": "java", ".go": "go", ".rs": "rust", ".c": "c",
        ".h": "c", ".cpp": "cpp", ".cs": "csharp", ".rb": "ruby", ".php": "php", ".sql": "sql", ".r": "r", ".lua": "lua",
        ".yaml": "yaml", ".yml": "yaml", ".toml": "toml", ".json": "json", ".xml": "xml", ".css": "css", ".ini": "ini",
        ".cfg": "ini", ".csv": "csv", ".tsv": "tsv", ".tf": "hcl", ".graphql": "graphql", ".proto": "proto", ".ps1": "powershell"}
PANDOC = {".odt": "odt", ".rtf": "rtf", ".textile": "textile", ".mediawiki": "mediawiki"}
HTML = {".html", ".htm", ".xhtml"}
OFFICE = {end: kind for kind, ends in (("docx", ".docx .docm .dotx .dotm"), ("pptx", ".pptx .pptm .ppsx .ppsm .potx .potm"), ("xlsx", ".xlsx .xlsm .xltx .xltm")) for end in ends.split()}
# What another program turns them into. Not .key: Keynote shares it with private keys. Not .dot: it is a graph more often than a template of Word.
OLD_OFFICE = {".doc": "docx", ".ppt": "pptx", ".pps": "pptx", ".xls": "xlsx", ".odp": "pptx", ".ods": "xlsx", ".pages": "docx", ".numbers": "xlsx", ".wps": "docx", ".wpd": "docx"}
EBOOKS = {".mobi", ".azw3", ".azw", ".prc", ".chm", ".lit"}  # Calibre turns them into epub
MAILS = {".mht", ".mhtml", ".eml"}  # a saved page, or a letter
DOCUMENTS = TEXT - {""} | HTML | MAILS | set(PANDOC) | set(OFFICE) | set(OLD_OFFICE) | EBOOKS | {".pdf", ".epub", ".fb2", ".ipynb", ".srt", ".vtt"}  # what people write to be read
READABLE = DOCUMENTS | TEXT | set(CODE)
SHIPPED_TEXT = TEXT - {""} | HTML | set(CODE) | {".jsonl", ".ipynb", ".srt", ".vtt", ".svg", ".cjs", ".mts", ".conf", ".env"}  # in a plugin these are text, whatever bytes they hold
SEARCHED = 20_000_000  # bytes of one file in a plugin; the patterns for secrets took 0.2 seconds for a million
UNPRINTED = bytes({*range(9), *range(14, 27), *range(28, 32)})
MAX_UNZIPPED = 300 * 1024 * 1024
MAX_TEXT = 50 * 1024 * 1024  # a text file; 40 MB of prose took 10 seconds
SCANNED_BELOW = 40  # characters on a page; less than one line of print
OCR_TRIES = 3  # pages in a row that fail before the rest of a file is left: each can wait for minutes
PARALLEL = min(4, os.cpu_count() or 1)  # pages that OCR reads at once
TOOLS = ("pdftotext", "pdftoppm", "tesseract", "pdfimages", "pdftohtml", "pdfdetach", "pandoc", "textutil")  # what convert() runs when it is there


class Unreadable(Exception):
    """The file holds knowledge this machine cannot read. It is reported as a gap."""


class Passing(str):
    """A note about something that the next run may do better: a result with such a note is not kept."""


def installed(names, app):
    """The program of one of these names on the PATH, else the one inside its macOS application, else None."""
    return next(filter(None, map(shutil.which, names)), None) or (app if os.path.isfile(app) else None)


def office():
    return installed(("soffice", "libreoffice"), "/Applications/LibreOffice.app/Contents/MacOS/soffice")


def calibre():
    return installed(("ebook-convert",), "/Applications/calibre.app/Contents/MacOS/ebook-convert")


def fingerprint(path, lang, ocr):
    """What decides what convert() returns: the file and its name, this module, the tools that are here and the language."""
    path = Path(path)
    said = "\0".join([path.name, lang, str(ocr), *filter(shutil.which, TOOLS), str(office()), str(calibre())])
    digest = hashlib.sha256(said.encode("utf-8", "surrogateescape"))
    for part in (Path(__file__), Path(rtf.__file__), Path(pages_of_pdf.__file__), path):
        digest.update(part.read_bytes())
    return digest.hexdigest()[:32]


class Markdown(HTMLParser):
    """HTML to Markdown: keeps headings, lists, tables, code, notes and link text; drops scripts, styles and navigation."""
    DROP = {"script", "style", "nav", "footer", "noscript", "svg", "button", "select", "template", "head", "aside"}  # of the asides, only those of the kind BESIDE
    BLOCK = {"p", "div", "section", "article", "main", "blockquote", "dl", "dt", "dd", "figure", "header", "form", "aside", "caption"}
    BESIDE = re.compile(r"(?i)sidebar|navigation|\btoc\b|\bmenu\b|related|\bshare\b|cookie|\bads?\b|breadcrumb")  # an aside of this kind is no part of the text

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = [[]]  # the last list collects what stands inside a table cell or a code block
        self.dropped, self.pre, self.lists, self.tables, self.marked, self.raised, self.title = [], [], [], [], False, False, False
        self.links, self.linked, self.begun, self.menus = 0, 0, [], 0

    def say(self, text):
        self.out[-1].append(text)
        self.marked = False

    def block(self):
        """Start a paragraph; in a list, a line that still belongs to the item."""
        if self.title:  # a title is one line, whatever stands in it
            self.say(" ")
        elif not self.marked:
            self.say("\n" + "  " * len(self.lists) if self.lists else "\n\n")

    def end_list(self):
        """Take a menu out again, with its title: a list of nothing but links of a few words. What it leads to is not here. Beside one, two links are one too."""
        at, place, items, linked = self.begun.pop()
        whole = "".join(self.out[at][place:]) if at == len(self.out) - 1 else ""
        said = re.sub(r"(?m)^\s*(?:-|\d+\.) ", "", whole)
        if items > (1 if self.menus else 3) and said.strip() and len("".join(said.split())) == self.linked - linked and len(said.split()) < 4 * items:
            del self.out[at][place:]
            self.menus += 1
            before = re.search(r"\n#{1,6} [^\n]*\s*$", "\n" + "".join(self.out[at]))
            if before:
                self.out[at][:] = [("\n" + "".join(self.out[at]))[1:before.start() + 1]]

    def end_pre(self):
        self.pre.pop()
        code = "".join(self.out.pop()).strip("\n")
        lang, code = re.match(r"(?:\0(\w+)\0)?(.*)", code, re.S).groups()
        fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", code)), default=0))
        self.say(f"\n\n{fence}{lang or ''}\n{code}\n{fence}\n\n")

    def end_cell(self):
        table = self.tables[-1]
        if table["open"]:
            while len(self.pre) > table["pre"]:
                self.end_pre()
            table["row"].append("".join(self.out.pop()).strip())
            self.lists, table["open"] = table["lists"], False

    def end_row(self):
        self.end_cell()
        cells, self.tables[-1]["row"] = self.tables[-1]["row"], []
        flat = [" ".join(re.sub(r"(?m)^[ \t]+", "", c).split()) for c in cells]
        if any(re.search(r"(?m)^\s*(?:#{1,6} |```|\|)", c) for c in cells) or max(map(len, flat), default=0) > 1000:  # a table that only places parts of the page
            self.say("\n\n" + "\n\n".join(c for c in cells if c) + "\n\n")
        elif any(flat):
            self.say("\n| " + " | ".join(c.replace("|", "\\|") for c in flat) + " |")

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.dropped = []  # </head> may be left out
        given = {k: v or "" for k, v in attrs}
        if tag in ("ul", "ol", "li", "table", "pre", "td", "th") and not self.dropped:
            self.title = False  # more than a title, whatever stands around it
        beside = tag != "aside" or self.BESIDE.search(" ".join(given.get(k, "") for k in ("class", "id", "role")))
        if tag in self.DROP and beside:
            self.dropped.append(tag)
        elif self.dropped:
            if tag == "aside":
                self.dropped.append(tag)
        elif re.fullmatch(r"h[1-6]", tag):
            self.say("\n\n" + "#" * int(tag[1]) + " ")
            self.title = "unclosed" not in given
        elif tag == "pre":
            self.pre.append(tag)
            self.out.append([])
        elif tag == "code":
            lang = re.search(r"\blang(?:uage)?-(\w+)", given.get("class", ""))
            if not self.pre:
                self.say("`")
            elif lang and not "".join(self.out[-1]).strip():
                self.out[-1][:] = [f"\0{lang.group(1)}\0"]
        elif self.pre:
            if tag == "br" or tag in self.BLOCK | {"li", "tr"} and not "".join(self.out[-1]).endswith(("\n", "\0")) and self.out[-1]:
                self.say("\n")
        elif tag == "a":
            self.links += 1
        elif tag in ("ul", "ol"):
            self.begun.append([len(self.out) - 1, len(self.out[-1]), 0, self.linked])
            self.block()
            start = given.get("start", "")
            self.lists = [*self.lists, (int(start) if start.isdigit() else 1) if tag == "ol" else 0]
        elif tag == "li":
            if self.begun:
                self.begun[-1][2] += 1
            number = self.lists[-1] if self.lists else 0
            self.say("\n" + "  " * (len(self.lists) - 1) + (f"{number}. " if number else "- "))
            self.marked = True
            if number:
                self.lists = [*self.lists[:-1], number + 1]
        elif tag == "table":
            self.block()
            self.tables.append({"row": [], "open": False})
        elif tag == "tr" and self.tables:
            self.end_row()  # </td> and </tr> may be left out
        elif tag in ("td", "th") and self.tables:
            self.end_cell()
            self.tables[-1].update(open=True, pre=len(self.pre), lists=self.lists)
            self.out.append([])
            self.lists = []
        elif tag == "br":
            self.say(" " if self.title else "\n" + "  " * len(self.lists))
        elif tag == "sup":
            self.raised = True
        elif tag == "img" and len(given.get("alt", "").split()) > 2:
            self.say(f"[image: {' '.join(given['alt'].split())}]")
        elif tag == "img" and re.fullmatch(r"[^\W\d_]", given.get("alt", "").strip()) and re.search(r"(?:\A|\n) *\Z", "".join(self.out[-1][-3:])):
            self.say(given["alt"].strip())  # the large first letter of a chapter, drawn as a picture
        elif tag in self.BLOCK:
            self.block()

    def handle_endtag(self, tag):
        heading = re.fullmatch(r"h[1-6]", tag)
        self.title = self.title and not heading  # also where the end of the title stands in something else
        if tag in self.dropped:
            del self.dropped[len(self.dropped) - 1 - self.dropped[::-1].index(tag):]
        elif self.dropped or tag in self.DROP - {"aside"}:
            return
        elif tag == "pre" and self.pre:
            self.end_pre()
        elif tag == "code" and not self.pre:
            self.say("`")
        elif self.pre:
            if heading:
                self.say("\n")
        elif tag == "a":
            self.links = max(0, self.links - 1)
        elif tag in ("ul", "ol") and self.lists:
            self.lists = self.lists[:-1]
            if self.begun:
                self.end_list()
            self.block()
        elif tag == "table" and self.tables:
            self.end_row()
            self.tables.pop()
            self.block()
        elif heading:
            self.say("\n\n")
        elif tag in self.BLOCK:
            self.block()

    def handle_data(self, data):
        if not self.dropped:
            text = data if self.pre else re.sub(r"\s+", " ", data)
            if self.raised and re.match(r"\s*[\d+\u2212-]", text):
                self.out[-1].append("^")  # 10 to the power of 6 is not 106
            self.raised = False
            self.linked += len("".join(text.split())) * bool(self.links)
            self.out[-1].append(text)
            self.marked = self.marked and not text.strip()

    def handle_comment(self, data):
        # Kept as a comment so that the security gate sees hidden text before it is removed.
        if not self.dropped:
            self.out[-1].append(f"<!--{data}-->")

    def text(self):
        while self.pre and not self.tables:
            self.end_pre()
        while self.tables:
            self.end_row()
            self.tables.pop()
        while self.pre:
            self.end_pre()
        return "".join(self.out[0])


def mark_unclosed(text):
    """Give each heading that is not closed before the next one an attribute that says so: what follows it is not its title."""
    marks, out, at = list(re.finditer(r"(?i)<(/?)h[1-6]\b", text)), [], 0
    for m, after in zip(marks, [*marks[1:], None]):
        if not m.group(1) and not (after and after.group(1)):
            out.append(text[at:m.end()] + " unclosed")
            at = m.end()
    return "".join(out) + text[at:]


PARAGRAPH = re.compile(r"(?is)<(p|div)\b[^<>]*>((?:(?!</?(?:p|div|pre|table|[uod]l|h[1-6])\b).)*)</\1>")  # with no other block in it


def typed(m):
    """A paragraph that is nothing but lines in typewriter letters is a listing. As a paragraph it would lose the spaces before its lines."""
    text = m[2]
    if not re.search(r"(?i)<br\b", text) or html.unescape(re.sub(r"(?is)<(tt|code|kbd|samp)\b[^<>]*>.*?</\1>|<[^<>]*>", "", text)).strip():
        return m[0]
    text = re.sub(r"(?i)(<br\b[^<>]*>)[ \t]*\r?\n[ \t]*", r"\1", text)
    text = re.sub(r"\u00a0|&nbsp;|&#160;|[ \t]*[\r\n]+[ \t]*", " ", text)
    return f"<pre>{text}</pre>"


def from_html(text, drop=Markdown.DROP, notes=None):
    text = mark_unclosed(re.sub(r"(?i)</(script|style)\s[^<>]*>", r"</\1>", text))  # Python 3.9 takes `</script language>` for script, and the page with it
    if re.search(r"(?i)<(?:tt|code|kbd|samp)\b", text) and re.search(r"(?i)<br\b", text):
        text = PARAGRAPH.sub(typed, text)
    while True:
        parser = Markdown()
        parser.DROP = drop
        parser.feed(text)
        parser.close()
        out = parser.text()
        # What was never closed swallowed the rest of the page, so it is read this time. The same for a page that is hardly more than what was dropped.
        open_ones = set(parser.dropped) & drop - {"script", "style"}
        if not open_ones and len(out.strip()) <= 200 and len(text) >= 2000:
            open_ones = drop - {"script", "style"}
        if not open_ones:
            if parser.menus and notes is not None:
                notes.append(f"menus of links, left out: {parser.menus}")
            return re.sub(r"\n{3,}", "\n\n", re.sub(r"(?<![ \t])[ \t]+\n", "\n", out)).strip()  # from the start of a run only, or a long one is searched from each of its signs
        drop = drop - open_ones


def open_zip(path):
    try:
        with open(path, "rb") as f:
            if f.read(8) == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":  # an encrypted Office file is no zip archive, and neither is one from before 2007
                raise Unreadable("protected by a password, or an old Office file under a new ending; save it again without a password in the new format")
        z = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as e:
        raise Unreadable(f"damaged archive: {e}") from e
    if sum(i.file_size for i in z.infolist()) > MAX_UNZIPPED:
        z.close()
        raise Unreadable("archive expands to more than 300 MB")
    return z


def refuse_entities(data):
    """Ask the parser, which knows the encoding: a search for the bytes finds no declaration in UTF-16."""
    def declared(*_):
        raise Unreadable("XML with entity declarations refused")

    def started(*_):
        raise StopIteration  # every declaration stands before the first element

    parser = expat.ParserCreate()
    parser.EntityDeclHandler, parser.StartElementHandler = declared, started
    try:
        parser.Parse(data, True)
    except StopIteration:
        pass

def xml_root(data):
    """Office and epub index files need no entity declarations; refusing them stops entity-expansion attacks."""
    try:
        refuse_entities(data)
        return ElementTree.fromstring(data)
    except (ElementTree.ParseError, expat.ExpatError) as e:
        raise Unreadable(f"damaged XML: {e}") from e


def local(tag):
    return tag.rsplit("}", 1)[-1]


# Ways to scramble embedded fonts. Every other entry in encryption.xml is copy protection.
FONT_ONLY = {"http://www.idpf.org/2008/embedding", "http://ns.adobe.com/pdf/enc#RC"}


def contents_of(node, depth=1):
    """(address, depth, title) of each entry in the table of contents of a book."""
    for e in node:
        if local(e.tag) == "navMap":
            yield from contents_of(e, depth)
        elif local(e.tag) == "navPoint":
            name = " ".join((getattr(child(e, "navLabel", "text"), "text", None) or "").split())
            if name:
                yield value(child(e, "content"), "src"), depth, name
            yield from contents_of(e, depth + 1)


def titled(text, entries):
    """A chapter with the titles that the table of contents names for it: (place in it, depth, title). Books in the old format of the Kindle only show them in larger letters."""
    def bare(words):
        return re.sub(r"[\W_]+", "", html.unescape(re.sub(r"<[^<>]*>", "", words))).casefold()

    if re.search(r"(?i)<h[1-6]\b", text):
        return text
    body = re.search(r"(?i)<body\b[^<>]*>", text)
    places = []
    for place, depth, name in entries:
        at = re.search(rf"<[^<>]*\s(?:id|name)=[\"']{re.escape(place)}[\"'][^<>]*>", text) if place else None
        start = at.start() if at else body.end() if body else 0
        around = re.search(r"(?i)<(?:p|div)\b[^<>]*>(?:\s|<(?!/?(?:p|div)\b)[^<>]*>)*\Z", text[max(0, start - 1000):start]) if at else None
        if at or not place:
            places.append((start - len(around[0]) if around else start, depth, name))
    out, done = [], 0
    for start, depth, name in sorted(places, key=lambda p: p[0]):  # entries for one place stay in their order
        left, found = bare(name), []
        for m in PARAGRAPH.finditer(text, max(start, done)):
            said = bare(m[2])
            if said:
                found.append(m)
                left = left[len(said):] if left.startswith(said) else None
                if not left:
                    break
        if found:  # a title over several lines is one; where the text does not say it, it goes before the text
            whole = left == ""
            out += [text[done:found[0].start()], f"<h{min(depth, 6)}>{html.escape(name)}</h{min(depth, 6)}>"]
            done = found[-1].end() if whole else found[0].start()
    return "".join(out) + text[done:]


def from_epub(path):
    """(text, notes). Chapters in reading order (the spine), not in file-name order, and each once. What cannot be read is named."""
    with open_zip(path) as z:
        def loose(name):
            return unicodedata.normalize("NFC", name).casefold()

        names = {**{loose(n): n for n in z.namelist()}, **{n: n for n in z.namelist()}}

        def entry(base, href):
            """The file that an address in the book means, or None. It is relative and may be percent-encoded; some books mix up upper and lower case."""
            for name in (href, urllib.parse.unquote(href)):
                full = posixpath.normpath(posixpath.join(base, name.split("#")[0])).lstrip("/")
                if full in names or loose(full) in names:
                    return names.get(full) or names[loose(full)]
            return None

        if "META-INF/container.xml" not in names:
            raise Unreadable("no epub container")
        opf = next((e.get("full-path") for e in xml_root(z.read("META-INF/container.xml")).iter() if local(e.tag) == "rootfile"), None)
        index = entry("", opf) if opf else None
        if not index:
            raise Unreadable("epub index missing")
        locked = set()
        if "META-INF/encryption.xml" in names:
            for data in (e for e in xml_root(z.read("META-INF/encryption.xml")).iter() if local(e.tag) == "EncryptedData"):
                parts = {local(e.tag): e for e in data.iter()}
                if "CipherReference" in parts and ("EncryptionMethod" not in parts or parts["EncryptionMethod"].get("Algorithm") not in FONT_ONLY):
                    locked.add(entry("", parts["CipherReference"].get("URI", "")))
        package = xml_root(z.read(index))
        items = {e.get("id"): e for e in package.iter() if local(e.tag) == "item"}
        texts, notes, missing, shut, seen, titles = [], [], [], 0, set(), {}
        guide = entry(posixpath.dirname(index), next((e.get("href", "") for e in items.values() if e.get("media-type") == "application/x-dtbncx+xml"), ""))
        if guide and guide not in locked and not any(re.search(rb"(?i)<h[1-6]\b", z.read(n)) for n in names.values() if n.lower().endswith((".html", ".xhtml", ".htm", ".xml"))):
            for address, depth, name in contents_of(xml_root(z.read(guide))):
                titles.setdefault(entry(posixpath.dirname(guide), address), []).append((urllib.parse.unquote(address.partition("#")[2]), depth, name))

        def picture(item):
            return item.get("media-type", "").startswith("image/") and item.get("media-type") != "image/svg+xml"  # a drawing holds its words as text

        for ref in (e.get("idref") for e in package.iter() if local(e.tag) == "itemref"):
            item, tried = items.get(ref), set()
            # A page that is a picture may name a page of text to read in its place.
            while item is not None and picture(item) and item.get("fallback") in items.keys() - tried:
                tried.add(item.get("fallback"))
                item = items[item.get("fallback")]
            href = item.get("href", "") if item is not None else ""
            name = entry(posixpath.dirname(index), href) if href else None
            if not name:
                missing.append(href or ref or "?")
            elif name in seen:
                texts += [""] * bool(tried)  # many pictures that name one page, such as the contents: it replaces none of them
            else:
                seen.add(name)
                if name in locked:
                    shut += 1
                elif picture(item):
                    texts.append("")
                else:
                    try:
                        text, said = decode(z.read(name))
                    except Unreadable as e:  # one chapter must not cost the book
                        text, said = "", [str(e)]
                    texts.append(from_html(text, {"script", "style"}) if item.get("media-type") == "image/svg+xml" else from_html(titled(text, titles.get(name, ())), Markdown.DROP - {"aside"}))  # in a book a sidebar is a box of text
                    notes += [f"{posixpath.basename(name)}: {note}" for note in said]
    empty = sum(not re.sub(r"(?s)<!--(?:(?!<!--).)*?-->", "", t).strip() for t in texts)
    if missing:
        notes.append(f"chapters missing from the file: {len(missing)} ({', '.join(missing[:5])}{' and more' if len(missing) > 5 else ''})")
    if shut:
        notes.append(f"encrypted chapters, not read: {shut}")
    if empty > 1 or empty == len(texts) > 0:  # one is the cover
        notes.append(f"chapters without text: {empty} of {len(texts)}; pictures are not read")
    if empty == len(texts):
        raise Unreadable("DRM-protected epub" if shut else "; ".join(notes) or "the epub lists no chapters")
    return "\n\n".join(t for t in texts if t), notes


def from_fb2(path):
    """(text, notes) of a FictionBook, by way of HTML. The depth of a section is the level of its title."""
    named = {"p": "p", "v": "p", "text-author": "p", "date": "p", "cite": "blockquote", "epigraph": "blockquote", "annotation": "blockquote", "poem": "div", "stanza": "div",
             "table": "table", "tr": "tr", "td": "td", "th": "th", "code": "code", "sup": "sup"}

    def page(node, depth):
        tag, address = local(node.tag), value(node, "href")
        inside = html.escape(node.text or "") + "".join(page(e, depth + (tag == "section")) + html.escape(e.tail or "") for e in node)
        if tag == "title":
            words = " ".join(filter(None, (" ".join("".join(p.itertext()).split()) for p in node if local(p.tag) == "p")))
            return f"<h{min(depth, 6)}>{html.escape(words)}</h{min(depth, 6)}>" if words else ""
        if tag == "subtitle":  # also used for a row of stars
            return f"<h{min(depth + 1, 6)}>{inside}</h{min(depth + 1, 6)}>" if re.search(r"\w", "".join(node.itertext())) else ""
        if tag == "a" and value(node, "type") == "note" and address:
            return f"[^{html.escape(address.lstrip('#'))}]"  # a bare number would become part of the word before it
        return f"<{named[tag]}>{inside}</{named[tag]}>" if tag in named else inside

    out = []
    for body in (e for e in xml_root(path.read_bytes()) if local(e.tag) == "body"):
        if value(body, "name") in ("notes", "comments", "footnotes"):
            out += [f"<p>[^{html.escape(value(note, 'id'))}]: " + html.escape(" ".join(" ".join(" ".join(e.itertext()) for e in note if local(e.tag) != "title").split())) + "</p>"
                    for note in body.iter() if local(note.tag) == "section" and value(note, "id")]
        else:
            out.append(page(body, 1))
    text = re.sub(r"(?:<p><code>[^<]*</code></p>\s*){2,}", lambda m: "<pre>" + "\n".join(re.findall(r"<code>([^<]*)</code>", m[0])) + "</pre>", "".join(out))
    return from_html(text), []


SOURCE_CODE = re.compile(r"(?i)source ?code|code ?block|^code$|preformatted|macro text|listing")


# Characters of the two symbol fonts that change the meaning of a sentence. They have no code of their own in the file.
SYMBOLS = {"symbol": {0xA3: "\u2264", 0xB3: "\u2265", 0xB1: "\u00b1", 0xB4: "\u00d7", 0xB8: "\u00f7", 0xB9: "\u2260", 0xBB: "\u2248", 0xAE: "\u2192", 0xAC: "\u2190", 0xDE: "\u21d2", 0xB0: "\u00b0", 0xA5: "\u221e", 0x6D: "\u03bc", 0xB7: "\u2022", 0x2D: "\u2212"},
           "wingdings": {0xE0: "\u2192", 0xDF: "\u2190", 0xFC: "\u2713", 0xFB: "\u2717", 0xFE: "\u2611", 0xA8: "\u25fb", 0xA7: "\u2022"}}


def counted(n, form):
    """A number as a list writes it."""
    if form in ("lowerLetter", "upperLetter") and 0 < n <= 26:
        return chr((96 if form[0] == "l" else 64) + n)
    if form in ("lowerRoman", "upperRoman") and 0 < n < 4000:
        said = ""
        for size, sign in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
            said, n = said + sign * (n // size), n % size
        return said if form[0] == "u" else said.lower()
    return str(n)


def value(node, name="val"):
    return next((v for k, v in node.attrib.items() if local(k) == name), "") if node is not None else ""


def links(z, name):
    """{id: file in the archive} of what a part of an Office file refers to."""
    folder, base = posixpath.split(name)
    rels = posixpath.join(folder, "_rels", base + ".rels")
    return {value(r, "Id"): posixpath.normpath(posixpath.join("/", folder, value(r, "Target")))[1:]
            for r in (xml_root(z.read(rels)) if rels in z.namelist() else ()) if value(r, "TargetMode") != "External"}


def formula(tag, text):
    """A part of a formula, so that x squared does not become x2."""
    if tag in ("sup", "sub", "den") and text:
        return {"sup": "^", "sub": "_", "den": "/"}[tag] + (f"({text})" if len(text) > 1 else text)
    return f"({text})" if tag == "num" and len(text) > 1 else text


def drawn_text(node):
    """The text of a paragraph on a slide, in a shape, a diagram or a chart."""
    said = []
    for e in node:
        tag = local(e.tag)
        if tag == "t":
            said.append(e.text or "")
        elif tag == "br":
            said.append("\n")
        elif tag not in Word.SKIP | {"endParaRPr"}:
            text, raised = drawn_text(e), value(child(e, "rPr"), "baseline")
            said.append("^" + text if tag == "r" and raised.isdigit() and int(raised) and re.match(r"[\d+\u2212-]", text) else formula(tag, text))
    return "".join(said)


def one_line_of(node):
    return " ".join(" ".join(drawn_text(p) for p in node.iter() if local(p.tag) == "p").split()) if node is not None else ""


def table_of(rows):
    return "\n".join("| " + " | ".join(text.replace("|", "\\|") for text in row) + " |" for row in rows if any(row))


def description(node):
    """What the author says of a picture. A path is no description, and neither is a word or two."""
    said = " ".join((value(node, "descr") or value(node, "title")).replace("Description automatically generated", "").split())
    return f"[image: {said}]" if len(said.split()) > 2 and not re.search(r"(?i)[\\/][^\\/ ]+[\\/]|\.(?:png|jpe?g|gif|bmp|tiff?|emf|wmf|svg)$", said) else ""


def diagram(root):
    """SmartArt as a list: each point below the one it belongs to."""
    points, below, out, seen = {value(p, "modelId"): p for p in root.iter() if local(p.tag) == "pt"}, {}, [], set()
    for c in root.iter():
        if local(c.tag) == "cxn" and value(c, "type") in ("", "parOf"):
            place = value(c, "srcOrd")
            below.setdefault(value(c, "srcId"), []).append((int(place) if place.isdigit() else 0, value(c, "destId")))

    def put(key, depth):
        if key in points and key not in seen:
            seen.add(key)
            text = one_line_of(points[key])
            if text:
                out.append("  " * depth + "- " + text)
            for _, lower in sorted(below.get(key, [])):
                put(lower, depth + bool(text))

    for key in sorted(points, key=lambda k: value(points[k], "type") != "doc"):  # the root of the tree first, then what nothing leads to
        put(key, 0)
    return "\n".join(out)


CHART_ROWS = 60  # of one chart; a measured curve can have thousands of points


def chart(root):
    """The titles of a chart and its numbers as a table. The file keeps what the chart shows, whether or not the workbook behind it is there."""
    def cached(node):
        found = {}
        for level in node.iter() if node is not None else ():
            code = getattr(child(level, "formatCode"), "text", None) or ""
            for p in level:
                if local(p.tag) == "pt" and value(p, "idx").isdigit():
                    text, at = " ".join((getattr(child(p, "v"), "text", None) or "").split()), int(value(p, "idx"))
                    text = shown(text, "", code)
                    found[at] = f"{text} / {found[at]}" if at in found else text  # an outer group of the axis comes later
        return found

    titles = [t for t in (one_line_of(e) for e in root.iter() if local(e.tag) == "title") if t]
    tables = {}
    for s in (e for e in root.iter() if local(e.tag) == "ser"):
        name = " ".join(cached(child(s, "tx")).values()) or getattr(child(s, "tx", "v"), "text", None) or ""
        across, up = (next((cached(child(s, kind)) for kind in kinds if child(s, kind) is not None), {}) for kinds in (("cat", "xVal"), ("val", "yVal")))
        if up:
            tables.setdefault(tuple(sorted(across.items())), []).append((name, up))
    out = ["[chart" + (f": {' / '.join(titles)}" if titles else "") + "]"] if titles or tables else []
    for across, series in tables.items():
        across, at = dict(across), sorted(set(dict(across)).union(*(up for _, up in series)))
        rows = [["", *(name for name, _ in series)], *([across.get(i, str(i + 1)), *(up.get(i, "") for _, up in series)] for i in at[:CHART_ROWS])]
        out.append(table_of(rows) + (f"\n[{len(at) - CHART_ROWS} more rows of the chart are left out]" if len(at) > CHART_ROWS else ""))
    return "\n\n".join(out)


def figure(z, name, tag):
    """The text of a chart or a diagram that stands in a file of its own. A damaged one must not cost the document."""
    try:
        return (chart if tag == "chart" else diagram)(xml_root(z.read(name)))
    except (Unreadable, KeyError):
        return f"[{'chart' if tag == 'chart' else 'diagram'} that could not be read]"


def child(node, *names):
    """The element down this path of names, or None."""
    for name in names:
        node = next((e for e in node if local(e.tag) == name), None) if node is not None else None
    return node


class Word:
    """The text of a Word document: headings by the outline level of their style, whatever its name in the language of the author."""
    SKIP = {"del", "moveFrom", "Fallback", "instrText", "delText", "pPr", "rPr", "sdtPr", "tblPr", "tcPr", "trPr", "sectPr", "rt"}  # deleted, moved away, said twice, or no text

    def __init__(self, z):
        self.z, self.names = z, set(z.namelist())
        main = self.related("").get("officeDocument", "word/document.xml")
        if main not in self.names:
            raise Unreadable("not a Word document")
        parts, self.links = self.related(main), links(z, main)
        root = {name: xml_root(z.read(parts[name])) if parts.get(name) in self.names else () for name in ("styles", "numbering", "footnotes", "endnotes")}
        self.styles = {value(s, "styleId"): s for s in root["styles"] if local(s.tag) == "style"}
        self.notes = {(kind[:-1] + "Reference", value(n, "id")): n for kind in ("footnotes", "endnotes") for n in root[kind] if not value(n, "type")}
        kinds = {value(n, "abstractNumId"): n for n in root["numbering"] if local(n.tag) == "abstractNum"}
        self.lists = {value(n, "numId"): (n, kinds.get(value(child(n, "abstractNumId")))) for n in root["numbering"] if local(n.tag) == "num"}
        self.unknown = self.hidden = 0
        self.counts, self.cited, self.out, self.initial = {}, [], [], ""
        body = child(xml_root(z.read(main)), "body")
        self.blocks(body if body is not None else ())

    def related(self, name):
        """What a part of the file refers to: last word of the type to name in the archive."""
        folder, base = posixpath.split(name)
        rels = posixpath.join(folder, "_rels", base + ".rels")
        return {value(r, "Type").rsplit("/", 1)[-1]: posixpath.normpath(posixpath.join("/", folder, value(r, "Target")))[1:]
                for r in (xml_root(self.z.read(rels)) if rels in self.names else ()) if value(r, "TargetMode") != "External"}

    def styled(self, node, *path):
        """A property of the paragraph, or of its style, or of the style that one is based on."""
        found, style, seen = child(node, "pPr", *path), value(child(node, "pPr", "pStyle")), set()
        while found is None and style in self.styles and style not in seen:
            seen.add(style)
            found, style = child(self.styles[style], "pPr", *path), value(child(self.styles[style], "basedOn"))
        return found

    def level(self, node):
        style = value(child(node, "pPr", "pStyle"))
        name = value(child(self.styles[style], "name")) if style in self.styles else style
        depth = value(self.styled(node, "outlineLvl"))
        named = re.match(r"(?i)(?:heading|titre|titolo|.*berschrift)\s*([1-6])$", name)
        return int(depth) + 1 if depth.isdigit() and int(depth) < 9 else int(named.group(1)) if named else 1 if name.lower() == "title" else 0

    def marker(self, node):
        """The bullet or the number of a list item, indented by its depth; empty for other paragraphs."""
        props = self.styled(node, "numPr")
        number, depth = value(child(props, "numId")), value(child(props, "ilvl")) or "0"
        if props is None or number in ("", "0"):
            return ""
        num, shape = self.lists.get(number, ((), None))
        levels = {int(value(v, "ilvl") or 0): v for v in (shape if shape is not None else ()) if local(v.tag) == "lvl"}
        depth = int(depth) if depth.isdigit() else 0
        kind = levels.get(depth)
        if kind is None or value(child(kind, "numFmt")) in ("bullet", "none", ""):
            return "  " * depth + "- "
        # Lists of one shape go on counting, unless one says that it starts anew.
        count = self.counts.setdefault(id(shape), {"seen": set()})
        if number not in count["seen"]:
            count["seen"].add(number)
            for change in num:
                start = value(child(change, "startOverride"))
                if start.isdigit() and value(change, "ilvl").isdigit():
                    count[int(value(change, "ilvl"))] = int(start) - 1

        def start(at):
            first = value(child(levels.get(at), "start"))
            return int(first) if first.isdigit() else 1

        count[depth] = count.get(depth, start(depth) - 1) + 1
        for deeper in [d for d in count if d != "seen" and d > depth]:
            del count[deeper]
        form = value(child(kind, "lvlText")) or f"%{depth + 1}."
        return "  " * depth + re.sub(r"%(\d)", lambda m: counted(count.get(int(m[1]) - 1, start(int(m[1]) - 1)), value(child(levels.get(int(m[1]) - 1), "numFmt"))), form) + " "

    def inline(self, node):
        said, boxes = [], []
        for e in node:
            tag = local(e.tag)
            if tag in self.SKIP:
                continue
            if tag == "t":
                said.append(e.text or "")
            elif tag == "tab":
                said.append("\t")
            elif tag in ("br", "cr"):
                said.append("\n")
            elif tag == "sym":
                code = int(value(e, "char") or "0", 16)
                sign = next((signs.get(code & 0xFF) for font, signs in SYMBOLS.items() if value(e, "font").lower().startswith(font)), None) or ("" if 0xE000 <= code < 0xF900 or code < 32 else chr(code))
                self.unknown += not sign
                said.append(sign or "\ufffd")
            elif tag == "noBreakHyphen":
                said.append("-")
            elif tag in ("footnoteReference", "endnoteReference"):
                if (tag, value(e, "id")) in self.notes:
                    self.cited.append((tag, value(e, "id")))
                    said.append(f"[^{'e' if tag[0] == 'e' else ''}{value(e, 'id')}]")
            elif tag == "drawing":
                text, more = self.inline(e)
                boxes += more
                said.append(next(filter(None, (description(d) for d in e.iter() if local(d.tag) in ("docPr", "cNvPr"))), "") + text)
            elif tag in ("chart", "relIds") and (value(e, "id") or value(e, "dm")) in self.links:
                boxes.append(figure(self.z, self.links[value(e, "id") or value(e, "dm")], tag))
            elif tag == "txbxContent":
                boxes.append(e)
            else:
                text, more = self.inline(e)
                boxes += more
                if tag == "r" and text.strip():
                    hidden = child(e, "rPr", "vanish")
                    if hidden is not None and value(hidden) not in ("0", "false"):
                        self.hidden += 1
                        text = f"<!--{text}-->"  # as a comment, so that the security gate sees it before it is removed
                    elif value(child(e, "rPr", "vertAlign")) == "superscript" and re.match(r"[\d+\u2212-]", text):
                        text = "^" + text
                said.append(formula(tag, text))
        return "".join(said), boxes

    def blocks(self, node):
        for e in node:
            tag = local(e.tag)
            if tag == "p":
                self.paragraph(e)
            elif tag == "tbl":
                self.table(e)
            elif tag not in self.SKIP:  # a content control, a custom tag, an insertion: what is inside counts
                self.blocks(e)
            while self.cited and tag in ("p", "tbl"):
                kind, n = self.cited.pop(0)
                whole, self.out = self.out, []
                self.blocks(self.notes.pop((kind, n), ()))
                note, self.out = " ".join(text for _, text in self.out), whole
                if note.strip():
                    self.out.append(("note", f"[^{'e' if kind[0] == 'e' else ''}{n}]: {' '.join(note.split())}"))

    def paragraph(self, node):
        text, boxes = self.inline(node)
        if value(child(node, "pPr", "framePr"), "dropCap") in ("drop", "margin") and text.strip():
            self.initial = text.strip()  # the large first letter of the next paragraph
            return
        text, self.initial = self.initial + text, ""
        level, style = self.level(node), value(child(node, "pPr", "pStyle"))
        if text.strip() and SOURCE_CODE.search(value(child(self.styles.get(style, ()), "name")) or style):
            self.out.append(("code", text))
        elif text.strip() and level:
            self.out.append(("heading", "#" * min(level, 6) + " " + " ".join(text.split())))
        elif text.strip():
            mark = self.marker(node)
            self.out.append(("item", mark + text.strip().replace("\n", "\n" + " " * len(mark))) if mark else ("text", plain(text.strip())))
        for box in boxes:
            if isinstance(box, str):
                self.out += [("text", box)] * bool(box)
            else:
                self.blocks(box)

    def table(self, node):
        def under(node, name):
            for e in node:
                if local(e.tag) == name:
                    yield e
                elif local(e.tag) not in self.SKIP | {"tbl", "p"}:
                    yield from under(e, name)

        rows, whole = [], self.out
        for row in under(node, "tr"):
            rows.append([])
            for cell in under(row, "tc"):
                self.out = []
                self.blocks(cell)
                rows[-1].append(self.out)
        self.out = whole
        flat = [[" ".join(" ".join(text for _, text in cell).split()) for cell in row] for row in rows]
        if sum(map(len, rows)) == 1 or any(len(text) > 1000 for row in flat for text in row) or any(kind == "heading" for row in rows for cell in row for kind, _ in cell):
            self.out += [block for row in rows for cell in row for block in cell]  # a frame, or a table that only places parts of the page
        else:
            lines = ["| " + " | ".join(text.replace("|", "\\|") for text in row) + " |" for row in flat if any(row)]
            if lines:
                self.out.append(("table", "\n".join(lines)))

    def text(self):
        parts, last = [], ""
        for kind, text in self.out:
            if kind == "code" and last == "code":
                parts[-1] += "\n" + text
            elif kind == last == "item":
                parts[-1] += "\n" + text
            else:
                parts.append(text)
                last = kind
                if kind == "code":
                    parts[-1] = "\0" + text
        for i, text in enumerate(parts):
            if text.startswith("\0"):
                fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", text)), default=0))
                parts[i] = f"{fence}\n{text[1:]}\n{fence}"
        return "\n\n".join(parts)


def from_docx(path):
    with open_zip(path) as z:
        word = Word(z)
        notes = [f"characters of a symbol font, shown as \ufffd: {word.unknown}"] * bool(word.unknown) + [f"hidden passages, left out: {word.hidden}"] * bool(word.hidden)
        return word.text(), notes


RUNNING = {"sldNum", "dt", "ftr", "hdr"}  # places of a slide for its number, the date, the footer and the header: the same on every slide


def slide_text(z, name, feet):
    """(title, text) of a slide or its notes: shapes in the order of the file, tables, diagrams, charts and what the author says of a picture. Footers are only counted."""
    title, parts, counts = [], links(z, name), {}

    def mark(props, depth):
        """The number of a step, or the dash of a point below another one."""
        kind = child(props, "buAutoNum")
        for k in [k for k in counts if k > depth or k == depth and kind is None]:
            del counts[k]
        if kind is None:
            return "- " if depth else ""
        first, form = value(kind, "startAt"), value(kind, "type")
        counts[depth] = counts.get(depth, int(first) - 1 if first.isdigit() else 0) + 1
        said = counted(counts[depth], {"alphaLc": "lowerLetter", "alphaUc": "upperLetter", "romanLc": "lowerRoman", "romanUc": "upperRoman"}.get(re.sub(r"(?:Paren.*|Period|Plain)$", "", form), "decimal"))
        return f"({said}) " if form.endswith("ParenBoth") else f"{said}) " if form.endswith("ParenR") else f"{said}. "

    def walk(node, out):
        for e in node:
            tag = local(e.tag)
            if tag == "sp":
                kind, lines = value(child(e, "nvSpPr", "nvPr", "ph"), "type"), []
                counts.clear()
                walk(e, lines)
                if kind in RUNNING:
                    feet.update(lines if kind in ("ftr", "hdr") else ())
                elif kind in ("title", "ctrTitle") and lines and not title:
                    title.append(" ".join(" ".join(lines).split()))
                elif lines:
                    out.append("\n".join(lines))
            elif tag == "p":
                text, depth = drawn_text(e).strip(), value(child(e, "pPr"), "lvl")
                depth = int(depth) if depth.isdigit() else 0
                if text:
                    out.append("  " * depth + mark(child(e, "pPr"), depth) + text)
            elif tag == "tbl":
                out.append(table_of([[one_line_of(cell) for cell in row if local(cell.tag) == "tc"] for row in e if local(row.tag) == "tr"]))
            elif tag == "pic":
                out.append(description(child(e, "nvPicPr", "cNvPr")))
            elif tag in ("chart", "relIds") and (value(e, "id") or value(e, "dm")) in parts:
                out.append(figure(z, parts[value(e, "id") or value(e, "dm")], tag))
            elif tag != "Fallback":  # the same once more, for programs that cannot show the other form
                walk(e, out)

    out = []
    walk(xml_root(z.read(name)), out)
    return "".join(title), "\n\n".join(filter(None, out)) or "".join(title)


def from_pptx(path):
    """(text, notes). Slides in the order of the presentation, each with its own notes. The numbers in the file names say neither."""
    with open_zip(path) as z:
        names = set(z.namelist())
        there = sorted((n for n in names if re.fullmatch(r"ppt/slides/\w+\d+\.xml", n)), key=lambda n: int(re.search(r"(\d+)\.xml", n).group(1)))
        index = "ppt/presentation.xml"
        order = [next((v for k, v in e.attrib.items() if k.startswith("{") and local(k) == "id"), "") for e in xml_root(z.read(index)).iter() if local(e.tag) == "sldId"] if index in names else []
        parts = links(z, index)
        wanted = [parts.get(rid) for rid in order] or there
        out, feet = [], Counter()
        for n, slide in enumerate(wanted, 1):
            if slide in names:
                for label, part in [("Slide", slide), *(("Notes", f) for f in links(z, slide).values() if "/notesSlides/" in f"/{f}" and f in names)]:
                    title, text = slide_text(z, part, feet)
                    out += [f"## {label} {n}{f': {title}' if title else ''}\n\n{text}"] * bool(text)
        missing, unseen = sum(s not in names for s in wanted), len(set(there) - set(wanted))
        notes = [f"slides missing from the file: {missing}"] * bool(missing) + [f"slides that the presentation does not show, left out: {unseen}"] * bool(unseen)
        notes += [f"footers of slides, left out: {sum(feet.values())}, for example " + "; ".join(f"\"{' '.join(k.split())[:80]}\" x{n}" for k, n in feet.most_common(3))] * bool(feet)
    return "\n\n".join(out), notes


def rich(node):
    """The text of a spreadsheet string, in one piece or in runs of one style each. A reading aid of Japanese (rPh) is no part of it."""
    return "".join((e.text or "") if local(e.tag) == "t" else rich(e) for e in node if local(e.tag) in ("t", "r")) if node is not None else ""


def shown(raw, form, code, day_zero=datetime.datetime(1899, 12, 30)):
    """A stored number as a date, a time or a percentage, if its format says that it is one."""
    code = re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", code)
    try:
        if form.isdigit() and (14 <= int(form) <= 22 or 45 <= int(form) <= 47) or re.search(r"(?i)[ymdh]", code):
            days = float(raw)
            when = day_zero + datetime.timedelta(seconds=round(days * 86400))
            return when.strftime("%H:%M" if days < 1 else "%Y-%m-%d" if days == int(days) else "%Y-%m-%d %H:%M")
        if form in ("9", "10") or "%" in code:
            return f"{float(raw) * 100:.10g}%"
    except (ValueError, OverflowError):
        pass
    return f"{float(raw):.15g}" if re.fullmatch(r"-?\d+\.\d{14,}(?:E[-+]?\d+)?", raw) else raw  # 4.4000000000000004 is how the file keeps 4.4


def from_xlsx(path):
    """(text, notes). One table per sheet, in the order of the workbook, then the text boxes on it. Dates and percentages are shown as such, other numbers as they are stored."""
    with open_zip(path) as z:
        names = set(z.namelist())

        def elements(name, tag):
            return [e for e in xml_root(z.read(name)).iter() if local(e.tag) == tag] if name in names else []

        if "xl/workbook.xml" not in names:
            raise Unreadable("not an Excel workbook")
        shared = [rich(e) for e in elements("xl/sharedStrings.xml", "si")]
        codes = {value(e, "numFmtId"): value(e, "formatCode") for e in elements("xl/styles.xml", "numFmt")}
        styles = [value(e, "numFmtId") for group in elements("xl/styles.xml", "cellXfs") for e in group]
        old = any(value(e, "date1904") in ("1", "true") for e in elements("xl/workbook.xml", "workbookPr"))
        day_zero = datetime.datetime(1904, 1, 1) if old else datetime.datetime(1899, 12, 30)

        def number(raw, style):
            form = styles[int(style)] if style.isdigit() and int(style) < len(styles) else "0"
            return shown(raw, form, codes.get(form, ""), day_zero)

        def said(cell):
            kind, raw = value(cell, "t"), getattr(child(cell, "v"), "text", None) or ""
            if kind == "s":
                return shared[int(raw)] if raw.isdigit() and int(raw) < len(shared) else ""
            if kind == "inlineStr":
                return rich(child(cell, "is"))
            if kind == "b":
                return "TRUE" if raw == "1" else "FALSE"
            return number(raw, value(cell, "s")) if raw and kind in ("", "n") else raw  # LibreOffice says of each number that it is one

        files = {value(r, "Id"): posixpath.normpath(posixpath.join("/xl", value(r, "Target")))[1:] for r in elements("xl/_rels/workbook.xml.rels", "Relationship")}
        out, hidden = [], 0
        for sheet in elements("xl/workbook.xml", "sheet"):
            if value(sheet, "state") in ("hidden", "veryHidden"):
                hidden += 1
                continue
            rows = []
            for row in elements(files.get(value(sheet, "id"), ""), "row"):
                cells, column = {}, 0
                for cell in row:
                    letters = re.match(r"[A-Z]{0,3}", value(cell, "r")).group()
                    column = sum((ord(c) - 64) * 26 ** i for i, c in enumerate(reversed(letters))) if letters else column + 1
                    text = " ".join(said(cell).split()).replace("|", "\\|")
                    if text:
                        cells[column] = text
                if cells:
                    rows.append(cells)
            lines = []
            if rows:
                used = sorted(set().union(*rows))  # an empty column says nothing, and one far to the right would cost thousands of signs a row
                lines = ["| " + " | ".join(row.get(c, "") for c in used) + " |" for row in rows]
                lines.insert(1, "|" + " --- |" * len(used))
            boxes = [drawn_text(p).strip() for part in links(z, files.get(value(sheet, "id"), "")).values() if "/drawings/drawing" in part for p in elements(part, "p")]
            if rows or any(boxes):
                out.append(f"## {value(sheet, 'name')}\n\n" + "\n\n".join(filter(None, ["\n".join(lines), *boxes])))
    return "\n\n".join(out), [f"hidden sheets, left out: {hidden}"] * bool(hidden)


ZIPPED = {"epub": from_epub, "docx": from_docx, "pptx": from_pptx, "xlsx": from_xlsx, "fb2": from_fb2}


def from_mail(data):
    """The page of a saved web archive, or the text of a letter below its subject. Who wrote to whom is no knowledge."""
    letter = email.message_from_bytes(data, policy=email.policy.default)
    body = letter.get_body(("html", "plain"))
    if body is None:
        raise Unreadable("it holds no text")
    said = body.get_payload(decode=True) or b""
    code = encoding(str(body.get_content_charset() or ""))
    text, notes = (said.decode(code, "replace"), []) if code else decode(said)
    if body.get_content_type() == "text/html":
        text = from_html(text)
    subject = " ".join(str(letter.get("Subject") or "").split())
    return (f"# {subject}\n\n" if subject else "") + text.replace("\r\n", "\n").strip(), notes


def from_old(path):
    """(text, notes) of a format that another program turns into one that is read here."""
    ext = path.suffix.lower()
    with tempfile.TemporaryDirectory() as tmp:
        kind = "epub" if ext in EBOOKS else OLD_OFFICE[ext]
        out, source = Path(tmp) / f"{path.stem}.{kind}", str(path.resolve())
        if ext in EBOOKS:
            program = calibre()
            if not program:
                raise Unreadable(f"{ext} needs Calibre (ebook-convert)")
            args = [program, source, str(out)]
        elif office():  # before textutil, which keeps less of a document
            program = office()
            args = [program, f"-env:UserInstallation={(Path(tmp) / 'profile').as_uri()}", "--headless", "--convert-to", kind, "--outdir", tmp, source]
        elif ext == ".doc" and shutil.which("textutil"):
            program, args = "textutil", ["textutil", "-convert", kind, "-output", str(out), source]
        else:
            raise Unreadable(f"{ext} needs LibreOffice (soffice)" + (" or textutil of macOS" if ext == ".doc" else ""))
        r = run(args, 600)
        if not out.is_file():
            said = (r.stderr or r.stdout).strip().split("\n")[-1]
            raise Unreadable(f"{Path(program).name}: {said[:160] or 'it made no file'}")
        text, notes = ZIPPED[kind](out)
        if program == "textutil" and not_western(text.encode("cp1252", "ignore")):  # it takes the letters of Word 6 and 95 for Western ones, whatever they are
            raise Unreadable("textutil of macOS does not know the letters of this old file and garbles them; it needs LibreOffice (soffice)")
        return text, notes


OUTPUT = 2000  # signs of one output of a notebook: a table or a few results; more is a log or raw data


def from_ipynb(text):
    try:
        book = json.loads(text)
    except ValueError as e:
        raise Unreadable(f"damaged notebook: {e}") from e
    cells = book.get("cells") if isinstance(book, dict) else None
    if not isinstance(cells, list) or not all(isinstance(cell, dict) for cell in cells):
        if isinstance(book, dict) and "worksheets" in book:
            raise Unreadable("a notebook of format 3 or older; convert it with: jupyter nbconvert --to notebook --nbformat 4 --inplace FILE")
        raise Unreadable("not a Jupyter notebook: it has no list of cells")
    meta = book.get("metadata")
    spec = meta.get("kernelspec") if isinstance(meta, dict) else None
    lang = spec.get("language") if isinstance(spec, dict) else None
    lang = lang if isinstance(lang, str) else "python"  # it only names the code blocks
    out, long = [], 0
    for cell in cells:
        src = cell.get("source") or []
        if not isinstance(src, str) and not (isinstance(src, list) and all(isinstance(line, str) for line in src)):
            raise Unreadable("damaged notebook: the source of a cell is no text")
        src = "".join(src)
        if src.strip():
            out.append(f"```{lang}\n{src}\n```" if cell.get("cell_type") == "code" else src)
        for result in cell.get("outputs") if isinstance(cell.get("outputs"), list) else []:
            result = result if isinstance(result, dict) else {}
            data = result.get("data") if isinstance(result.get("data"), dict) else {}
            said = result.get("text") or data.get("text/plain") or (f"{result.get('ename')}: {result.get('evalue')}" if result.get("ename") else "")
            said = said if isinstance(said, str) else "".join(line for line in said if isinstance(line, str)) if isinstance(said, list) else ""
            if len(said) > OUTPUT:
                long += 1
            elif said.strip() and not re.fullmatch(r"<[^\n]*>", said.strip()):  # "<Figure size 640x480 with 1 Axes>" says nothing
                out.append(fenced("text", said.strip("\n").split("\n")))
    return "\n\n".join(out), [f"outputs of more than {OUTPUT} signs, left out: {long}"] * bool(long)


def from_subtitles(text):
    lines = [line.strip() for line in text.splitlines()]
    keep, last = [], None
    for line in lines:
        line = re.sub(r"<[^<>]+>", "", line)
        if line and "-->" not in line and not line.isdigit() and line != "WEBVTT" and line != last:
            keep.append(line)
            last = line
    return " ".join(keep)


# ---------------------------------------------------------------- PDF

def run(args, timeout, env=None):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env)


def ocr_page(path, page, lang):
    with tempfile.TemporaryDirectory() as tmp:
        base = str(Path(tmp) / "page")
        drawn = run(["pdftoppm", "-r", "300", "-f", str(page), "-l", str(page), "-gray", "-png", str(path), base], 240)
        image = next(iter(sorted(Path(tmp).glob("*.png"))), None)
        if image is None:
            raise subprocess.SubprocessError(" ".join(drawn.stderr.split())[:160] or "the page could not be drawn")
        r = run(["tesseract", str(image), "-", "-l", lang], 300, {**os.environ, "OMP_THREAD_LIMIT": "1"})  # pages run side by side instead
        if r.returncode:
            raise subprocess.SubprocessError(" ".join(r.stderr.split())[:160] or "tesseract failed")
        return r.stdout


def ocr_pages(path, wanted, lang, cache=None):
    """({page: text}, failed pages, pages not tried, last error). A page that was read once is kept in the cache, so that the next run goes on where this one stopped.

    Pages are read side by side. It starts with one and takes one more after each round without a failure, and one again after a failure:
    a machine that is too busy, or a tool that does not work, is not asked for many pages at once.
    """
    texts, failed, error, row = {}, [], "", 0
    if cache:
        cache = cache / f"{hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]}-{lang}"

    def read(i):
        nonlocal error
        kept = cache / f"{i + 1}.txt" if cache else None
        if kept and kept.is_file():
            return kept.read_text(encoding="utf-8")
        try:
            text = ocr_page(path, i + 1, lang)
        except (OSError, subprocess.SubprocessError) as e:
            error = "no answer in time" if isinstance(e, subprocess.TimeoutExpired) else str(e)
            return None
        if kept:
            write_text(kept, text)
        return text

    at, pace = 0, 1
    with ThreadPoolExecutor(PARALLEL) as pool:
        while at < len(wanted) and row < OCR_TRIES:  # past that, the machine is too busy, or the tool does not work here
            batch = wanted[at:at + min(pace, PARALLEL, OCR_TRIES - row if row else PARALLEL)]
            for i, text in zip(batch, pool.map(read, batch)):
                texts[i] = text
                row = row + 1 if text is None else 0
            at += len(batch)
            pace = 1 if any(texts[i] is None for i in batch) else pace + 1
            if len(wanted) > 10 and (at // 10 > (at - len(batch)) // 10 or at == len(wanted)):  # a long scan takes many minutes
                print(f"OCR {Path(path).name}: {at} of {len(wanted)} pages", file=sys.stderr, flush=True)
    if row < OCR_TRIES:
        for i in [i for i in wanted if texts[i] is None]:  # once more, now that the rest is done
            texts[i] = read(i)
    failed = [i for i in wanted if i in texts and texts[i] is None]
    return {i: t for i, t in texts.items() if t is not None}, failed, len(wanted) - len(texts), error


def lacking(lang):
    """Languages of which tesseract has no data, or nothing if it does not tell."""
    try:
        r = run(["tesseract", "--list-langs"], 30)
    except (OSError, subprocess.SubprocessError):
        return []
    there = set((r.stdout + r.stderr).split("\n"))
    return [one for one in lang.split("+") if one not in there] if "eng" in there or "osd" in there else []


def unnumbered(line):
    return re.sub(r"\d+", "#", line.strip())

def without_stamps(pages, path, notes=None):
    """(the pages without the stamps of a scanner, the stamps). A scanner writes its name on each page: that is not the text of the scan.

    A stamp is a line that stands on most pages, numbers aside, on a page with hardly more than that, in a file with pictures. Forms and tables repeat lines too.
    """
    count = Counter(k for p in pages for k in {unnumbered(line) for line in p.split("\n")} if k)
    stamps = {k for k, n in count.items() if n > 1 and 2 * n > len(pages)}
    bare = ["\n".join(line for line in p.split("\n") if unnumbered(line) not in stamps) if solid(p) < 3 * SCANNED_BELOW else p for p in pages]
    if any(solid(b) < SCANNED_BELOW <= solid(p) or b != p and says_something(p) for b, p in zip(bare, pages)):
        if pictured(path):
            return bare, stamps
        if notes is not None and not shutil.which("pdfimages"):  # then a picture that is drawn inside the text of a page is overlooked
            notes.append("lines that stand on most pages were kept as text; if this is a scan, install pdfimages (poppler) and ingest again")
    return [*pages], set()


def unstamped(text, stamps):
    """What OCR read, without the stamps, which it sees too and does not always spell right."""
    return "\n".join(line for line in text.split("\n") if not difflib.get_close_matches(unnumbered(line), stamps, 1, 0.8)) if stamps else text


def repeated_once(whole, pages, stamps):
    """Put each line that was taken for a stamp back where it stood first, unless some page still has it. Returns these lines.

    Nobody can tell the name of a scanner from a short sentence that an author repeats on every page: once, it does no harm, and it is not lost.
    Lines that differ in a number are different lines ("Limit: 5 MB", "Restart it after step 2"). Only page numbers, of at most two words
    and with a number that runs with the pages ("page 3 of 9"), are left out from the second one on, and counted.
    """
    there, found = {line.strip() for p in pages for line in p.split("\n")}, {}
    for i, p in enumerate(whole):
        for line in p.split("\n"):
            if unnumbered(line) in stamps and re.search(r"[^\W\d_]{2}", line):  # a page number alone says nothing
                found.setdefault(unnumbered(line), []).append((i, line.strip()))
    back = []
    for places in found.values():
        numbers = [[int(n) for n in re.findall(r"\d+", line)] for _, line in places]
        runs = len(re.findall(r"[^\W\d_]{2,}", places[0][1])) < 3 and all(len({n[k] for n in numbers}) == 1 or len({n[k] - i for n, (i, _) in zip(numbers, places)}) == 1 for k in range(len(numbers[0])))
        first = {}
        for i, line in places:
            first.setdefault(unnumbered(line) if runs else line, (i, line))
        more = len({line for _, line in places}) - len(first)
        back += [] if runs and there & {line for _, line in places} else [(i, line, more) for i, line in first.values() if line not in there]
    for i, line, _ in reversed(back):
        pages[i] = f"{line}\n{pages[i]}"
    return [line + (f" ({more} more with other numbers left out)" if more else "") for _, line, more in back]

def pictured(path):
    """Whether a PDF holds pictures, or nobody can tell."""
    try:
        r = run(["pdfimages", "-list", str(path)], 60)
    except FileNotFoundError:  # Git for Windows brings pdftotext alone. A PDF never compresses the entry of a picture; only one that is drawn inside the text of a page is missed
        return bool(re.search(rb"/Subtype\s*/Image\b", Path(path).read_bytes()))
    except (OSError, subprocess.SubprocessError):
        return True
    return bool(r.returncode) or len(r.stdout.strip().split("\n")) > 2  # two lines are the head of the list


def solid(page):
    """How much stands on a page, layout aside."""
    return len(re.sub(r"\s", "", page))


def says_something(page):
    """Three words, or a few characters of a script that OCR writes with a space behind each."""
    return len(re.findall(r"[^\W\d_]{2,}", page)) > 2 or len(re.findall(r"[\u0e00-\u0eff\u3040-\u9fff\uac00-\ud7af]", page)) > 5


LABEL = re.compile(r"^(?:(?:chapter|part|appendix|section|capitolo|parte|appendice|kapitel|chapitre) \w+ |(?:\d+ )+)")


def is_title(words, titles):
    """The whole title, or one line of a wrapped title: its start or end, at least two words long."""
    part = " " in words
    return any(words == t or part and (t.startswith(words + " ") or t.endswith(" " + words)) for t in titles)


def active_titles(pages, titles):
    """For each page, the titles in force on it: the open chapter, section and so on, plus those that start there."""
    out, chain = [], {}
    for n in range(1, pages + 1):
        here = list(chain.values())
        for level, title in titles.get(n, []):
            chain = {k: v for k, v in chain.items() if k < level}
            chain[level] = title
            here.append(title)
        out.append({LABEL.sub("", " ".join(re.findall(r"\w+", t.lower()))) for t in here})
    return out


def number_of(line):
    """The value of a line that is one arabic or roman number."""
    text = line.strip().lower()
    if text.isdigit():
        return int(text)
    values = [{"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}[ch] for ch in text]
    return sum(-v if v < max(values[i:]) else v for i, v in enumerate(values))


def drop_running_lines(pages, titles=None, removed=None):
    """Remove headers and footers: short lines at the edge of a page that repeat on nearby pages.

    Repetition alone is not proof: a table that runs over many pages repeats its cells at the edges too. A line must
    also be a title in force on that page, which needs an outline, or stand on a third of all pages. A page can have
    several such lines, and each hides the next, so look again until nothing goes.
    """
    if len(pages) < 6:
        return pages
    for turn in range(4):  # the first look knows page numbers and titles; what they would find below a header is content
        left = drop_outer_lines(pages, titles, removed, first=not turn)
        if left == pages:
            break
        pages = left
    return pages


def drop_outer_lines(pages, titles, removed, first=True):
    split = [p.split("\n") for p in pages]

    def edges(lines):
        filled = [i for i, row in enumerate(lines) if row.strip()]
        return set(filled[:2] + filled[-2:])

    def key(line):
        said = re.sub(r"\d+|\b[ivxlcIVXLC]+\b", "#", line.strip().replace("#", "\u266f"))  # a # of the page itself, as in code, is no number
        if titles:
            return said.lower()
        # A scan spaces the same word in many ways. Capitals count: they tell a header from the last word of a sentence.
        return re.sub(r"[^#\w]|_", "", said) if any(c.isalpha() for c in said) else said

    keys = [{i: key(lines[i]) for i in edges(lines)} for lines in split]
    sets = [set(k.values()) for k in keys]
    total = Counter(k for s in sets for k in s)
    gaps = [{number_of(lines[i]) - n for i, k in ks.items() if k == "#"} for n, (lines, ks) in enumerate(zip(split, keys))]
    same = Counter(lines[i].strip() for lines, ks in zip(split, keys) for i in ks)

    def shifts(n, i):
        return {(keys[n][i], int(x) - n) for x in re.findall(r"\d{1,6}", split[n][i])}

    steps = [{s for i in ks for s in shifts(n, i)} for n, ks in enumerate(keys)]
    force = active_titles(len(pages), titles) if titles and first else None
    out = []
    for n, lines in enumerate(split):
        near = sets[max(0, n - 6):n + 7]

        def running(i):
            k = keys[n][i]
            if k == "#":
                # A page number keeps its distance to the page count; a table value such as 8192 does not.
                gap = number_of(lines[i]) - n
                return first and sum(gap in g for g in gaps[max(0, n - 6):n + 7]) >= 3
            line, letters = lines[i].strip(), sum(c.isalpha() for c in k)
            if len(line) >= 90 or line.startswith("#") or letters < 4 and not (letters and same[line] >= len(pages) * 0.6):  # placed titles stay
                return False
            if total[k] >= max(6, len(pages) * 0.3):
                # "Table 4-1", "Table 4-2" over many pages is content. A header repeats as it is, or its number follows the page count.
                return "#" not in k or same[line] >= max(6, len(pages) * 0.3) or any(sum(s in g for g in steps[max(0, n - 6):n + 7]) >= 3 for s in shifts(n, i))
            # Without an outline nothing confirms that a repeated line is a header, and noise is better than loss.
            words = LABEL.sub("", " ".join(re.findall(r"\w+", lines[i].lower())))
            return bool(force) and sum(k in s for s in near) >= 2 and is_title(words, force[n])

        gone = {i for i in keys[n] if running(i)}
        if removed is not None:
            removed.update("page number" if keys[n][i] == "#" else re.sub(r"\d+", "#", " ".join(lines[i].lower().split())) for i in gone)
        out.append("\n".join(row for i, row in enumerate(lines) if i not in gone))
    return out

def bookmarks(xml):
    """The outline stored in the PDF: exact titles, levels and pages. Empty when there is none."""
    start = xml.find("<outline>")
    found, level = [], 0
    for m in re.finditer(r'<outline>|</outline>|<item page="(\d+)">(.*?)</item>', xml[start:] if start >= 0 else "", re.S):
        if m.group(1):
            found.append((int(m.group(1)), min(level, 6), " ".join(html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).split())))
        else:
            level += 1 if m.group(0) == "<outline>" else -1
    return found if len(found) >= 3 else []


def plain(page):
    """In PDF text a leading # is a comment in some example and a row of dashes is a table, never Markdown."""
    return re.sub(r"(?m)^(?=#{1,6}\s|=+\s*$|-{3,}\s*$|`{3}|~{3})", " ", page)


def place_bookmarks(page, titles, lost=None):
    """Turn the lines that carry each title into a heading. A title may be wrapped over up to three lines."""
    lines, at = page.split("\n"), 0
    for level, title in titles:
        want, hit = re.sub(r"\W+", "", title.lower()), None
        for i in range(at, len(lines)):
            joined = ""
            for j in range(i, min(i + 3, len(lines))):
                joined += re.sub(r"\W+", "", lines[j].lower())
                if joined == want:
                    hit = (i, j)
                    break
                if not want.startswith(joined) or not joined:
                    break
            if hit:
                break
        if lost is not None and not hit:
            lost.append(title)
        i, j = hit or (at, at - 1)  # a title that is only in the outline goes before the text of its page
        lines[i:j + 1] = [f"{'#' * level} {title}"]
        at = i + 1
    return "\n".join(lines)


# Without an outline: a dotted number (3.2 Title) or a chapter word, alone on its line. A single number is
# usually a step in a list, so it does not count.
NUMBERED = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){1,3})\.?\s+([A-Z][^.!?;=]{2,75})$")
PART, CHAPTER_WORD = r"(?i:part|parte|partie|teil)", r"(?i:chapte[rekbh]|capitolo|cap[ií]tulo|kapitel|chapitre)"  # a text layer often misreads the last letter
OTHER, NUMERAL = r"(?i:appendix|appendice|anhang|section)", r"(?:\d+|[IVXLC]+|[A-Z]|(?i:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve))"
CHAPTER = re.compile(rf"^(?:{PART}|{CHAPTER_WORD}|{OTHER})\s+{NUMERAL}\b.{{0,75}}$")
BARE = re.compile(rf"^(?:{PART}|{CHAPTER_WORD}|{OTHER})(?:\s+{NUMERAL})?[.:]?$")
SMALL = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "of", "on", "or", "the", "to", "with"}
CONTENTS = re.compile(r"(?i)^(?:table of )?(?:contents|contenido|sommaire|sommario|indice|inhalt(?:sverzeichnis)?)\b[\W\d]*$")


def is_contents(page):
    """A page of the table of contents names chapters but starts none: text behind it would stand under the last one it names."""
    lines = [line.strip() for line in page.split("\n") if line.strip()]
    named = sum(bool(re.match(rf"(?:{PART}|{CHAPTER_WORD})\b", line)) and len(line.split()) < 14 for line in lines)
    return any(CONTENTS.match(line) for line in lines[:2]) or named >= 3 and sum(len(line.split()) for line in lines) < 60 * named


def is_name(line):
    """A line that can be the title below a bare `CHAPTER III.`: capitals, or a few words that mostly start with one."""
    words = re.findall(r"[^\W\d_]+", line)
    if not words or len(words) > 12 or CHAPTER.match(line) or BARE.match(line):
        return False
    letters = "".join(words)
    main = [w for w in words if w.lower() not in SMALL]
    return len(letters) > 2 and letters.isupper() or bool(main) and not re.search(r"[.,;:]$", line) and sum(w[0].isupper() for w in main) >= 0.6 * len(main) and words[0][0].isupper()


def wrapped(lines, i, least=42):
    """Whether the title in line i goes on in the next one: a short line that starts like a title, before a blank or a full line of text.

    The first line must be about as long as a title can be, or end in a word that ends no title. Otherwise the next line is content.
    """
    said = lines[i].strip()
    if i + 1 >= len(lines) or len(said) < least and not re.search(r"(?i)(?:[,(]|\b(?:and|or|of|for|to|the|an?|with|in|on|by|from|between|as))$", said):
        return False
    more, then = lines[i + 1].strip(), lines[i + 2].strip() if i + 2 < len(lines) else ""
    return bool(re.match(r"[A-Z(]", more)) and len(more) < 45 and len(more.split()) < 6 and not re.search(r"[.:;,]$", more) and (not then or len(then) > 60)


def chapter_at(lines, i):
    """(heading, index of its last line) for a chapter that starts at line i, or None. A text layer can put word, number and title on lines of their own."""
    said, end = lines[i].strip(), i

    def after(at):
        return next((j for j in range(at + 1, min(at + 4, len(lines))) if re.search(r"\w", lines[j])), None)

    if re.fullmatch(rf"{PART}|{CHAPTER_WORD}", said):
        j = after(end)
        if j is None or not re.fullmatch(rf"{NUMERAL}[.:]?", lines[j].strip()):
            return None
        said, end = f"{said} {lines[j].strip()}", j
    if not CHAPTER.match(said) or len(said.split()) > 13 or re.search(r"(\. ?){4,}|\s\d+$", said) and not BARE.match(said):
        return None
    wanted = 3 if BARE.match(said) else 2 if said.endswith(",") else 0
    while wanted and (end == i or not said.endswith(".") or BARE.match(said)):  # a full stop ends the title
        j = after(end)
        if j is None or not is_name(lines[j].strip()):
            break
        name = lines[j].strip()
        said, end, wanted = f"{said} {name}", j, wanted - 1 if name.isupper() else 0
    if end == i and wrapped(lines, i, least=26) and not BARE.match(said):  # chapter titles are set in larger letters
        said, end = f"{said} {lines[i + 1].strip()}", i + 1
    return said.rstrip(".") if end > i else said, end


def mark_headings(page):
    """PDF text has no heading marks. Chapter and numbered-section lines standing alone become headings."""
    if is_contents(page):
        return page
    lines, out, i = page.split("\n"), [], 0
    while i < len(lines):
        s = lines[i].strip()
        alone = i == 0 or not lines[i - 1].strip() or bool(out) and out[-1].startswith("# ")
        contents = re.search(r"(\. ?){4,}|\s\d+$", s)
        m, found = NUMBERED.match(s), chapter_at(lines, i) if alone else None
        if found:
            out.append(f"# {found[0]}")
            i = found[1]
        elif alone and not contents and m and len(s.split()) < 12:
            more = wrapped(lines, i)
            out.append("#" * min(6, 1 + m.group(1).count(".")) + f" {s}" + (f" {lines[i + 1].strip()}" if more else ""))
            i += more
        else:
            out.append(lines[i])
        i += 1
    return "\n".join(out)


def nest_parts(pages):
    """In a book with parts, a chapter stands under its part. Parts and appendices stay at the top."""
    if sum(bool(re.search(rf"(?m)^# {PART}\s", p)) for p in pages) < 2:
        return pages
    return [re.sub(rf"(?m)^(?=#{{1,5}} )(?!# (?:{PART}|(?i:appendix|appendice|anhang))\s)", "#", p) for p in pages]


TOP = re.compile(r"(\d{1,2})\.?\s+[A-Z][^.!?;=]{2,75}")
ROMAN = re.compile(r"[IVXLC]+\.\s+[^a-z]{4,75}")


def plain_titles(text):
    """Titles of a plain text file, such as a book of Gutenberg or an RFC. Without them a whole book was one section without a name (TRDD-A00W74ZD).

    A title is a paragraph of its own at the left margin. Four or more in a row are a list of contents. "1. Introduction" can be a step as well:
    it counts only in a file with titles like "1.1 Scope", and only while these numbers rise."""
    if re.search(r"(?m)^#{1,6} \S", text):
        return text
    parts, found = re.split(r"(\n[ \t]*\n\s*?(?=\S|[ \t]+\S|\Z))", text), {}
    for n in range(0, len(parts), 2):
        said = parts[n].strip("\n")
        if not said or said[0].isspace() or said.count("\n") > 2:
            continue
        one, marked = " ".join(said.split()), mark_headings(said).strip()
        if marked.startswith("#") and "\n" not in marked:
            found[n] = marked
        elif "\n" not in said and (TOP.fullmatch(one) or ROMAN.fullmatch(one)):
            found[n] = f"# {one}"
    tops = [int(m.group(1)) for n in found for m in [TOP.fullmatch(found[n][2:])] if m]
    if sum(bool(NUMBERED.match(t.lstrip("# "))) for t in found.values()) < 2 or any(a >= b for a, b in zip(tops, tops[1:])):
        found = {n: t for n, t in found.items() if not TOP.fullmatch(t[2:])}
    row = []
    for n in range(0, len(parts) + 2, 2):
        if n in found:
            row.append(n)
            continue
        if len(row) > 3:
            for one in row:
                del found[one]
        row = []
    return "".join(found.get(n, part) for n, part in enumerate(parts))


BROKEN = re.compile(r"(?<!\w)(\w+)([-\u00ad])\n([a-z]\w*)")


def join_broken_words(pages):
    """Join a word that a line end broke. Nearly all such breaks are between syllables, so the hyphen goes, unless the document shows a compound:
    "well-known" stands elsewhere, or "well" and "known" both stand alone and "wellknown" nowhere."""
    rest = [BROKEN.sub(" ", page).lower() for page in pages]  # the broken places are no evidence for their own halves
    words = {word for page in rest for word in re.findall(r"[^\W_]+", page)}
    compounds = {word for page in rest for word in re.findall(r"\w+(?:-\w+)+", page)}

    def joined(m):
        first, mark, second = m.groups()
        a, b = first.lower(), second.lower()
        compound = mark == "-" and a + b not in words and (f"{a}-{b}" in compounds or a in words and b in words)
        return f"{first}-{second}" if compound else first + second

    return [BROKEN.sub(joined, page) for page in pages]


def attached(path):
    """A note that names the files inside a PDF, such as the notebooks of a book: they are not read, and nothing said so."""
    if not shutil.which("pdfdetach"):
        return []
    try:
        names = re.findall(r"(?m)^\d+: (.+)$", run(["pdfdetach", "-list", "-enc", "UTF-8", str(path)], 60).stdout)
    except (OSError, subprocess.SubprocessError):
        return []
    more = f" and {len(names) - 5} more" if len(names) > 5 else ""
    return [f"files attached to this PDF, not read: {', '.join(names[:5])}{more}; take out what matters with pdfdetach and add it"] if names else []


def pdftotext():
    """Git for Windows puts its own, that of Xpdf, first on the PATH: one that lies beside pdftohtml is that of Poppler."""
    html = shutil.which("pdftohtml")
    near = html and shutil.which("pdftotext", path=str(Path(html).parent))
    return near if near and near != shutil.which("pdftotext") else "pdftotext"


def from_pdf(path, lang="eng", ocr=True, cache=None):
    flags = attached(path)
    if shutil.which("pdftotext"):
        # Poppler joins the words that a line end broke and drops the hyphen also of "well-known". A newer one can be told to leave them.
        r = run([pdftotext(), "-remove-hyphens", "none", "-enc", "UTF-8", str(path), "-"], 300)
        if r.returncode:  # an older one does not know the option
            xpdf = "xpdf" in "".join(filter(None, (r.stdout, r.stderr))).lower()  # Git for Windows brings this one: it writes a paragraph as one line, unless it is told to leave it
            r = run([pdftotext(), *["-raw"] * xpdf, "-enc", "UTF-8", str(path), "-"], 300)
            if xpdf:
                flags.append("read with the pdftotext of Xpdf, which gives no layout of code and tables; Poppler does")
        if r.returncode:
            raise Unreadable(f"pdftotext: {r.stderr.strip()[:160] or r.returncode}")
        pages = r.stdout.split("\f")
        if pages and not pages[-1].strip():
            pages.pop()
    else:
        try:
            import pypdf
        except ImportError as e:
            raise Unreadable("needs pdftotext (poppler) or the pypdf package") from e
        pages = [(p.extract_text() or "") for p in pypdf.PdfReader(str(path)).pages]
    bare, stamps = without_stamps(pages, path, flags)
    thin = [i for i, p in enumerate(bare) if solid(p) < SCANNED_BELOW]
    problem = ""
    tools = shutil.which("tesseract") and shutil.which("pdftoppm")
    unknown = lacking(lang) if thin and ocr and tools else []
    if unknown:
        problem = f"tesseract has no data for the language {', '.join(unknown)}; install it, or ingest with another --lang"
        flags.append(Passing(problem))
    elif thin and ocr and tools:
        texts, failed, untried, error = ocr_pages(path, thin, lang, cache)  # one page that the tools cannot draw or read must not cost the book
        whole, texts = [*pages], {i: unstamped(t, stamps) for i, t in texts.items()}
        read = [i for i in texts if solid(texts[i]) > solid(bare[i])]
        for i in read:
            bare[i] = texts[i]
        for i in texts:  # OCR has seen these, so a stamp need not stand in for the text any more
            pages[i] = bare[i]
        once = repeated_once(whole, pages, stamps)
        if once:
            flags.append(f"stands on most pages, so each wording was kept once only: {'; '.join(once[:3])}" + (f"; and {len(once) - 3} more" if len(once) > 3 else ""))
        if failed:
            problem = (f"OCR failed on page {', '.join(str(i + 1) for i in failed[:20])}{' and others' if len(failed) > 20 else ''} ({error})"
                       + (f"; gave up, {untried} more pages without text were not tried" if untried else "") + f". Ingest again when {'the machine is less busy' if error == 'no answer in time' else 'this is solved'}: pages that were read are kept")
            flags.append(Passing(problem))
        read = [i for i in read if says_something(pages[i])]
        if read:
            flags.append(f"ocr:{len(read)} pages")
        thin = [i for i in thin if i not in read]
    # A short page can still say something: only one without words is empty. Blank pages are normal in books; many unreadable pages mean a scan that needs OCR.
    empty = [i for i in thin if not says_something(bare[i])]
    if empty:
        flags.append(f"empty:{len(empty)} of {len(pages)} pages")
    # Pages of one or two words each are a text; the same words on every page are a stamp on a scan.
    own = {re.sub(r"[\W\d]+", " ", p) for p in bare if re.search(r"[^\W\d_]{2,}", p)}
    looked = ocr and tools and not problem  # then OCR has seen the pages, and there is no more on them
    if pages and len(empty) == len(pages) and (len(own) * 2 <= len(pages) or not looked and pictured(path)):
        raise Unreadable(problem or ("hardly any" if own else "no") + " text on any page, and OCR is " + ("switched off" if not ocr else "not possible: a scanned PDF needs tesseract and pdftoppm" if not tools else "of no help: it found none either"))
    pages = [plain(p) for p in pages]
    titles, lost, removed = {}, [], Counter()
    try:
        xml = drawn(path)
    except (OSError, subprocess.SubprocessError):  # headings and layout are worth less than the text
        xml, blocks = "", []
        flags.append(Passing("the outline, code and tables could not be read in time"))
    else:
        pages, blocks, said = layout(xml, pages)
        flags += said
    for page, level, title in bookmarks(xml):
        titles.setdefault(page, []).append((level, title))
    if titles:
        pages = [place_bookmarks(p, titles.get(n, []), lost) for n, p in enumerate(pages, 1)]
    pages = drop_running_lines(pages, titles, removed)
    pages = join_broken_words(pages)
    if not titles:
        flags.append("no outline: headings guessed")
        pages = nest_parts([mark_headings(p) for p in pages])
    if lost:
        flags.append(f"{len(lost)} of {sum(map(len, titles.values()))} outline titles not found in the text, placed by page")
    if removed:
        flags.append(f"{sum(removed.values())} header or footer lines removed, for example " + "; ".join(f"\"{k}\" x{n}" for k, n in removed.most_common(4)))
    return "\f".join(put_back(p, blocks) for p in pages), flags


# ---------------------------------------------------------------- reStructuredText

RULE = re.compile(r"([=~^\"'`*+#-])\1+\s*$")


def rst_headings(text):
    """Write the titles of reStructuredText as Markdown headings. There a title stands on a line of signs, or between two; the first kind in the file is the top level."""
    lines, out, kinds, i = text.split("\n"), [], [], 0

    def under(at, title):
        """The sign of a line that is long enough for the title above it."""
        rule = lines[at].rstrip() if at < len(lines) and RULE.match(lines[at]) else ""
        return rule[:1] if title and len(rule) >= min(len(title), 4) else ""

    while i < len(lines):
        first = not out or not out[-1].strip() or out[-1].startswith("#")  # a title begins a paragraph
        for lead in (1, 0):
            title = lines[i + lead].strip() if first and i + lead < len(lines) and (lead or not lines[i][:1].isspace()) else ""
            sign = under(i + lead + 1, title)
            if sign and (not lead or lines[i].rstrip() == lines[i + 2].rstrip()):
                if (sign, lead) not in kinds:
                    kinds.append((sign, lead))
                out.append("#" * min(6, kinds.index((sign, lead)) + 1) + " " + title)
                i += lead + 2
                break
        else:
            out.append(lines[i])
            i += 1
    return "\n".join(out)


# ---------------------------------------------------------------- dispatch

STATED = re.compile(rb"""(?i)<meta[^>]{0,300}?charset\s*=\s*["']?\s*([\w:.-]+)|<\?xml[^>]{0,200}?encoding\s*=\s*["']([\w:.-]+)|\A@charset\s+["']([\w:.-]+)"""
                    rb"""|\A(?:[^\n]*\n)?[ \t\f]*#[^\n]*?coding[:=][ \t]*([\w.-]+)""")
# Files say the name of an older set and use the letters of its successor.
WIDER = {"shift_jis": "cp932", "gb2312": "gb18030", "gbk": "gb18030", "euc_kr": "cp949", "big5": "big5hkscs", "iso8859-1": "cp1252", "ascii": "cp1252", "iso8859-9": "cp1254", "tis-620": "cp874"}
WESTERN = {"cp1252", "cp1254"}
BYTES = re.compile(rb"[\x80-\xff]{4,8}")


def encoding(name):
    """What Python calls an encoding that a file or a server names, or None. Only sets of letters count: a file may not choose how else it is taken apart."""
    try:
        code = codecs.lookup(re.sub(r"(?i)^x-", "", name)).name
    except (LookupError, ValueError):
        return None
    return WIDER.get(code, code) if re.match(r"cp\d|iso8859|iso2022|koi8|euc_|gb|big5|shift_jis|mac-|johab|ascii|tis", code) else None


def not_western(data):
    """Whether bytes are text in letters that Western European files do not hold: there a letter beyond ASCII stands alone, elsewhere they form whole words.

    Tried with the interface texts of macOS, 40 in a file, each language in its old encodings: 0 of 15697 files in 21 of them with Latin letters were taken for
    another kind, and 9093 of 9096 in 11 others were found. With 3 texts in a file it was 29 of 209147, and 120560 of 121185.
    """
    high, words = len(re.findall(rb"[\x80-\xff]", data)), sum(len(r) for r in BYTES.findall(data) if len(set(r)) > len(r) // 2)
    return words > 0.2 * high and words > 0.05 * len(re.findall(rb"[A-Za-z]", data))


def valid(data):
    """Whether bytes are UTF-8, but for a letter that is cut off at the end."""
    try:
        codecs.getincrementaldecoder("utf-8")().decode(data)
    except UnicodeDecodeError:
        return False
    return True


def looks_rst(text):
    """Whether a file whose name does not tell is reStructuredText: it has a directive, or each row of ~ or ^ stands under a title of its length.

    Such a row would open a code block. In Markdown the row that opens one has no title of its length above it.
    """
    if re.search(r"(?m)^\.\. [\w-]+::", text):
        return True
    lines = [line.rstrip() for line in text.split("\n")]
    rows = [i for i, line in enumerate(lines) if re.match(r"(~{4,}|\^{4,})$", line)]
    return bool(rows) and all(i and len(lines[i - 1]) == len(lines[i]) and not RULE.match(lines[i - 1])
                              and (i < 2 or not lines[i - 2]) and (i + 1 == len(lines) or not lines[i + 1]) for i in rows)


def fenced(lang, lines):
    code = "\n".join(lines)
    fence = "`" * max(3, 1 + max(map(len, re.findall(r"`+", code)), default=0))
    return f"{fence}{lang}\n{code}\n{fence}"


def marked_up(text, opens, title):
    """Write the titles and code blocks of another markup as Markdown.

    `opens(line)` is None, or (what ends the block, what becomes of its lines). `title(line)` is None, (depth, title, what else stands on the line), or another line in place of this one.
    The depths that occur become the levels, so that no level is left out.
    """
    out, titles, block = [], {}, None
    for line in text.split("\n"):
        if block:
            ends, write, lines = block
            if ends(line):
                out.append(write(lines[1:]))
                block = None
            else:
                lines.append(line)
            continue
        found = opens(line)
        if found:
            block = (*found, [line])
            continue
        heading = title(line)
        if isinstance(heading, str):  # a line that must not be read as a title
            line = heading
        elif heading:
            titles[len(out)] = heading
        out.append(line)
    if block:  # it never ended, so it was none
        out += block[2]
    depths = sorted({depth for depth, _, _ in titles.values()})
    for at, (depth, name, rest) in titles.items():
        out[at] = "#" * min(6, depths.index(depth) + 1) + " " + name + (f"\n{rest.strip()}" if rest.strip() else "")
    return "\n".join(out)


UNDERLINED = "=-~^+"  # one sign for each level of a title


def adoc_titles(text):
    """Titles that are underlined, as in the manual of Git, in the form with signs before them. Below any other line a row of dashes opens a listing."""
    lines, out, ends, i = text.split("\n"), [], "", 0
    while i < len(lines):
        line, below = lines[i].rstrip(), lines[i + 1].rstrip() if i + 1 < len(lines) else ""
        if ends:
            ends = "" if line == ends else ends
        elif re.fullmatch(r"([=\-~^+])\1{2,}", below) and abs(len(line) - len(below)) < 2 and re.match(r"[\w`'\"(]", line) and (not i or not lines[i - 1].strip() or lines[i - 1].startswith("[")):
            out.append("=" * (UNDERLINED.index(below[0]) + 1) + " " + line)
            i += 2
            continue
        elif re.fullmatch(r"(-|\.|/|\+)\1{3,}", line):
            ends = line
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def adoc_headings(text):
    lang, text = [""], adoc_titles(text)

    def opens(line):
        source = re.match(r"\[source\s*,\s*([\w+-]+)", line)
        if source or not line.strip():
            lang[0] = source[1] if source else ""
        mark = line.rstrip()
        if re.match(r"(-{4,}|\.{4,})$", mark):
            said, lang[0] = lang[0], ""
            return (lambda end: end.rstrip() == mark), (lambda lines: fenced(said, lines))
        if re.match(r"/{4,}$", mark):  # a comment: no reader sees it, and the gate treats it as one
            return (lambda end: end.rstrip() == mark), (lambda lines: "\n".join(["<!--", *lines, "-->"]))

    def title(line):
        m = re.match(r"(={1,6})[ \t]+(\S.*)", line)
        return m and (len(m[1]), m[2].rstrip(), "")

    return marked_up(text, opens, title)


def org_headings(text):
    def opens(line):
        m = re.match(r"(?i)\s*#\+begin_(src|example)\b[ \t]*([\w+-]*)", line)
        if m:
            end = re.compile(rf"(?i)\s*#\+end_{m[1]}\b")
            return end.match, lambda lines: fenced(m[2], lines)

    def title(line):
        if re.match(r"#(\s|$)", line):
            return " " + line  # a comment of org, which Markdown would read as a title
        m = re.match(r"(\*+)[ \t]+(\S.*)", line)
        return m and (len(m[1]), m[2].rstrip(), "")

    return marked_up(text, opens, title)


TEX_LEVELS = ["part", "chapter", "section", "subsection", "subsubsection", "paragraph"]
TEX_TITLE = re.compile(rf"[ \t]*\\({'|'.join(TEX_LEVELS)})\*?(?:\[[^\]]*\])?\{{((?:[^{{}}]|\{{[^{{}}]*\}})*)\}}(.*)")


def tex_headings(text):
    def opens(line):
        m = re.match(r"[ \t]*\\begin\{(verbatim|lstlisting|minted)\*?\}", line)
        if m:
            end = f"\\end{{{m[1]}"
            return (lambda last: last.lstrip().startswith(end)), (lambda lines: fenced("", lines))

    def title(line):
        m = TEX_TITLE.match(line)
        return m and m[2].strip() and (TEX_LEVELS.index(m[1]), " ".join(m[2].split()), m[3])

    return marked_up(text, opens, title)


MARKUP = {**dict.fromkeys(ASCIIDOC, adoc_headings), ".org": org_headings, ".tex": tex_headings}


def text_of(path):
    """(text, what may be missing from it) of a file in a plugin, for a check that must overlook nothing. The text is None if the file holds none.

    The ending decides first: otherwise one stray byte would hide a skill or a script. Zero bytes are taken out, so what stands around them is read,
    also in UTF-16 without its mark, where the letters of English come out right and those of other scripts do not.
    """
    with path.open("rb") as f:
        head = f.read(8192)
        code = "utf-16" if head[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8"
        zeros = [head[side::2].count(0) / max(1, len(head) // 2) for side in (0, 1)]
        if code == "utf-8" and max(zeros) > 0.7 and min(zeros) < 0.05:  # of each two bytes of plain English one is zero, always the same one
            code = "utf-16-le" if zeros[1] > zeros[0] else "utf-16-be"
        if code == "utf-8" and path.suffix.lower() not in SHIPPED_TEXT:
            strange = len(head) - len(head.translate(None, UNPRINTED))
            if head.startswith(b"%PDF") or strange > max(8, len(head) * 0.02) or b"\0" in head and not valid(head):
                return None, ""
        text, more = (head + f.read(max(0, SEARCHED - len(head)))).decode(code, "replace"), f.read(1)
    if more:
        return text.replace("\0", ""), f"a very long text, of which only the first {SEARCHED // 1_000_000} MB were read"
    return text.replace("\0", ""), "holds zero bytes: it is damaged or not written in UTF-8, so something in it can be overlooked" if "\0" in text else ""


def endings(paths):
    """Files counted by their ending, for a line that names what was not read: `2 .png, 1 without ending`."""
    counted = Counter(p.suffix.lower() for p in paths)
    return ", ".join(f"{counted[end]} {end or 'without ending'}" for end in sorted(counted, key=lambda end: (-counted[end], end)))


def decode(data):
    """(text, notes) of a text file. One damaged spot does not make UTF-8 another encoding: read as such, every letter with an accent would be wrong."""
    found = STATED.search(data[:8192])
    code = encoding(next(filter(None, found.groups())).decode("latin-1")) if found else None
    if b"\x1b$" in data:  # Japanese for mail: these files are valid ASCII, so nothing else would show it
        try:
            return data.decode(code if code and code.startswith("iso2022") else "iso2022_jp"), []
        except UnicodeDecodeError:
            pass
    wide = data.startswith((b"\xff\xfe", b"\xfe\xff"))
    try:
        return data.decode("utf-16" if wide else "utf-8-sig"), []
    except UnicodeDecodeError:
        text = data.decode("utf-16" if wide else "utf-8-sig", "replace")

    def judged(text):
        """At least as many letters beyond ASCII must come out right as wrong."""
        lost = text.count("\ufffd")
        return [f"damaged characters: {lost}, shown as \ufffd"] if lost else [], sum(c > "\x7f" for c in text) >= 2 * lost

    notes, good = judged(text)
    if wide or good:
        return text, notes
    if code and code not in WESTERN:
        text = data.decode(code, "replace")
        notes, good = judged(text)
        if good:
            return text, notes
    if not_western(data):  # many programs write "Western" into every page
        raise Unreadable("the encoding is unknown and not Western European; make a copy in UTF-8 (iconv -f SHIFT_JIS -t UTF-8, or whatever it is) and add that")
    text = data.decode(code if code in WESTERN else "cp1252", "replace")
    notes = judged(text)[0]
    if code not in WESTERN and re.search(r"[^\W\d_a-zA-Z]", text):
        notes.append("the encoding is not stated; read as Western European (cp1252), so letters with accents may be wrong")
    return text, notes


def true_ending(path):
    """The ending that the content of a file has by its first bytes, or "" for one that they do not show."""
    with path.open("rb") as f:
        head = f.read(1024)
    if head.startswith(b"%PDF-"):
        return ".pdf"
    if head.startswith(b"{\\rtf"):
        return ".rtf"
    if re.match(rb"(?i)(?:\xef\xbb\xbf)?\s*(?:<\?xml[^>]*>\s*)?(?:<!doctype html|<html[\s>])", head):
        return ".html"
    if head.startswith(b"PK\x03\x04"):
        try:
            with zipfile.ZipFile(path) as z:
                names = set(z.namelist())
                kind = z.open("mimetype").read(80) if "mimetype" in names else b""
        except (zipfile.BadZipFile, OSError, RuntimeError, NotImplementedError):
            return ""
        known = {b"application/epub+zip": ".epub", b"application/vnd.oasis.opendocument.text": ".odt"}
        inside = {"word/document.xml": ".docx", "ppt/presentation.xml": ".pptx", "xl/workbook.xml": ".xlsx"}
        return known.get(kind.strip()) or next((end for name, end in inside.items() if name in names), "")
    if head and b"\0" not in head and path.suffix.lower() in EBOOKS:  # .lit is also literate source code and .prc SQL or settings; the head of an e-book is never without zeros
        return ".txt"
    return ""


CODE_CHAIN = re.compile(r"(?<!`)`(?:[^`\n]+(?:``)+)+[^`\n]+`(?!`)")


def convert(path, lang="eng", ocr=True, cache=None):
    """Return (text, flags). Raises Unreadable when the file holds something this machine cannot read."""
    path = Path(path)
    ext = path.suffix.lower()
    real = true_ending(path) if ext in READABLE and ext not in CODE else ""
    if real == ".rtf" and ext in OLD_OFFICE and not shutil.which("pandoc"):
        real = ""  # the reader of Word files can read it, and that of RTF cannot here
    if real and real != (".html" if ext in HTML else f".{OFFICE.get(ext, ext[1:])}"):  # a page saved as .txt came with all its tags, and a PDF as .txt not at all
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / f"a{real}"
            shutil.copyfile(path, copy)
            text, notes = convert(copy, lang, ocr, cache)
        return text, [f"its ending is {ext or 'missing'}, but it is a {real} file and was read as one", *notes]
    if ext == ".pdf":
        return from_pdf(path, lang, ocr, cache)
    reader = from_old if ext in OLD_OFFICE or ext in EBOOKS else ZIPPED.get(OFFICE.get(ext, ext[1:]))
    if reader:
        try:
            return reader(path)
        except RecursionError as e:
            raise Unreadable("its tables or boxes stand inside each other too deeply") from e
    if ext in PANDOC:
        if not shutil.which("pandoc"):
            raise Unreadable(f"{ext} needs pandoc")
        with tempfile.TemporaryDirectory() as tmp:
            source = path
            if ext == ".rtf":  # pandoc knows no code pages
                source = Path(tmp) / "a.rtf"
                source.write_bytes(unicode_rtf(path.read_bytes()))
            elif ext == ".textile":  # pandoc makes a paragraph of code whose language is named
                source = Path(tmp) / "a.textile"
                source.write_bytes(re.sub(rb"(?m)^bc\([^()\n]*\)(\.\.?) ", rb"bc\1 ", path.read_bytes()))
            r = run(["pandoc", "--sandbox", "-f", PANDOC[ext], "-t", "gfm", "--wrap=none", str(source)], 300)
        if r.returncode:
            raise Unreadable(f"pandoc: {r.stderr.strip().replace(str(source), path.name)[:160]}")
        said = re.sub(r'(?m)^(#{1,6} )(?:<span id="[^"\n]*"></span>)+|^<span id="[^"\n]*"></span>\n\n', r"\1", r.stdout)  # a target of links is no part of a title
        # Each run of a font of one width is code of its own to pandoc: `VAC``UUM` is one word.
        return CODE_CHAIN.sub(lambda m: f"`{m.group().replace('`', '')}`", said) if ext == ".rtf" else said, []
    if path.stat().st_size > MAX_TEXT:
        raise Unreadable(f"a text file over {MAX_TEXT // (1024 * 1024)} MB; split it into smaller files")
    data = path.read_bytes()
    if ext in MAILS:
        return from_mail(data)
    if ext == ".asc" and data.lstrip().startswith(b"-----BEGIN PGP"):
        raise Unreadable("a signature or a key of PGP, not a text")
    if b"\0" in data[:8192] and not data.startswith((b"\xff\xfe", b"\xfe\xff")):
        raise Unreadable("binary file")
    text, notes = decode(data)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if ext in HTML:
        said = []
        return from_html(text, notes=said), notes + said
    if ext == ".ipynb":
        text, more = from_ipynb(text)
        return text, notes + more
    if ext in (".srt", ".vtt"):
        return from_subtitles(text), notes
    if ext in CODE:
        fence = "`" * max(3, 1 + max((len(m) for m in re.findall(r"`+", text)), default=0))
        return f"{fence}{CODE[ext]}\n{text.rstrip()}\n{fence}", notes
    if ext == ".rst" or path.name.lower().endswith(".rst.txt") or ext in ("", ".txt") and looks_rst(text):
        return rst_headings(text), notes
    if ext in MARKUP:
        return MARKUP[ext](text), notes
    if ext == ".txt":
        return plain_titles(text), notes
    if ext in TEXT:
        return text, notes
    raise Unreadable(f"no reader for {ext} files")
