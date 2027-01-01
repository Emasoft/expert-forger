"""Shared fixtures: a temporary workspace and small documents built in memory."""
import fnmatch
import functools
import json
import os
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from forgekit import (  # noqa: E402
    audit,
    concepts,
    digest,
    draft,
    exam,
    ingest,
    practice,
    sources,
    state,
)
from forgekit.core import Workspace, read_jsonl, write_text  # noqa: E402

MAP = ("topic\tpriority\ttitle\tquestions\n"
       "vacuum\tcore\tVacuum tuning\tWhen must autovacuum be tuned?\n"
       "indexes\tcommon\tIndex choice\tWhich index fits a sparse predicate?\n")


# A result counts until a file changes that state.INPUTS names for its check. A file that a check opens and the list does not name would let
# an old pass stand. So every test that runs a check also tests the list (TRDD-H3DMLHDZ).
LAYERS = []  # for each watched function that runs now, the files opened so far
LOGS = ("checks.jsonl", "made.json")  # the record itself
ANSWERS = ("exam/answers-*.md", "exam/grading", "exam/locked.json", "exam/not-blind.json", "exam/history.jsonl", "exam/scored.json", "exam/exam-cases.json", "out/*/evals/*")  # what a score was taken from, not what it is about


def note(event, args):
    if LAYERS and event == "open" and isinstance(args[0], (str, os.PathLike)) and not set("wax+") & set(args[1] or "r"):
        for layer in LAYERS:
            layer.add(os.fspath(args[0]))


sys.addaudithook(note)


def watched(module, name, kind, *known):
    check = getattr(module, name)

    @functools.wraps(check)
    def run(ws, *args, **more):
        LAYERS.append(set())
        try:
            out = check(ws, *args, **more)
        except BaseException:
            LAYERS.pop()
            raise
        tops = {f"{top}{os.sep}" for top in (ws.root, ws.root.resolve())}  # a check can open a file by either name: /var is a link on a Mac
        inside = {p[len(top):].replace(os.sep, "/") for p in LAYERS.pop() for top in tops if p.startswith(top)}
        lost = sorted(p for p in inside if "/.tmp-" not in f"/{p}" and not any(p.startswith(f"{one}/") or fnmatch.fnmatchcase(p, one) for one in (*LOGS, *known)))  # whole names: "draft" is not "draft-review.jsonl"
        assert not lost, f"{kind} opens files that forgekit/state.py does not name: {', '.join(lost)}"
        return out

    setattr(module, name, run)


def unwatched(function):
    """What the record opens to compare contents is no reading of the check."""
    @functools.wraps(function)
    def run(*args, **more):
        held, LAYERS[:] = LAYERS[:], []
        try:
            return function(*args, **more)
        finally:
            LAYERS[:] = held

    return run


state.content = unwatched(state.content)
for place, function, one, more in ((digest, "check_atoms", "check-atoms", ()), (digest, "check_merge", "check-merge", ()), (draft, "check_draft", "check-draft", ("out",)), (draft, "check_overlap", "check-overlap", ("out",)),
                                   (exam, "check", "exam-check", ()), (exam, "score", "exam-score", (*state.INPUTS["exam-check"], *ANSWERS)), (practice, "score", "exam-practice", ("exam/try-cases.json", "exam/results", "out"))):
    watched(place, function, one, *state.INPUTS[one], *more)
watched(audit, "audit", "AUDIT", *state.TOLD, "out")


class ForgeCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        data = mock.patch.object(concepts, "home", return_value=self.tmp / "data")  # never the model of this machine
        data.start()
        self.addCleanup(data.stop)
        self.ws = Workspace(self.tmp / "forge/pg-expert")
        sources.init(self.ws, "pg-expert", "PostgreSQL", "", [])
        write_text(self.ws.map, MAP)

    def add(self, name, text, **meta):
        """Add one text file as its own source. MIT unless stated, so quoting is allowed."""
        f = self.tmp / "in" / name
        write_text(f, text)
        return sources.add(self.ws, str(f), {"license": "MIT", **meta})

    def ingest(self, **kw):
        out = ingest.ingest(self.ws, **kw)
        return out[0], read_jsonl(self.ws.chunks)

    def packets(self, size=10000):
        digest.packets(self.ws, size)
        return sorted(self.ws.packets.glob("p*.json"))

    def read_twice(self, verdict="ok"):
        """Stand in for the second reader: read each packet that waits, settle each doubt, and check again."""
        digest.check_atoms(self.ws)
        for f in (self.ws.root / "kept").glob("*.jsonl"):
            out = self.ws.atom_files / f"{f.stem}.verify.jsonl"
            if not out.exists() and (self.ws.atom_files / f.name).exists():
                write_text(out, "".join(json.dumps({"atom": a["id"], "verdict": "ok"}) + "\n" for a in read_jsonl(f) if a["value"] == "high" or a.get("doubt")))
        digest.check_atoms(self.ws)
        for f in (self.ws.root / "second-reading").glob("*.md"):
            write_text(f.with_suffix(".jsonl"), "".join(json.dumps({"block": b, "verdict": verdict, "reason": "says more"}) + "\n" for b in re.findall(r"(?m)^=== (a\w+)", f.read_text(encoding="utf-8"))))
        return digest.check_atoms(self.ws)


def make_zip(path, files):
    with zipfile.ZipFile(path, "w") as z:
        for name, text in files.items():
            z.writestr(name, text)


def make_pdf(path, pages, height=842):
    """A minimal PDF: text pages with one string per line, or a JPEG as a full page, or (text, JPEG) for a text above it. OCR of a low page is quicker."""
    objs = ["<< /Type /Catalog /Pages 2 0 R >>",
            f"<< /Type /Pages /Kids [{' '.join(f'{4 + 2 * i} 0 R' for i in range(len(pages)))}] /Count {len(pages)} >>",
            "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    images = []
    for i, page in enumerate(pages):
        text, jpeg = page if isinstance(page, tuple) else ("", page) if isinstance(page, bytes) else (page, b"")
        font, stream = "/Font << /F1 3 0 R >>", ""
        if jpeg:  # it fills the page, as in a scan
            images.append(jpeg)
            font += f" /XObject << /Im {3 + 2 * len(pages) + len(images)} 0 R >>"
            stream = f"q 595 0 0 {height} 0 0 cm /Im Do Q\n"
        rows = "".join(f"({line.replace('(', '').replace(')', '')}) Tj 0 -16 Td\n" for line in text.split("\n"))
        stream += f"BT /F1 11 Tf 50 {height - 62} Td\n{rows}ET"
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 {height}] /Contents {5 + 2 * i} 0 R /Resources << {font} >> >>")
        objs.append(f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream")
    for jpeg in images:
        at = next(k for k in range(2, len(jpeg)) if jpeg[k] == 0xFF and jpeg[k + 1] in (0xC0, 0xC2))
        high, wide = int.from_bytes(jpeg[at + 5:at + 7], "big"), int.from_bytes(jpeg[at + 7:at + 9], "big")
        head = (f"<< /Type /XObject /Subtype /Image /Width {wide} /Height {high} /ColorSpace /DeviceRGB /BitsPerComponent 8 "
                f"/Filter /DCTDecode /Length {len(jpeg)} >>\nstream\n")
        objs.append(head.encode() + jpeg + b"\nendstream")
    data, marks = b"%PDF-1.4\n", []
    for n, body in enumerate(objs, 1):
        marks.append(len(data))
        data += b"%d 0 obj\n" % n + (body if isinstance(body, bytes) else body.encode()) + b"\nendobj\n"
    at = len(data)
    data += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode() + b"".join(b"%010d 00000 n \n" % m for m in marks)
    path.write_bytes(data + f"trailer << /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{at}\n%%EOF\n".encode())
