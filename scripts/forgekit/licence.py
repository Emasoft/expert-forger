"""Recognise licences. What is not recognised as a whole name counts as unknown, and unknown means: ideas only, in new words."""
import os
import re
from pathlib import Path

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
BOUGHT = {".pdf", ".epub", ".docx", ".doc", ".pptx", ".ppt", ".odt", ".mobi", ".azw3", ".fb2"}  # a book does not take the licence of its folder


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


def licence_file(folder):
    """The licence of a LICENSE file directly in this folder: its name, "unknown" if nobody can tell, "" without a file."""
    try:
        with os.scandir(folder) as names:  # once: a folder can hold 300,000 of them
            files = sorted(Path(n.path) for n in names if re.match(r"[Ll][Ii][Cc][Ee][Nn][SsCc][Ee]|COPYING", n.name))
    except OSError:  # it is gone, or may not be read
        return ""
    for f in files:
        if f.is_file():
            head = words_of(f)[:3000]
            return next((name for name, pat in TEXTS if re.search(pat, head, re.I)), "unknown")
    return ""


def detect(path, look=licence_file):
    """What the source says about itself, else the nearest LICENSE file up to the root of its repository.

    The nearest statement decides even when it is not understood: a closed skill in an open repository stays closed.
    `look` can remember its answers when many sources lie side by side.
    """
    path = Path(path)
    own = path / "SKILL.md" if path.is_dir() else path
    folder = path if path.is_dir() else path.parent
    if own.is_file() and own.suffix.lower() == ".md":
        if not os.access(own, os.R_OK):  # it may say that it is closed, whatever stands around it
            return "unknown"
        field = frontmatter(words_of(own))[0].get("license", "")
        if field:
            mode, known = reuse_mode(field), [k for choice in names(field) for k in choice]
            if mode == "forbidden":
                return "no-AI terms"
            # Names of ours, never the words of the source: they are printed and published.
            if mode == "verbatim":
                return " / ".join(k for k in known if k)
            if any(known):
                return next((k for k in known if k and k not in QUOTABLE), "unknown")
            return "unknown" if re.search(TEXTS[0][1] + "|all rights reserved", field, re.I) else look(folder) or "unknown"
    if own.suffix.lower() in BOUGHT:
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


def parts(root, licence):
    """Folders below `root` with a stricter licence than the source as a whole: {folder: licence}."""
    out = {}
    if reuse_mode(licence) == "verbatim" and Path(root).is_dir():
        for folder in sorted({p.parent for name in ("SKILL.md", "[Ll][Ii][Cc][Ee][Nn][SsCc][Ee]*", "COPYING*") for p in Path(root).rglob(name)} - {Path(root)}):
            said = detect(folder) if (folder / "SKILL.md").exists() else licence_file(folder)
            if said and reuse_mode(said) != "verbatim":
                out[str(folder.relative_to(root))] = said
    return out
