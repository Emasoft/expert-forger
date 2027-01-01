"""Recognise licences. What is not recognised as a whole name counts as unknown, and unknown means: ideas only, in new words."""
import html
import os
import re
from pathlib import Path

from .convert import CODE, DOCUMENTS, EBOOKS, OFFICE, OLD_OFFICE
from .core import frontmatter

# Whole names after normalisation. A word inside a sentence ("not public domain", "MIT. Note to the reader: ...") never matches.
NAMES = [("MIT", r"mit(-0| no attribution)?|expat"), ("Apache-2.0", r"apache( software)?([ -]?2(\.0)?)?"),
         ("BSD", r"((new|modified|simplified|[0234][ -]clause) )?bsd([ -][0234]([ -]clause)?)?"), ("ISC", "isc"), ("Unlicense", "unlicense"),
         ("CC0-1.0", r"(cc0|cc zero|creative commons zero)([ -]?1\.0)?( universal)?"), ("Public-Domain", r"public[ -]domain"),
         ("MPL-2.0", r"mpl([ -]?2\.0)?|mozilla public([ -]?2\.0)?"), ("PostgreSQL", "postgresql"), ("Zlib", "zlib"), ("BSL-1.0", r"bsl[ -]?1\.0|boost software([ -]?1\.0)?"),
         ("PSF-2.0", r"psf([ -]?2\.0)?|python software foundation"), ("own", "own|my own|mine"),
         ("AGPL-3.0", r"(gnu )?agpl([ -]?v?3(\.0)?)?.*|gnu affero.*"), ("LGPL", r"(gnu )?lgpl.*|gnu lesser.*"), ("GPL", r"(gnu )?gpl.*|gnu general public.*")]
QUOTABLE = {"MIT", "Apache-2.0", "BSD", "ISC", "Unlicense", "CC0-1.0", "Public-Domain", "MPL-2.0", "PostgreSQL", "Zlib", "BSL-1.0", "PSF-2.0", "own", "CC-BY", "CC-BY-SA"}
CC = re.compile(r"(?:cc|creative commons)[ -]*(?:by|attribution)((?:[ -]*(?:nc|nd|sa|noncommercial|non-commercial|noderivs?|noderivatives|sharealike))*)(?:[ -]*\d(?:\.\d)?)?")
# Titles and first sentences of licence texts, most restrictive first where one name contains another.
TEXTS = [("unknown", r"proprietary|commons clause|do not (copy|distribute)|may not be (copied|reproduced|distributed)|source[- ]available"),
         ("CC-BY-NC", r"Attribution-NonCommercial"), ("CC-BY-ND", r"Attribution-NoDeriv"), ("CC-BY-SA-4.0", r"Attribution-ShareAlike"),
         ("CC-BY-4.0", r"Creative Commons Attribution \d|Attribution 4\.0 International"), ("CC0-1.0", r"CC0 1\.0|CC0 Universal"),
         ("Apache-2.0", r"Apache License\s*,?\s*Version 2\.0"), ("MIT", r"\bMIT License|Permission is hereby granted, free of charge"),
         ("AGPL-3.0", r"GNU AFFERO"), ("LGPL-3.0", r"GNU LESSER"), ("GPL-3.0", r"GNU GENERAL PUBLIC"), ("MPL-2.0", r"Mozilla Public License"),
         ("Unlicense", r"This is free and unencumbered"), ("BSD-3-Clause", r"Redistribution and use in source and binary forms"), ("ISC", r"\bISC License")]
BOUGHT = {".pdf", ".epub", ".odt", ".fb2"} | set(OFFICE) | set(OLD_OFFICE) | EBOOKS  # a book does not take the licence of its folder
# What a published book says of itself near its start, for a book that the ending of its file does not give away. An ISBN, or else a
# reserved right or the copyright line of a publisher in a text that names no open licence: a company that writes software can be called
# Media too. Lower case "all rights reserved" is mostly prose.
NEAR = 10_000  # characters; the list of sources of a paper stands at its end
ISBN = re.compile(r"\bISBN(?:-1[03])?\b[\s*]{0,40}(?:\([^)\n]{0,30}\)\s{0,40})?(?:[:#][\s*]{0,40})?((?:97[89][ -]?)?\d(?:[ -]?\d){8}[ -]?[\dXx])\b")
RESERVED = re.compile(r"All [Rr]ights [Rr]eserved|ALL RIGHTS RESERVED")
GRANT = re.compile(r"Redistribution and use|Permission (?:is hereby granted|is granted to|to use, copy)|Apache License"
                   r"|\b(?:MIT|ISC|BSD(?:-style)?|Mozilla Public)\s+[Ll]icen[sc]e\b")  # the header of a source file breaks the line anywhere
# A copyright line: the mark, then the name with the year before or after it. The name is a run of capitalised words, so that prose such as
# "(c) since 2023 use the Media queries API" is none. A word like Press needs a name before it, a known house does not.
YEAR = r"(?:19|20)\d\d(?:[ \t]*[-–,][ \t]*(?:19|20)?\d\d)*"
WORD = r"[A-Z][\w'’&.-]*,?[ \t]+(?:(?:of|and|&|the|for)[ \t]+)?"
HOUSE = r"(?:Press|Publishing|Publications|Publishers|Books|Media|Education)"
KNOWN = r"(?:Wiley|Springer|Apress|Addison-Wesley|Manning|Packt)"
PUBLISHER = re.compile(rf"(?:©|\([Cc]\)|Copyright|COPYRIGHT)(?:[ \t]*(?:©|\([Cc]\)))?[ \t]*(?:"
                       rf"{YEAR}[ \t.,]*(?:(?:by|the)[ \t]+)*(?:(?:{WORD}){{1,6}}{HOUSE}|(?:{WORD}){{0,6}}{KNOWN})\b|"
                       rf"(?:(?:by|the)[ \t]+)*(?:(?:{WORD}){{1,6}}{HOUSE}|(?:{WORD}){{0,6}}{KNOWN})\b[^\n\d]{{0,30}}?\b(?:19|20)\d\d\b)")
MODES = ("verbatim", "summarize", "forbidden")  # from free to strict
IMAGES = {".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}


def recognise(name):
    """The licence that this name stands for, or None."""
    text = re.sub(r"\([^)]*\)", " ", (name or "").lower()).replace("_", " ")
    text = re.sub(r"\b(the|licen[sc]ed?|version|international|unported|only|under)\b", " ", text)
    text = " ".join(re.sub(r"\bv(?=\d)", "", text).split()).strip(" .,;-")
    m = CC.fullmatch(text)
    if m:
        parts = re.sub(r"[ -]", "", m.group(1))
        return "CC-BY" + ("-NC" if "nc" in parts or "commercial" in parts else "") + ("-ND" if "nd" in parts or "deriv" in parts else "") + ("-SA" if "sa" in parts or "share" in parts else "")
    return next((spdx for spdx, pat in NAMES if re.fullmatch(pat, text)), None)


def names(licence):
    """`A OR B AND C` as [[A], [B, C]], each a recognised name or None."""
    text = re.sub(r",\s*(?=version|v?\d)", " ", licence or "", flags=re.I)
    return [[recognise(p) for p in re.split(r"\s+and\s+|\s*[&+,]\s*", choice, flags=re.I)] for choice in re.split(r"\s+or\s+|\s+/\s+", text, flags=re.I)]


def reuse_mode(licence):
    """verbatim: may be quoted with attribution. summarize: ideas only, in new words. Unknown means summarize."""
    if re.search(r"no[- ]?ai\b|no[- ]?scrap", (licence or "").lower()):
        return "forbidden"
    return "verbatim" if any(all(p in QUOTABLE for p in choice) for choice in names(licence)) else "summarize"


def words_of(f):
    """The text of a file, or nothing if it may not be read: a licence that nobody can read is an unknown one."""
    try:
        return f.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def isbn(number):
    """Whether the check digit of an ISBN is right: an order number is none."""
    d = [10 if c in "Xx" else int(c) for c in number if c not in " -"]
    if len(d) == 10:
        return not sum((10 - i) * v for i, v in enumerate(d)) % 11
    return not sum(v * (3 if i % 2 else 1) for i, v in enumerate(d)) % 10


def published(path):
    """Whether the start of a text file shows the signs of a published book. A file that states a licence is none."""
    if path.suffix.lower() not in DOCUMENTS - BOUGHT or is_licence(path.name) or not path.is_file():
        return False
    try:
        with path.open(encoding="utf-8", errors="replace") as f:
            text = f.read(4 * NEAR)
    except OSError:
        return False
    if path.suffix.lower() in (".html", ".htm", ".xhtml"):
        text = html.unescape(re.sub(r"(?is)<(script|style)\b.*?</\1>|<[^<>]*>", " ", text))
    text = text[:NEAR]
    return any(isbn(m.group(1)) for m in ISBN.finditer(text)) or bool(not GRANT.search(text) and (RESERVED.search(text) or PUBLISHER.search(text)))


def a_book(path):
    """By its ending or by what it says of itself."""
    return path.is_file() and path.suffix.lower() in BOUGHT or published(path)


def is_licence(name):
    """Whether a file of this name states a licence. LICENSE-MIT and LICENSE_NOTICE.md do; licence.py and the badge license.svg do not."""
    return bool(re.match(r"[Ll][Ii][Cc][Ee][Nn][SsCc][Ee]|COPYING", name)) and Path(name).suffix.lower() not in {*CODE, *IMAGES}


def licence_file(folder):
    """The licence of a LICENSE file directly in this folder: its name, "unknown" if nobody can tell, "" without a file."""
    try:
        with os.scandir(folder) as names:  # once: a folder can hold 300,000 of them
            files = sorted(Path(n.path) for n in names if is_licence(n.name))
    except OSError:  # it is gone, or may not be read
        return ""
    for f in files:
        if f.is_file():
            head = words_of(f)[:3000]
            return next((name for name, pat in TEXTS if re.search(pat, head, re.I)), "unknown")
    return ""


def stated(own, look=licence_file):
    """The licence that a Markdown file names in its own header; "" if it names none."""
    if own.suffix.lower() != ".md" or not own.is_file():
        return ""
    if not os.access(own, os.R_OK):  # it may say that it is closed, whatever stands around it
        return "unknown"
    field = frontmatter(words_of(own))[0].get("license", "")
    if not field:
        return ""
    mode, known = reuse_mode(field), [k for choice in names(field) for k in choice]
    if mode == "forbidden":
        return "no-AI terms"
    # Names of ours, never the words of the source: they are printed and published.
    if mode == "verbatim":
        return " / ".join(k for k in known if k)
    if any(known):
        return next((k for k in known if k and k not in QUOTABLE), "unknown")
    return "unknown" if re.search(TEXTS[0][1] + "|all rights reserved", field, re.I) else look(own.parent) or "unknown"


def detect(path, look=licence_file):
    """What the source says about itself, else the nearest LICENSE file up to the root of its repository.

    The nearest statement decides even when it is not understood: a closed skill in an open repository stays closed.
    `look` can remember its answers when many sources lie side by side.
    """
    path = Path(path)
    own = path / "SKILL.md" if path.is_dir() else path
    folder = path if path.is_dir() else path.parent
    said = stated(own, look)
    if said:
        return said
    if own.suffix.lower() in BOUGHT or published(path):  # a folder is no book, whatever its SKILL.md cites
        return "unknown"
    for up in [folder, *list(folder.resolve().parents)[:8]]:
        if up == Path.home() or up == Path(up.anchor):
            break
        found = look(up)
        if found:
            return found
        if (up / ".git").exists():
            break
    return "unknown"


def of_file(path, own=False):
    """What one file allows, whatever stands around it: the header of a Markdown file, "unknown" for a book unless it is the user's own, "" if it says nothing."""
    if own:
        return stated(path)
    return "unknown" if path.suffix.lower() in BOUGHT else stated(path) or ("unknown" if published(path) else "")


def parts(root, licence, copy):
    """What allows less than the source as a whole: {folder or file: licence}. Only what is in the copy counts.

    A folder speaks through its SKILL.md or its LICENSE file, a Markdown file through its own header. A book takes no licence from around it, unless all of the source is the user's own.
    What a folder already covers is not named again.
    """
    root, copy, out, own = Path(root), Path(copy), {}, recognise(licence) == "own"

    def strict(lic):
        return MODES.index(reuse_mode(lic))

    for folder, dirs, files in os.walk(root):
        here = Path(folder)
        rel = here.relative_to(root)
        dirs[:] = sorted(d for d in dirs if (copy / rel / d).is_dir())
        said = [] if here == root else [(rel, stated(here / "SKILL.md") or licence_file(here))]
        said += [(rel / f, of_file(here / f, own)) for f in files if f != "SKILL.md" and (copy / rel / f).is_file()]
        for part, lic in said:
            if lic and strict(lic) > max(strict(x) for x in [licence, *(out[p.as_posix()] for p in part.parents if p.as_posix() in out)]):
                out[part.as_posix()] = lic
    return dict(sorted(out.items()))


def rule_for(rel, source, path):
    """(how one file of a source may be used, the licence that says so): the strictest of what the source, the folders on the way and the file say.

    The file is asked again, because a source that an earlier version added has no word on its files. If the source is this file, what was said of the source was said of it.
    """
    said = [lic for part, lic in source.get("parts", {}).items() if rel == part or rel.startswith(part + "/")]
    if not source.get("alone", Path(source.get("origin", "")).suffix.lower() == path.suffix.lower()):  # an older row does not say whether it was one file, but its address does
        said.append(of_file(path, recognise(source.get("license")) == "own"))
    return max([(source["reuse"], source.get("license", "")), *((reuse_mode(lic), lic) for lic in said if lic)], key=lambda s: MODES.index(s[0]))


def exceptions(parts, licences=True):
    """The stricter parts of a source in words, at most eight names of each kind."""
    out = []
    for mode, words in (("summarize", "in new words only"), ("forbidden", "not used")):
        found = [f"{p} ({lic[:60]})" if licences else p for p, lic in parts.items() if reuse_mode(lic) == mode]
        if found:
            out.append(f"; {words}: {', '.join(found[:8])}" + (f" and {len(found) - 8} more" if len(found) > 8 else ""))
    return "".join(out)
