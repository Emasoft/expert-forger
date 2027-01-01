"""Convert, gate, chunk and index the corpus in one step."""
import json
import re
import unicodedata
import zlib
from pathlib import Path

from .convert import ASCIIDOC, Passing, Unreadable, convert, endings, fingerprint
from .core import (
    ForgeError,
    append_jsonl,
    norm,
    read_jsonl,
    runs,
    short_hash,
    tokens,
    write_jsonl,
    write_text,
)
from .gate import clean
from .licence import IMAGES, rule_for
from .sources import told
from .state import stamp

FENCE = re.compile(r"[ \t]*(`{3,}(?=[^`\n]*(?:\n|\Z))|~{3,})")  # a backtick behind the mark means code inside a line
SETTING = re.compile(r"[\w.$\"'-][^:]*:(?:\s|$)|-\s|#")
HEADING = re.compile(r"^(#{1,6})\s+(\S(?:.*\S)?)\s*$")
CLOSING = re.compile(r"(?<!\s)\s+#+$")  # closing signs stand behind a space: "# Programming in C#"
UNDERLINE = re.compile(r"^(=+|-{3,})\s*$")
TITLE = 1000  # characters; a longer line is a page without line breaks. The longest heading in 7077 study documents has 633.
SYSTEM = re.compile(r"(?i)\._|(?:\.DS_Store|\.localized|Thumbs\.db|ehthumbs\.db|desktop\.ini)$")  # made by the system of a computer, not written by anybody
PICTURES = IMAGES | {".bmp", ".tif", ".tiff", ".heic", ".icns"}
# The terms of a source are no knowledge of its subject. Only names made of nothing but terms: "license-mitigation.md" and "licensing-guide.md" are guides, and "copying.md" may be one on COPY.
TERMS = re.compile(r"(?:(?i:licen[sc]e|unlicense)|COPYING)(?i:[-_.](?:(?:mit|apache|bsd|a?gpl|lgpl|mpl|cc)(?:v?\d+)?|v?\d+|lesser|by|sa|isc|clause|only|or-later|third[-_]?party|code|docs?|notice))*(?i:\.(?:md|txt|rst))?$")
# Where a comment that starts its line hides headings and code too. In other sources its sign is text that a reader sees.
MARKDOWN = {".md", ".mdx", ".markdown", ".rmd", ".qmd", ".ipynb"} | ASCIIDOC
TABLE_RULE = re.compile(r"\|[ \t:|-]+$")



def front_matter(lines):
    """Whether settings between two --- lines open the text. A rule above the first heading looks like their start."""
    end = next((n for n, line in enumerate(lines) if n and line.strip() == "---"), 0) if lines[0].strip() == "---" else 0
    own = [line for line in lines[1:end] if line.strip() and not line[0].isspace()]  # an indented line belongs to the value above it
    return any(":" in line for line in own) and all(map(SETTING.match, own))


def blocks(text):
    """Yield (kind, level, text, page). A fenced code block is one block, so a # comment is never a heading."""
    page, buf, start, fence = 1, [], 1, None

    def flush():
        body = "\n".join(buf).strip("\n")
        buf.clear()
        return [("text", 0, body, start)] if body.strip() else []

    lines = text.split("\n")
    in_front = front_matter(lines)
    for n, raw in enumerate(lines):
        parts = raw.split("\f")
        for k, line in enumerate(parts):
            if k:
                page += 1
            if not buf:
                start = page
            m = FENCE.match(line)
            if fence:
                buf.append(line)
                if m and line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                    fence = None
                    yield from flush()
                continue
            if m:
                yield from flush()
                start = page
                fence = m.group(1)
                buf.append(line)
                continue
            if in_front:
                buf.append(line)
                if n and line.strip() == "---":
                    in_front = False
                    yield from flush()
                continue
            h = len(line) <= TITLE and HEADING.match(line)
            if h:
                yield from flush()
                yield "heading", len(h.group(1)), " ".join(CLOSING.sub("", h.group(2)).split()), page
            elif UNDERLINE.match(line) and len(buf) == 1 and 0 < len(buf[0].strip()) <= TITLE and "|" not in buf[0]:
                title = buf.pop().strip()
                yield "heading", 1 if line[0] == "=" else 2, title, page
            elif not line.strip():
                yield from flush()
            else:
                buf.append(line)
    yield from flush()


# Where a text may be cut, from best to worst. The cut comes after the match, so each part keeps its own separator.
LINES = re.compile(r"\n+")
SENTENCES = re.compile(r"[.!?;]\s+|[。！？；…][」』”’）)]*\s*")  # Chinese and Japanese put no space after a full stop
WORDS = re.compile(r"\s+|[，、：]\s*|[,;](?!\d)")  # never inside 1,000


def cut(text, limit, places):
    """Parts that put together give the text again. A part over the limit is cut at the next, worse place, at last between characters."""
    if tokens(text) <= limit:
        return [text]
    if places:
        ends = [m.end() for m in places[0].finditer(text)]
        units = [text[a:b] for a, b in zip([0, *ends], [*ends, len(text)]) if b > a]
        return [part for u in units for part in cut(u, limit, places[1:])]
    joined = [unicodedata.category(c)[0] == "M" or "\u200d" in text[max(i - 1, 0):i + 1] for i, c in enumerate(text)]
    starts = [i for i, j in enumerate(joined) if not i or not j]  # an accent stays with its letter
    return [text[a:b] for a, b in zip(starts, [*starts[1:], len(text)])]


def pack(parts, limit):
    """Join neighbours as long as together they stay within the limit."""
    out, cur, narrow, wide = [], [], 0, 0
    for part in parts:
        w = sum(ord(c) > 0x2FF for c in part)
        if cur and (narrow + len(part) - w) // 4 + int((wide + w) / 1.5) + 1 > limit:  # what tokens() gives for the joined text
            out.append("".join(cur))
            cur, narrow, wide = [], 0, 0
        cur.append(part)
        narrow, wide = narrow + len(part) - w, wide + w
    return [p for p in [*out, "".join(cur)] if p.strip()]


def split_long(text, limit):
    """Split an over-long block. Text of many lines is cut at lines first, other text at sentences."""
    if tokens(text) <= limit:
        return [text]
    rows = text.split("\n")
    if len(rows) > 2 and all(row.startswith("|") for row in rows):  # each piece of a table gets its header
        top = rows[:2] if TABLE_RULE.match(rows[1]) else rows[:1]
        room = limit - tokens("\n".join(top) + "\n") - 1
        if room > limit // 2:
            pieces = pack([part for row in rows[len(top):] for part in cut(row + "\n", room, [SENTENCES, WORDS])], room)
            return ["\n".join([*top, p.strip("\n")]) for p in pieces]
    fence, (head, _, body) = FENCE.match(text), text.partition("\n")
    if fence and tokens(head) <= limit // 4:  # each piece of code gets the marks; a page on one line behind a mark is no language name
        mark, (inner, _, last) = fence.group(1), body.rpartition("\n")
        if last.strip().startswith(mark) and not last.strip().strip(mark[0]):
            body = inner
        room = limit - tokens(f"{head}\n\n{mark}")
        pieces = pack(cut(body, room, [LINES, SENTENCES, WORDS]), room)
        return [head + "\n" + p.strip("\n") + "\n" + mark for p in pieces]
    if text.count("\n") > 3:
        return [p.strip("\n") for p in pack(cut(text, limit, [LINES, SENTENCES, WORDS]), limit)]
    return [p.strip() for p in pack(cut(text, limit, [SENTENCES, LINES, WORDS]), limit)]


def chunk(text, limit):
    """Pack neighbouring sections up to the limit: a short rule stays with its neighbours and is never lost as tiny."""
    trail, cur, size, first, parts = [], [], 0, None, {}
    out = []

    def close(page, end=False):
        nonlocal cur, size, first, parts
        body = "\n\n".join(t for t, _ in cur).strip()
        if not body:
            return
        if any(kind != "heading" for _, kind in cur) or size > limit // 2 or end and not out:  # a few headings wait for their text, a list of them is text
            out.append({"heading": " > ".join(first[0]), "page": first[1], "page_end": page, "text": body})
            if parts and [tuple(first[0])] != [*parts]:  # the sections that have text here, when the label does not tell
                out[-1]["sections"] = [[" > ".join(k), n] for k, n in parts.items()]
            cur, size, first, parts = [], 0, None, {}
        elif end:  # headings without text at the end stand with what came before them
            out[-1]["text"] += "\n\n" + body

    last = 1
    for kind, level, body, page in blocks(text):
        if kind == "heading":
            # A chapter or main section starts a new chunk once the current one has substance.
            if size > limit * (0.25 if level <= 2 else 0.6):
                close(last)
            trail = trail[:level - 1] + [body]
            body = "#" * level + " " + body
            if first and not first[0]:
                first = (list(trail), first[1])  # text before the first heading, such as frontmatter, belongs to it
        for piece in split_long(body, limit):
            t = tokens(piece)
            if size and size + t > limit:
                close(last)
            if first is None:
                first = (list(trail), page)
            cur.append((piece, kind))
            if kind != "heading":
                parts[tuple(trail)] = parts.get(tuple(trail), 0) + t
            size += t
            last = page
    close(last, end=True)
    return out


def sketch(text, k=24):
    """The k smallest hashes of 4-word runs: two texts share sketch entries in proportion to their overlap."""
    w = norm(text).split()
    runs = {zlib.crc32(" ".join(w[i:i + 4]).encode()) for i in range(max(1, len(w) - 3))}
    return sorted(runs)[:k]


def mark_near(rows):
    """Set `near` to the first chunk that a later chunk mostly repeats. Both are kept: the later one may add a detail."""
    index = {}
    for i, r in enumerate(rows):
        sk = sketch(r["text"])
        hits = {}
        for h in sk:
            for j in index.get(h, ())[:50]:
                hits[j] = hits.get(j, 0) + 1
        if hits:
            j, n = max(hits.items(), key=lambda x: x[1])
            if n >= max(6, 0.5 * len(sk)) and "near" not in rows[j]:
                r["near"] = rows[j]["id"]
        for h in sk:
            index.setdefault(h, []).append(i)


def remember(ws, before, now):
    """Keep the numbers of restricted text that leaves the corpus, not its words: what was copied from it may still stand in the plugin, and the licence still holds."""
    here, known = {c["id"] for c in now}, {r["id"] for r in read_jsonl(ws.left_runs)}
    gone = [c for c in before if c["reuse"] == "summarize" and c["id"] not in here and c["id"] not in known]
    still = {r for c in now if c["reuse"] == "summarize" for r in runs(c["text"])} if gone else set()
    for c in gone:
        left = [r for r in runs(c["text"]) if r not in still]
        if left:
            append_jsonl(ws.left_runs, {"id": c["id"], "sid": c["sid"], "runs": left})


def converted(ws, f, lang, ocr):
    """(text, notes, where they are kept): what convert() gives, kept so that an unchanged file is converted once.

    It is in sources/, where the guard keeps the workers from text that the gate has not seen.
    """
    kept = ws.sources / ".converted" / f"{fingerprint(f, lang, ocr)}.json"
    if kept.is_file():
        try:
            return (*json.loads(kept.read_text(encoding="utf-8")), kept)
        except ValueError:
            pass
    text, notes = convert(f, lang, ocr, ws.sources / ".ocr")
    if not any(isinstance(note, Passing) for note in notes):
        write_text(kept, json.dumps([text, notes]))
    return text, notes, kept


def ingest(ws, limit=800, lang="eng", ocr=True):
    if limit < 1:
        raise ForgeError(f"--max-tokens is the size of a chunk and must be 1 or more, not {limit}")
    sources = [r for r in read_jsonl(ws.need(ws.sources_db, "add sources first")) if not r.get("skip")]
    if not sources:
        raise ForgeError("no usable source; run expert-forge add")
    rows, report, gate, by_text, before, used = [], [], [], {}, read_jsonl(ws.chunks), set()
    ids = {(c["sid"], c["file"], " ".join(c["text"].split())): c["id"] for c in before}  # what has not changed keeps its id, also one that an earlier version made
    for s in sources:
        base = ws.sources / s["sid"]
        files = sorted(p for p in base.rglob("*") if p.is_file() and not p.is_symlink())
        if not files:
            report.append({"sid": s["sid"], "file": "(all files)", "status": "missing", "tokens": 0, "notes": ["its copy is gone; add the source again"]})
        for f in files:
            rel = f.relative_to(base).as_posix()
            if SYSTEM.match(f.name):
                continue
            entry = {"sid": s["sid"], "file": rel, "status": "read", "tokens": 0, "notes": []}
            report.append(entry)
            reuse, why = rule_for(rel, s, f)
            if reuse == "forbidden":
                entry.update(status="excluded", notes=[f"licence: {why}"])
                continue
            if f.suffix.lower() in PICTURES:
                entry.update(status="picture", notes=["pictures are not read"])
                continue
            if TERMS.match(f.name):
                entry.update(status="licence", notes=["terms of use are no knowledge of the subject"])
                continue
            try:
                text, entry["notes"], kept = converted(ws, f, lang, ocr)
                used.add(kept)
            except Unreadable as e:
                entry.update(status="unreadable", notes=[str(e)])
                continue
            except Exception as e:  # one damaged file must not stop the corpus; it is reported as a gap
                entry.update(status="unreadable", notes=[f"{type(e).__name__}: {e}"[:200]])
                continue
            text, halves = re.subn("[\ud800-\udfff]", "\ufffd", text)  # half a character, as JSON can hold it, cannot be written to a file
            if halves:
                entry["notes"] = [*entry["notes"], f"damaged characters: {halves}, shown as \ufffd"]
            text, found = clean(text, s.get("trusted", False), f.suffix.lower() in MARKDOWN)
            gate += [{"sid": s["sid"], "file": rel, **x} for x in found]
            if any(x["action"] == "quarantined" for x in found):
                entry["status"] = "quarantined"
                continue
            labels = sorted({x["rule"] for x in found if x["action"].startswith("kept")})
            pieces = [c for c in chunk(text, limit) if norm(c["text"])]
            for c in pieces:
                key = " ".join(c["text"].split())  # with its signs: "lag > 10" and "lag < 10" are no copies
                if key in by_text:
                    first = by_text[key]
                    first.setdefault("also", []).append(f"{s['sid']}/{rel}")
                    if first["reuse"] == "summarize" and reuse == "verbatim":
                        first["reuse"] = "verbatim"  # the same words are available under a licence that allows quoting
                    continue
                row = {"id": ids.get((s["sid"], rel, key)) or "c" + short_hash(s["sid"] + "\n" + rel + "\n" + key, 9), "sid": s["sid"], "file": rel,
                       "heading": c["heading"], "tokens": tokens(c["text"]), "reuse": reuse, "text": c["text"]}
                if Path(rel).suffix.lower() == ".pdf":
                    row["pages"] = [c["page"], c["page_end"]]
                if "sections" in c:
                    row["sections"] = c["sections"]
                if labels:
                    row["labels"] = labels
                by_text[key] = row
                rows.append(row)
                entry["tokens"] += row["tokens"]
            if not pieces:
                entry["status"] = "empty"
    for old in set((ws.sources / ".converted").glob("*.json")) - used:  # of files that changed or are gone
        old.unlink()
    mark_near(rows)
    remember(ws, before, rows)
    write_jsonl(ws.chunks, rows)
    write_jsonl(ws.ingest_report, report)
    write_jsonl(ws.gate_report, gate)
    stamp(ws, "INGEST")
    pictures = [Path(r["file"]) for r in report if r["status"] == "picture"]  # one line for all: they would hide the gaps that somebody can close
    terms = [f"{r['sid']}/{r['file']}" for r in report if r["status"] == "licence"]
    bad = [r for r in report if r["status"] not in ("read", "picture", "licence")]
    meant = len(report) - len(pictures) - len(terms)
    lines = [f"files read {meant - len(bad)}/{meant}; chunks {len(rows)}; tokens {sum(r['tokens'] for r in rows)}; "
             f"near duplicates {sum('near' in r for r in rows)}; exact duplicates merged {sum(len(r.get('also', [])) for r in rows)}"]
    lines += [f"GAP {r['sid']}/{told(r['file'])}: {r['status']} {told('; '.join(r['notes']))}" for r in bad[:20]]  # strangers named the files, and a note can repeat what stands in one
    if len(bad) > 20:
        lines.append(f"GAP {len(bad) - 20} more in {ws.ingest_report.name}")
    if pictures:
        lines.append(f"NOT READ: {len(pictures)} pictures ({endings(pictures)})")
    if terms:
        lines.append(f"NOT READ: {len(terms)} licence files: {', '.join(map(told, terms[:5]))}" + (" and others" if len(terms) > 5 else ""))
    noted = [r for r in report if r["status"] == "read" and r["notes"]]
    lines += [f"NOTE {r['sid']}/{told(r['file'])}: {told('; '.join(r['notes']))}" for r in noted[:20]]
    if len(noted) > 20:
        lines.append(f"NOTE {len(noted) - 20} more in {ws.ingest_report.name}")
    counts = {}
    for g in gate:
        counts[(g["action"], g["rule"])] = counts.get((g["action"], g["rule"]), 0) + 1
    lines += [f"GATE {a}: {r} x{n}" for (a, r), n in sorted(counts.items())]
    return "\n".join(lines), bool(rows)
