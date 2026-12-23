"""Convert, gate, chunk and index the corpus in one step."""
import re
import zlib
from pathlib import Path

from .convert import Unreadable, convert
from .core import ForgeError, short_hash, norm, read_jsonl, tokens, write_jsonl
from .gate import clean
from .licence import reuse_mode

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
UNDERLINE = re.compile(r"^(=+|-{3,})\s*$")


def blocks(text):
    """Yield (kind, level, text, page). A fenced code block is one block, so a # comment is never a heading."""
    page, buf, start, fence = 1, [], 1, None

    def flush():
        body = "\n".join(buf).strip("\n")
        buf.clear()
        return [("text", 0, body, start)] if body.strip() else []

    lines = text.split("\n")
    in_front = bool(lines and lines[0].strip() == "---")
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
            h = HEADING.match(line)
            if h:
                yield from flush()
                yield "heading", len(h.group(1)), h.group(2), page
            elif UNDERLINE.match(line) and len(buf) == 1 and buf[0].strip() and "|" not in buf[0]:
                title = buf.pop().strip()
                yield "heading", 1 if line[0] == "=" else 2, title, page
            elif not line.strip():
                yield from flush()
            else:
                buf.append(line)
    yield from flush()


def split_long(text, limit):
    """Split an over-long block at lines, then sentences, then words. Never inside a word."""
    if tokens(text) <= limit:
        return [text]
    fence = FENCE.match(text)
    units = text.split("\n") if text.count("\n") > 3 else re.split(r"(?<=[.!?;。])\s+", text)
    if len(units) == 1:
        units = text.split(" ")
    glue = "\n" if text.count("\n") > 3 else " "
    pieces, cur, size = [], [], 0
    for u in units:
        t = tokens(u + glue)
        if cur and size + t > limit:
            pieces.append(glue.join(cur))
            cur, size = [], 0
        cur.append(u)
        size += t
    pieces.append(glue.join(cur))
    if fence:
        mark, head = fence.group(1), text.split("\n", 1)[0]
        pieces = [(p if i == 0 else f"{head}\n{p}") + ("" if i == len(pieces) - 1 else f"\n{mark}") for i, p in enumerate(pieces)]
    return pieces


def chunk(text, limit):
    """Pack neighbouring sections up to the limit: a short rule stays with its neighbours and is never lost as tiny."""
    trail, cur, size, first = [], [], 0, None
    out = []

    def close(page):
        nonlocal cur, size, first
        body = "\n\n".join(t for t, _ in cur).strip()
        if any(kind != "heading" for _, kind in cur) and body:
            out.append({"heading": " > ".join(first[0]), "page": first[1], "page_end": page, "text": body})
            cur, size, first = [], 0, None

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
            size += t
            last = page
    close(last)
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


def ingest(ws, limit=800, lang="eng", ocr=True):
    sources = [r for r in read_jsonl(ws.need(ws.sources_db, "add sources first")) if not r.get("skip")]
    if not sources:
        raise ForgeError("no usable source; run expert-forge add")
    rows, report, gate, by_text = [], [], [], {}
    for s in sources:
        base = ws.sources / s["sid"]
        for f in sorted(p for p in base.rglob("*") if p.is_file() and not p.is_symlink()):
            rel = str(f.relative_to(base))
            entry = {"sid": s["sid"], "file": rel, "status": "read", "tokens": 0, "notes": []}
            report.append(entry)
            stricter = [lic for part, lic in sorted(s.get("parts", {}).items()) if rel.startswith(part + "/")]
            reuse = reuse_mode(stricter[-1]) if stricter else s["reuse"]  # the longest folder comes last
            if reuse == "forbidden":
                entry.update(status="excluded", notes=[f"licence: {stricter[-1]}"])
                continue
            try:
                text, entry["notes"] = convert(f, lang, ocr)
            except Unreadable as e:
                entry.update(status="unreadable", notes=[str(e)])
                continue
            except Exception as e:  # one damaged file must not stop the corpus; it is reported as a gap
                entry.update(status="unreadable", notes=[f"{type(e).__name__}: {e}"[:200]])
                continue
            text, found = clean(text, s.get("trusted", False))
            gate += [{"sid": s["sid"], "file": rel, **x} for x in found]
            if any(x["action"] == "quarantined" for x in found):
                entry["status"] = "quarantined"
                continue
            labels = sorted({x["rule"] for x in found if x["action"].startswith("kept")})
            for c in chunk(text, limit):
                key = norm(c["text"])
                if not key:
                    continue
                if key in by_text:
                    first = by_text[key]
                    first.setdefault("also", []).append(f"{s['sid']}/{rel}")
                    if first["reuse"] == "summarize" and reuse == "verbatim":
                        first["reuse"] = "verbatim"  # the same words are available under a licence that allows quoting
                    continue
                row = {"id": "c" + short_hash(s["sid"] + "\n" + rel + "\n" + key, 9), "sid": s["sid"], "file": rel,
                       "heading": c["heading"], "tokens": tokens(c["text"]), "reuse": reuse, "text": c["text"]}
                if Path(rel).suffix.lower() == ".pdf":
                    row["pages"] = [c["page"], c["page_end"]]
                if labels:
                    row["labels"] = labels
                by_text[key] = row
                rows.append(row)
                entry["tokens"] += row["tokens"]
            if not text.strip():
                entry["status"] = "empty"
    mark_near(rows)
    write_jsonl(ws.chunks, rows)
    write_jsonl(ws.ingest_report, report)
    write_jsonl(ws.gate_report, gate)
    bad = [r for r in report if r["status"] != "read"]
    lines = [f"files read {len(report) - len(bad)}/{len(report)}; chunks {len(rows)}; tokens {sum(r['tokens'] for r in rows)}; "
             f"near duplicates {sum('near' in r for r in rows)}; exact duplicates merged {sum(len(r.get('also', [])) for r in rows)}"]
    lines += [f"GAP {r['sid']}/{r['file']}: {r['status']} {'; '.join(r['notes'])}" for r in bad[:20]]
    if len(bad) > 20:
        lines.append(f"GAP {len(bad) - 20} more in {ws.ingest_report.name}")
    noted = [r for r in report if r["status"] == "read" and r["notes"]]
    lines += [f"NOTE {r['sid']}/{r['file']}: {'; '.join(r['notes'])}" for r in noted[:20]]
    if len(noted) > 20:
        lines.append(f"NOTE {len(noted) - 20} more in {ws.ingest_report.name}")
    counts = {}
    for g in gate:
        counts[(g["action"], g["rule"])] = counts.get((g["action"], g["rule"]), 0) + 1
    lines += [f"GATE {a}: {r} x{n}" for (a, r), n in sorted(counts.items())]
    return "\n".join(lines), bool(rows)
