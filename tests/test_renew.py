"""Whether the sources of a finished run have changed (TRDD-Y5HUMDX0)."""
import json
import re
from pathlib import Path
from unittest import mock

from helper import ForgeCase

# isort: split
from forgekit import cli, digest, renew, sources
from forgekit.core import ForgeError, read_jsonl, write_text

TEXT = "# Vacuum\n\nFor large tables set the autovacuum scale factor to 0.01 on each large table.\n\n# Indexes\n\nA partial index suits a sparse predicate and stays small.\n"


class Changed(ForgeCase):
    def setUp(self):
        super().setUp()
        self.sid = self.add("a.md", TEXT, kind="official").split()[0]
        cid = self.ingest()[1][0]["id"]
        self.packets()
        rows = [{"chunk": cid, "topic": "vacuum", "type": "rule", "value": "low", "text": "Set the autovacuum scale factor to 0.01 on a large table.", "quote": "set the autovacuum scale factor to 0.01"},
                {"chunk": cid, "topic": "indexes", "type": "fact", "value": "low", "text": "A partial index suits a sparse predicate.", "quote": "A partial index suits a sparse predicate"}]
        write_text(self.ws.atom_files / "p001.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        digest.check_atoms(self.ws)
        self.atoms = {a["topic"]: a["id"] for a in read_jsonl(self.ws.atoms)}
        self.assertEqual(set(self.atoms), {"vacuum", "indexes"})
        self.file = Path(read_jsonl(self.ws.sources_db)[0]["origin"])

    def test_statements_whose_quote_is_gone_are_named_and_nothing_is_written(self):
        before = {p: p.read_bytes() for p in self.ws.root.rglob("*") if p.is_file()}
        self.assertEqual(renew.changed(self.ws), ("sources 1: as before 1, changed 0, not seen 0", True))
        write_text(self.file, TEXT.replace("0.01", "0.02"))
        text, ok = renew.changed(self.ws)
        self.assertFalse(ok)
        self.assertIn("sources 1: as before 0, changed 1, not seen 0; topics concerned: vacuum\n", text)
        self.assertIn("1 files changed, 0 gone; 1 of 2 statements have lost their quote", text)
        self.assertIn(f"  {self.atoms['vacuum']} (vacuum): Set the autovacuum", text)
        self.assertNotIn(self.atoms["indexes"], text)
        write_text(self.file, TEXT + "\nOne line more.\n")
        self.assertIn("0 of 2 statements have lost their quote", renew.changed(self.ws)[0])
        self.assertEqual(before, {p: p.read_bytes() for p in self.ws.root.rglob("*") if p.is_file()})
        self.assertEqual(cli.main(["-w", str(self.ws.root), "changed"]), 1)

    def test_only_the_text_of_a_page_counts(self):
        """The site of Git had a new stylesheet, and its page was called changed."""
        page = self.add("p.html", "<html><head><link href='a.css'></head><body><p>Keep the reflog for ninety days.</p></body></html>").split()[0]
        write_text(Path(next(r for r in read_jsonl(self.ws.sources_db) if r["sid"] == page)["origin"]), "<html><head><link href='b.css'></head><body><p>Keep the reflog for ninety days.</p></body></html>")
        self.assertEqual(renew.changed(self.ws), ("sources 2: as before 2, changed 0, not seen 0", True))

    def test_a_file_that_breaks_the_reader_does_not_end_the_look(self):
        self.add("b.md", "# Other\n\nText.\n")
        write_text(self.file, TEXT + "More.\n")
        with mock.patch.object(renew, "convert", side_effect=RecursionError("too deep")):
            text, ok = renew.changed(self.ws)
        self.assertFalse(ok)
        self.assertIn("sources 2: as before 1, changed 0, not seen 1", text)
        self.assertIn("too deep", text)

    def test_a_source_that_cannot_be_seen_is_not_called_unchanged(self):
        self.file.unlink()
        text, ok = renew.changed(self.ws)
        self.assertFalse(ok)
        self.assertRegex(text, rf"changed 0, not seen 1\nNOT SEEN {self.sid} .*not found")

    def test_a_repository_is_asked_for_the_files_that_are_held(self):
        row = {**read_jsonl(self.ws.sources_db)[0], "origin": f"https://github.com/o/r/tree/{'a' * 40}/docs", "commit": "a" * 40, "left_out": ["not taken: 3 files that no --include pattern takes, in ./ 3"]}
        write_text(self.ws.sources_db, json.dumps(row) + "\n")
        asked = []

        def clone(there, slug, sub, include, meta):
            asked.append((slug, sub, include))
            write_text(there.sources / "s1" / "other.md", "x")
            write_text(there.sources_db, json.dumps({"sid": "s1"}) + "\n")

        with mock.patch.object(sources, "add_github", side_effect=clone):
            text = renew.changed(self.ws)[0]
        self.assertEqual(asked, [("o/r", "docs", [self.file.name])])
        self.assertIn("0 files changed, 1 gone; 2 of 2 statements have lost their quote", text)
        self.assertRegex(text, re.escape('expert-forge add-github o/r --path "docs" with the same --include as then'))
        with mock.patch.object(sources, "add_github", side_effect=ForgeError("clone of o/r failed")):
            self.assertIn("not seen 1", renew.changed(self.ws)[0])
