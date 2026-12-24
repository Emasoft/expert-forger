"""Shared fixtures: a temporary workspace and small documents built in memory."""
import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from forgekit import digest, ingest, sources  # noqa: E402
from forgekit.core import Workspace, read_jsonl, write_text  # noqa: E402

MAP = ("topic\tpriority\ttitle\tquestions\n"
       "vacuum\tcore\tVacuum tuning\tWhen must autovacuum be tuned?\n"
       "indexes\tcommon\tIndex choice\tWhich index fits a sparse predicate?\n")


class ForgeCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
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
            write_text(f.with_suffix(".jsonl"), "".join(json.dumps({"block": b, "verdict": verdict, "reason": "says more"}) + "\n" for b in re.findall(r"(?m)^=== (a\w+)", f.read_text())))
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
