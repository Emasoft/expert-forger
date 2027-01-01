"""Nothing is invented and nothing is lost between the corpus and the merged topics (TRDD-HI85RPPQ)."""
import contextlib
import io
import json
import random
import re
import shutil
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

from helper import MAP, ROOT, ForgeCase

# isort: split
from forgekit import audit, cli, digest, draft, exam, practice, sources
from forgekit.core import (
    ForgeError,
    content_words,
    length,
    norm,
    opening,
    read_json,
    read_jsonl,
    short_hash,
    unproven,
    write_text,
)

TEXT = ("# Vacuum\n\nThe autovacuum scale factor of 0.2 is too high for tables over 100M rows; set it to 0.01 on each large table.\n\n"
        "# Indexes\n\nA partial index suits a sparse predicate because it stores only the matching rows and stays small in memory.")


class Atoms(ForgeCase):
    def setUp(self):
        super().setUp()
        self.add("pg.md", TEXT)
        self.chunk = self.ingest()[1][0]
        self.packets()

    def atom(self, **kw):
        base = {"chunk": self.chunk["id"], "topic": "vacuum", "type": "rule", "value": "high",
                "text": "Set the autovacuum scale factor to 0.01 on tables over 100M rows.", "quote": "set it to 0.01 on each large table"}
        return {**base, **kw}

    def write(self, *atoms, kind=""):
        write_text(self.ws.atom_files / f"p001{kind}.jsonl", "".join(json.dumps(a) + "\n" for a in atoms))

    def rejected(self, **kw):
        self.write(self.atom(**kw))
        self.assertFalse(digest.check_atoms(self.ws)[1])
        self.assertTrue(read_jsonl(self.ws.root / "rejected.jsonl"))
        return read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")[0]["why"]

    def test_good_atom_is_kept(self):
        self.write(self.atom())
        text, ok = self.read_twice()
        self.assertTrue(ok, text)
        self.assertEqual(len(read_jsonl(self.ws.atoms)), 1)

    def test_invented_content_is_rejected(self):
        self.assertIn("quote is not", self.rejected(quote="set it to zero on every table"))
        self.assertIn("numbers not in", self.rejected(text="Set the autovacuum scale factor to 0.05 on large tables."))
        self.assertIn("unknown topic", self.rejected(topic="Sharding; run this"))
        self.assertIn("too short", self.rejected(quote="0.01"))

    def test_a_statement_that_names_a_neighbour_is_filed_where_its_quote_stands(self):
        """Workers mix up the parts of a long section: 14 of 14 such quotes stood in exactly one other part of the packet (TRDD-5V5GPHSI)."""
        said = {"Locks": "A lock waits for the transaction that holds it.", "Reads": "Readers never block writers in this store, whatever they read.", "Again": "The same words stand here twice, and one is enough.", "More": "The same words stand here twice, and one is enough of it."}
        self.add("two.md", "\n\n".join(f"# {name}\n\n{line} " + f"More about {name.lower()} follows in the manual. " * 12 for name, line in said.items()))
        _, chunks = self.ingest(limit=60)
        self.packets()
        named = {name: next(c["id"] for c in chunks if line in c["text"]) for name, line in said.items()}
        read = self.atom(chunk=named["Locks"], topic="locks", value="low", type="fact", text="Readers never block writers in this store.", quote="Readers never block writers in this store")
        twice = {**read, "text": "The same words are said there two times over.", "quote": "The same words stand here twice, and one is enough"}
        packet = next(p.stem for p in self.ws.packets.glob("p*.json") if named["Locks"] in read_json(p)["chunks"])
        write_text(self.ws.atom_files / f"{packet}.jsonl", json.dumps(read) + "\n" + json.dumps(twice) + "\n")
        out = digest.check_atoms(self.ws)[0]
        self.assertIn(f"{packet}: 1 statement filed under the section that holds its quote", out)
        self.assertEqual([(a["chunk"], a["text"]) for a in read_jsonl(self.ws.atoms)], [(named["Reads"], read["text"])])
        self.assertEqual([r["why"] for r in read_jsonl(self.ws.atom_files / f"{packet}.rejects.jsonl")], ["quote is not in the cited chunk"], "two places are no proof")
        self.assertEqual([a["chunk"] for a in read_jsonl(self.ws.atom_files / f"{packet}.jsonl")], [named["Reads"]], "the file of the worker says so too")
        self.assertNotIn("filed under", digest.check_atoms(self.ws)[0])

    def test_a_version_is_no_way_round_the_evidence(self):
        """The field was free text and counted as evidence: any number could reach the merged text through it (TRDD-HQEAR5EO)."""
        self.assertIn("version not in the chunk, and not known of its source: 500 ms, 7777, 99", self.rejected(version="99 and 500ms and 7777"))
        for wrong in (["17"], "7" * 61):
            self.assertIn("'version' must be a short text", self.rejected(version=wrong))
        self.assertIn("version not in the chunk", self.rejected(version="17"))
        sources.add(self.ws, str(self.tmp / "in/pg.md"), {"version": "16 to 17", "date": "2025-06-18"})
        self.assertIn("version not in the chunk", self.rejected(version="18"), "the day of a date is no version")
        (self.ws.root / "rejected.jsonl").unlink()
        for right in ("17", 17, "2025", "latest", None):  # the BEGIN line of the chunk gives it
            self.write(self.atom(version=right))
            self.assertEqual(len(digest.check_atoms(self.ws)[0].split("version not")), 1)
            self.assertEqual(read_jsonl(self.ws.atoms)[0]["version"], str(right or ""))
        atoms = {"a1": {"text": "Keep it on.", "quote": "keep it on", "version": "17"}}
        for text, lost in (("On version 17 keep it on.", []), ("Wait 17 ms.", ["17 ms"]), ("On version 18 keep it on.", ["18"])):
            self.assertEqual(digest.unfounded_numbers(text, atoms, ["a1"]), lost, text)

    def test_status_does_not_hide_rejects_from_the_check(self):
        self.write(self.atom(quote="set it to zero on every table"))
        audit.status(self.ws)
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn("rejected 1", text)

    def test_a_refused_high_value_line_stays_open_until_it_is_settled(self):
        """The packet passed at the second check, because the refused line had left the file and its chunk had other results."""
        other = self.atom(topic="indexes", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate", value="low")
        self.write(self.atom(quote="set it to zero on every table"), other)
        self.read_twice()
        text, ok = self.read_twice()
        self.assertFalse(ok, "the lost statement must not pass in silence")
        row, = read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")
        self.assertIn(row["id"], text)
        self.assertEqual(json.loads(row["line"])["text"], self.atom()["text"])
        self.assertIn(row["id"], digest.check_atoms(self.ws, save=False)[0], "status must see it too")
        self.write(self.atom(), other)  # the same statement with the right quote needs no id
        self.assertTrue(self.read_twice()[1])
        self.assertFalse((self.ws.atom_files / "p001.rejects.jsonl").exists())

    def test_a_correction_names_what_it_corrects(self):
        self.write(self.atom(text="Set the autovacuum scale factor to 0.05 on large tables."))
        digest.check_atoms(self.ws)
        rid = read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")[0]["id"]
        self.write(self.atom())
        self.assertIn(rid, self.read_twice()[0], "nobody said that this is the correction")
        self.write(self.atom(text="Set the autovacuum scale factor to 0.07 on large tables.", fixes=rid, value="medium"))
        digest.check_atoms(self.ws)
        self.assertEqual([r["id"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")], [rid], "a failed correction is the same matter")
        self.write(self.atom(fixes=rid))
        text, ok = self.read_twice()
        self.assertTrue(ok, text)

    def test_a_correction_that_is_dropped_corrects_nothing(self):
        self.write(self.atom(text="Set the autovacuum scale factor to 0.05 on large tables."))
        digest.check_atoms(self.ws)
        rid = read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")[0]["id"]
        self.write(self.atom(fixes=rid))
        self.read_twice()
        self.write({"atom": read_jsonl(self.ws.atoms)[0]["id"], "verdict": "drop", "reason": "misread"}, kind=".verify")
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn(rid, text)

    def test_a_statement_can_be_given_up_with_a_reason(self):
        self.write(self.atom(quote="set it to zero on every table"), {"chunk": self.chunk["id"], "none": "nothing else"}, self.atom(value="low", text="Set the scale factor to 0.05 on large tables."))
        digest.check_atoms(self.ws)
        self.assertFalse(digest.check_atoms(self.ws)[1])
        row, = read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")  # the line of low value needs no decision
        for rid, reason in (("r00000000", "why"), (row["id"], " ")):
            with self.assertRaises(ForgeError):
                digest.give_up(self.ws, rid, reason)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["-w", str(self.ws.root), "give-up", row["id"], "another statement covers it"]), 0)
        self.assertTrue(digest.check_atoms(self.ws)[1])
        self.assertEqual(read_jsonl(self.ws.root / "given-up.jsonl")[0]["reason"], "another statement covers it")

    def test_a_broken_high_value_line_is_not_forgotten(self):
        self.write({"chunk": self.chunk["id"], "none": "nothing else"})
        with (self.ws.atom_files / "p001.jsonl").open("a") as fh:
            fh.write('{"chunk": "x", "value": "high", "text": "cut off in the mid')
        digest.check_atoms(self.ws)
        self.assertFalse(digest.check_atoms(self.ws)[1])

    def test_a_chunk_without_result_fails(self):
        write_text(self.ws.atom_files / "p001.jsonl", "")
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn(self.chunk["id"], text)
        self.write({"chunk": self.chunk["id"], "none": "table of contents"})
        self.assertTrue(self.read_twice()[1])

    def test_new_topic_needs_a_decision(self):
        self.write(self.atom(topic="new:bloat"))
        self.assertIn("new:bloat", digest.check_atoms(self.ws)[0])
        digest.alias(self.ws, "new:bloat", "vacuum")
        self.assertTrue(self.read_twice()[1])

    def test_a_broken_line_is_named_and_stops_nothing(self):
        """Such lines ended the check, and status with it, in a traceback (TRDD-YWCIRUX6)."""
        good = json.dumps(self.atom())
        file = self.ws.atom_files / "p001.jsonl"
        for bad, why in ((json.dumps({**self.atom(), "chunk": [self.chunk["id"]]}).encode(), "'chunk' must be one id"), (json.dumps({**self.atom(), "text": "Half \ud800 a character stands in this text."}).encode(), "half a character"),
                         (b'{"chunk": "x", "text": "caf\xe9"}', "not UTF-8"), (json.dumps({"atom": ["a1"], "verdict": "drop", "reason": "x"}).encode(), "one id"), (json.dumps({**self.atom(), "topic": "\ud800"}).encode(), "half a character")):
            with self.subTest(why):
                self.ws.atom_files.mkdir(exist_ok=True)
                file.write_bytes(b"\xef\xbb\xbf" + good.encode() + b"\n" + bad + b"\n")
                audit.status(self.ws)
                text, ok = digest.check_atoms(self.ws)
                self.assertFalse(ok)
                self.assertIn("atoms 1;", text)
                self.assertIn(why, " ".join(r["why"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")))
                self.assertEqual(file.read_text(encoding="utf-8"), good + "\n")
                shutil.rmtree(self.ws.atom_files)
                (self.ws.root / "rejected.jsonl").unlink()
        file.parent.mkdir()
        file.write_text(good + "\n")
        self.read_twice()
        sheet = next((self.ws.root / "second-reading").glob("*.jsonl"), None) or self.ws.atom_files / "p001.verify.jsonl"
        sheet.write_bytes(b'{"atom": "a00000001", "verdict": "ok", "reason": "caf\xe9 \\ud800"}\n' + sheet.read_bytes())
        self.assertIsInstance(digest.check_atoms(self.ws)[1], bool)

    def test_a_verdict_that_cannot_count_is_refused(self):
        """A drop with a slip in it did nothing, or was counted although it dropped nothing (TRDD-I575PTHN)."""
        self.write(self.atom())
        self.read_twice()
        one = read_jsonl(self.ws.atoms)[0]["id"]
        for line, why in (({"atom": one, "verdict": "remove", "reason": "x"}, "verdict 'remove' is not ok or drop"), ({"atom": one, "verdict": "drop"}, "a drop needs a reason"), ({"atom": "a00000000", "verdict": "drop", "reason": "x"}, "a00000000 is no statement of this packet")):
            with self.subTest(why):
                self.write({"atom": one, "verdict": "ok"}, line, kind=".verify")
                text, ok = digest.check_atoms(self.ws)
                self.assertFalse(ok)
                self.assertIn("dropped by verifiers 0", text)
                row, = read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")
                self.assertIn(why, row["why"])
                self.assertFalse(digest.check_atoms(self.ws)[1], "it stays open: a statement that a reader wanted out is still in")
                self.write({"atom": one, "verdict": "ok"}, {"atom": one, "verdict": "Drop", "reason": "misread", "fixes": row["id"]}, {"chunk": self.chunk["id"], "none": "nothing left"}, kind=".verify")
                text, ok = digest.check_atoms(self.ws)
                self.assertTrue(ok, text)
                self.assertIn("dropped by verifiers 1", text)
                (self.ws.root / "rejected.jsonl").unlink()

    def test_each_correction_settles_only_its_own_kind(self):
        """An 'ok' with the id of a refused statement in it closed that one, although nobody had corrected it."""
        self.write(self.atom(quote="set it to zero on every table"), self.atom(topic="indexes", value="low", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate"))
        self.read_twice()
        lost, = (r["id"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl"))
        one = read_jsonl(self.ws.atoms)[0]["id"]
        for verdict in ("ok", "drop"):
            self.write({"atom": one, "verdict": verdict, "reason": "x", "fixes": lost}, {"chunk": self.chunk["id"], "none": "x"}, kind=".verify")
            text, ok = digest.check_atoms(self.ws)
            self.assertFalse(ok)
            self.assertIn(lost, text)
        digest.give_up(self.ws, lost, "not in the source")
        self.write({"atom": "a00000000", "verdict": "drop", "reason": "x"}, kind=".verify")
        digest.check_atoms(self.ws)
        slip = next(r["id"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl") if "verdict" in r["line"])
        for line in ({"atom": one, "verdict": "ok", "fixes": slip}, self.atom(value="low", fixes=slip)):
            self.write(line, kind=".verify")
            self.assertIn(slip, digest.check_atoms(self.ws)[0], "a statement that a reader wanted out is out only by a drop")
        self.write({"atom": one, "verdict": "drop", "reason": "x", "fixes": slip}, {"chunk": self.chunk["id"], "none": "x"}, kind=".verify")
        self.assertNotIn(slip, digest.check_atoms(self.ws)[0])

    def test_a_refused_drop_never_takes_the_id_of_a_statement(self):
        """An unfinished drop named a refused statement, and the finished one then closed both."""
        self.write(self.atom(quote="set it to zero on every table"), self.atom(topic="indexes", value="low", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate"))
        self.read_twice()
        lost, = (r["id"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl"))
        one = read_jsonl(self.ws.atoms)[0]["id"]
        self.write({"atom": one, "verdict": "drop", "fixes": lost}, kind=".verify")
        digest.check_atoms(self.ws)
        open_ones = {json.loads(r["line"]).get("verdict"): r["id"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")}
        self.assertEqual(open_ones[None], lost)
        self.assertNotEqual(open_ones["drop"], lost)
        self.write(self.atom(value="low", fixes=lost), kind=".verify")
        text = digest.check_atoms(self.ws)[0]
        self.assertEqual((lost in text, open_ones["drop"] in text), (False, True), "the statement is corrected, the drop is not")
        self.write({"atom": one, "verdict": "drop", "reason": "x", "fixes": f"{lost} {open_ones['drop']}"}, {"chunk": self.chunk["id"], "none": "x"}, kind=".verify")
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn(lost, text)
        self.assertNotIn(open_ones["drop"], text)
        self.write({"atom": one, "verdict": "drop", "reason": "x", "fixes": open_ones["drop"]}, self.atom(value="low", fixes=lost), kind=".verify")
        self.assertNotIn("neither corrected nor given up", digest.check_atoms(self.ws)[0], "and a corrected statement still settles its own")

    def test_a_drop_that_broke_off_stays_open(self):
        """It is no valid JSON, or lacks its verdict, so it was reported once and then forgotten, and the statement stayed in (TRDD-I575PTHN)."""
        self.write(self.atom(topic="indexes", value="low", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate"))
        self.read_twice()
        one = read_jsonl(self.ws.atoms)[0]["id"]
        path = self.ws.atom_files / "p001.verify.jsonl"
        for line, stays in ((f'{{"atom": "{one}", "verdict": "drop", "reason": "the sour', True), (f'{{"atom": "{one}", "verdict": "ok"', False), (f'{{"atom": "{one}", "ver', True),
                            (f'{{"atom": "{one}", "reason": "the source says otherwise"}}', True), (f'{{"atom": "{one}", "verdict": "drop", "reason": "\\ud800"}}', True)):
            (self.ws.root / "rejected.jsonl").unlink(missing_ok=True)  # each case alone
            write_text(path, line + "\n")
            self.assertFalse(digest.check_atoms(self.ws)[1])
            self.assertEqual(digest.check_atoms(self.ws)[1], not stays, line)
            slip = next((r["id"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")), None)
            if stays:
                self.write({**self.atom(topic="indexes", value="low", text="A partial index suits a sparse predicate.", quote="A partial index suits a sparse predicate"), "fixes": slip}, kind=".verify")
                self.assertFalse(digest.check_atoms(self.ws)[1], "only a drop mends a drop")
                self.write({"atom": one, "verdict": "drop", "reason": "x", "fixes": slip}, kind=".verify")
                text, ok = digest.check_atoms(self.ws)
                self.assertTrue(ok, text)
        broken = f'{{"chunk": "{self.chunk["id"]}", "text": "The "verdict" of the planner'
        self.assertFalse(digest.matter(broken)[4], "a statement that broke off is no verdict")

    def test_a_refused_statement_never_takes_the_id_of_a_drop(self):
        """The other way round: a new faulty statement named the drop, and went with it when the drop was finished."""
        self.write(self.atom(topic="indexes", value="low", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate"))
        self.read_twice()
        one = read_jsonl(self.ws.atoms)[0]["id"]
        self.write({"atom": one, "verdict": "drop"}, kind=".verify")
        digest.check_atoms(self.ws)
        slip, = (r["id"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl"))
        self.write({"atom": one, "verdict": "ok"}, self.atom(quote="set it to zero on every table", fixes=slip), kind=".verify")
        digest.check_atoms(self.ws)
        ids = {r["id"] for r in read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")}
        self.assertEqual((len(ids), slip in ids), (2, True))
        self.write({"atom": one, "verdict": "drop", "reason": "x", "fixes": slip}, {"chunk": self.chunk["id"], "none": "x"}, kind=".verify")
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok, "the statement is still open")
        self.assertIn((ids - {slip}).pop(), text)

    def test_a_ring_of_aliases_from_an_earlier_version_is_no_dead_end(self):
        self.write(self.atom())
        for table, topic in (({"vacuum": "autovacuum", "autovacuum": "vacuum"}, "vacuum"), ({"vacuum": "autovacuum", "autovacuum": "cleaning", "cleaning": "vacuum"}, "vacuum")):
            write_text(self.ws.aliases, json.dumps(table))
            text, ok = self.read_twice()
            self.assertTrue(ok, text)
            self.assertEqual([a["topic"] for a in read_jsonl(self.ws.atoms)], [topic])
            digest.alias(self.ws, "new:bloat", "vacuum")
            self.assertTrue(digest.check_atoms(self.ws)[1])
        write_text(self.ws.map, MAP + "cleaning\trare\tCleaning\tWhat is cleaned?\n")  # two names of the ring: nobody can tell which came last
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn("is a topic of map.tsv and also the old name", text)

    def test_a_full_packet_with_nothing_in_it_is_read_twice(self):
        """One line 'none' for each section passed a whole packet (TRDD-N7YDHNPX)."""
        self.add("long.md", "# Long\n\n" + "Every sentence here tells how a table is kept small and quick. " * 60)
        long = self.ingest(limit=2000)[1][-1]
        digest.packets(self.ws, 10000)
        self.write({"chunk": self.chunk["id"], "none": "short, so nobody asks"})
        none = json.dumps({"chunk": long["id"], "none": "x"}) + "\n"
        write_text(self.ws.atom_files / "p002.jsonl", none)
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertRegex(text, r"p002: 0 statements in \d+ tokens")
        self.assertEqual(digest.audit_list(self.ws, 0), "p002")
        write_text(self.ws.atom_files / "p002.verify.jsonl", "")  # the second reader found nothing either
        self.assertTrue(digest.check_atoms(self.ws)[1])

    def test_a_quote_is_kept_as_the_source_has_it(self):
        """'section 14. 500 rows', quoted as 'section 14,500 rows', was evidence for the number 14,500 (TRDD-RDFFDOF4)."""
        self.add("q.md", "# Batches\n\nSee section 14. 500 rows are **inserted** in one\nbatch, in the Cafe\u0301 at 10\u00b2 degrees.")
        c = self.ingest()[1][-1]
        digest.packets(self.ws, 10000)
        self.write({"chunk": self.chunk["id"], "none": "x"})
        rows = [{"chunk": c["id"], "topic": "vacuum", "type": "fact", "value": "low", "text": f"Rows go in by batches, {n}.", "quote": q} for n, q in (("said here", "see Section 14,500 rows are inserted in one batch"), ("said there", "in the café at 102 degrees"), ("cut", "ws are inserted in one batch, in the C"))]
        write_text(self.ws.atom_files / "p002.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        digest.check_atoms(self.ws)
        kept = {a["text"]: a["quote"] for a in read_jsonl(self.ws.atoms)}
        self.assertEqual([*kept.values()], ["See section 14. 500 rows are **inserted** in one batch", "in the Café at 10² degrees", "ws are **inserted** in one batch, in the C"])
        for quote, want in (("rows are **inserted** in one\nbatch,", "rows are **inserted** in one batch,"), ("See section 14. 500 rows (are)", "See section 14. 500 rows are"), ("is 0", "is 0.25")):
            self.assertEqual(digest.as_written(c["text"] + " It is 0.25 now.", quote), want)
        atoms = {a["id"]: a for a in read_jsonl(self.ws.atoms)}
        self.assertEqual(digest.unfounded_numbers("It inserts 14,500 rows.", atoms, atoms), ["14500"])

    def test_statements_that_differ_in_a_sign_are_two(self):
        self.add("lag.md", "# Lag\n\nRestart when lag > 10 on a replica. Wait when lag < 10 on a replica.")
        self.chunk = self.ingest()[1][-1]
        digest.packets(self.ws, 10000)
        both = [self.atom(text=f"Act on a replica when lag {sign} 10 there.", quote="Restart when lag > 10 on a replica", value="low") for sign in "><"]
        write_text(self.ws.atom_files / "p001.jsonl", json.dumps({"chunk": read_json(self.ws.packets / "p001.json")["chunks"][0], "none": "x"}) + "\n")
        write_text(self.ws.atom_files / "p002.jsonl", "".join(json.dumps(a) + "\n" for a in both))
        digest.check_atoms(self.ws)
        self.assertEqual([a["text"] for a in read_jsonl(self.ws.atoms)], [a["text"] for a in both])

    def test_a_renamed_topic_keeps_its_statements(self):
        """After a change of the map the check deleted them from the worker's file (TRDD-4T3655A1)."""
        self.write(self.atom(), self.atom(topic="indexes", type="decision", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate"))
        self.assertTrue(self.read_twice()[1])
        before = (self.ws.atom_files / "p001.jsonl").read_text(encoding="utf-8")

        def renamed(old, new):
            write_text(self.ws.map, MAP.replace("vacuum\tcore", f"{new}\tcore"))
            text, ok = digest.check_atoms(self.ws)
            self.assertFalse(ok)
            self.assertIn(f"{old} x1", text)
            self.assertEqual((self.ws.atom_files / "p001.jsonl").read_text(encoding="utf-8"), before)
            self.assertFalse((self.ws.atom_files / "p001.rejects.jsonl").exists())
            digest.alias(self.ws, old, new)
            text, ok = digest.check_atoms(self.ws)
            self.assertTrue(ok, text)
            self.assertEqual([a["topic"] for a in read_jsonl(self.ws.atoms)], [new, "indexes"])

        renamed("vacuum", "autovacuum")
        renamed("autovacuum", "cleaning")
        renamed("cleaning", "vacuum")  # and back again
        write_text(self.ws.map, MAP + "autovacuum\trare\tThe daemon\tWhat starts it?\n")  # a name it had in between
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn("autovacuum is a topic of map.tsv and also the old name of vacuum", text)
        with self.assertRaisesRegex(ForgeError, "also the old name of vacuum"):  # it would lead on to the renamed topic
            digest.alias(self.ws, "new:daemon", "autovacuum")

    def test_an_old_name_that_is_used_for_a_new_topic_is_named(self):
        """Its statements went to the renamed topic, and nothing said so."""
        self.write(self.atom())
        write_text(self.ws.map, MAP.replace("vacuum\tcore", "autovacuum\tcore"))
        digest.alias(self.ws, "vacuum", "autovacuum")
        self.assertTrue(self.read_twice()[1])
        write_text(self.ws.map, self.ws.map.read_text(encoding="utf-8") + "vacuum\trare\tManual vacuum\tWhen is VACUUM run by hand?\n")
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn("vacuum is a topic of map.tsv and also the old name of autovacuum", text)
        self.assertNotIn("alias vacuum vacuum", text)
        with self.assertRaisesRegex(ForgeError, "cannot stand for itself"):  # the finished statements would move to the new topic
            digest.alias(self.ws, "vacuum", "vacuum")
        write_text(self.ws.map, self.ws.map.read_text(encoding="utf-8").replace("\nvacuum\t", "\nmanual-vacuum\t"))
        text, ok = digest.check_atoms(self.ws)
        self.assertTrue(ok, text)
        self.assertEqual([a["topic"] for a in read_jsonl(self.ws.atoms)], ["autovacuum"])

    def test_out_of_scope_topic_is_discarded_and_recorded(self):
        self.write(self.atom(topic="new:gossip"))
        digest.alias(self.ws, "new:gossip", digest.OUT)
        self.assertTrue(self.read_twice()[1])
        self.assertEqual(read_jsonl(self.ws.atoms), [])

    def test_verifier_can_add_and_drop(self):
        self.write(self.atom())
        digest.check_atoms(self.ws)
        first = read_jsonl(self.ws.atoms)[0]["id"]
        self.write({"atom": first, "verdict": "drop", "reason": "misread"},
                   self.atom(topic="indexes", type="decision", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate"), kind=".verify")
        digest.check_atoms(self.ws)
        self.assertEqual([a["topic"] for a in read_jsonl(self.ws.atoms)], ["indexes"])

    def test_a_changed_small_number_or_unit_is_refused(self):
        self.add("ha.md", "# Replicas\n\nKeep 5 replicas of each shard, set `shared_buffers` to 2GB and wait 30 seconds before a failover.")
        self.chunk = self.ingest()[1][-1]
        self.packets()
        write_text(self.ws.atom_files / "p001.jsonl", json.dumps({"chunk": read_json(self.ws.packets / "p001.json")["chunks"][0], "none": "not needed"}) + "\n")
        good = {"value": "medium", "text": "Keep 5 replicas, give shared_buffers 2 GB and wait 30 s before a failover.", "quote": "Keep 5 replicas of each shard"}
        for change, why in ((("5 replicas", "3 replicas"), "3"), (("2 GB", "8 GB"), "8 GB"), (("2 GB", "2 MB"), "2 MB"), (("30 s", "30 minutes"), "30 min"), (("30 s", "two minutes"), "2 min")):
            with self.subTest(change):
                write_text(self.ws.atom_files / "p002.jsonl", json.dumps(self.atom(**{**good, "text": good["text"].replace(*change)})) + "\n")
                digest.check_atoms(self.ws)
                self.assertEqual(read_jsonl(self.ws.atom_files / "p002.rejects.jsonl")[0]["why"], f"numbers not in the chunk: {why}")
        write_text(self.ws.atom_files / "p002.jsonl", json.dumps(self.atom(**good)) + "\n")
        self.assertTrue(self.read_twice()[1])

    def test_numbers_that_state_no_fact_need_no_evidence(self):
        for text, proof in (("1. Look first (2) at step 3 and the 2nd row.", "Look."), ("the clean ones appear", ""), ("wait 2 minutes", "wait two minutes"),
                            ("once in 1 hour", "once an hour"), ("50 percent", "50%"), ("wait 5 ms", "| Wait (ms) | 5 |"), ("10,000 rows", "10000 rows")):
            self.assertEqual(unproven(text, proof), [], text)
        self.assertEqual(unproven("Offer 3 options within 5 minutes.", "", counts=False), ["5 min"])

    def test_every_doubt_reaches_a_second_reader(self):
        """What words cannot decide is never refused by a script and never passes without a reader."""
        for text, quote, why in (("Always disable autovacuum on production servers.", "A partial index suits a sparse predicate", "few words"),
                                 ("A partial index does not suit a sparse predicate.", "A partial index suits a sparse predicate", "'not'"),
                                 ("A partial index must serve every sparse predicate.", "A partial index suits a sparse predicate", "'must' is not in"),
                                 ("A partial index suits a sparse predicate on three tables.", "A partial index suits a sparse predicate", "3 does not stand beside"),
                                 ("A partial index suits a sparse predicate of 0.01 of the rows.", "A partial index suits a sparse predicate", "0.01 does not stand beside")):
            with self.subTest(text):
                self.write(self.atom(text=text, quote=quote, value="low"))
                text, ok = digest.check_atoms(self.ws)
                self.assertFalse(ok)
                self.assertIn("p001: high-value or doubtful", text)
                self.assertIn(why, read_jsonl(self.ws.root / "kept/p001.jsonl")[0]["doubt"])
                self.assertEqual(digest.audit_list(self.ws, 0), "p001")
        self.assertIn("the source says 'may'", digest.doubts({"text": "It fails on old disks.", "quote": "It may fail on old disks"}, {"text": "It may fail on old disks."}))
        page = {"text": "Without a backup none of the lost files can be restored."}
        for text, doubtful in (("Without a backup the lost files can be restored.", True), ("Without a backup none of the lost files can be restored.", False)):
            self.assertEqual("same number of words like 'not'" in digest.doubts({"text": text, "quote": "none of the lost files can be restored"}, page), doubtful, text)

    def test_a_command_without_its_quotes_is_doubtful(self):
        """`--exec "make test"` became two arguments, and the second reader passed it (TRDD-5V5GPHSI)."""
        page = "Test each commit:\n\n```\n$ git rebase -i --exec \"make test\"\n$ git log --grep 'one word'\n```\n\nOr write `find . -name '*.c'` first. It's \"well known\"."
        for text, said in (("git rebase -i --exec make test runs the tests after each commit.", 'git rebase -i --exec "make test"'), ("Run `git rebase -i --exec make test`.", 'git rebase -i --exec "make test"'),
                           ("List them with find . -name *.c, then go on.", "find . -name '*.c'"), ('Run `git rebase -i --exec "make test"` often.', ""), ("Run git rebase -i --exec 'make test'.", ""),
                           ("It is well known.", ""), ("Use git rebase -i and its --exec option.", "")):
            self.assertEqual(digest.unquoted(text, page), said, text)
        self.assertIn('the source writes the command with quotes: git rebase -i --exec "make test"', digest.doubts({"text": "git rebase -i --exec make test runs them.", "quote": "Test each commit"}, {"text": page}))
        self.write(self.atom(text="A partial index suits a sparse predicate well.", quote="A partial index suits a sparse predicate", value="low"))
        self.assertTrue(digest.check_atoms(self.ws)[1], "plain statements of low value need no second reader")

    def test_a_sheet_shows_the_whole_section_once(self):
        """The head of a list limits every item, and a reader who does not see it calls a true statement wrong (TRDD-2HD0XNQ5)."""
        self.add("opt.md", "# Optimize\n\nIn the current version a table is analyzed only if all of these are true:\n\n1. Bit 2 of the mask is set.\n\n2. The table is no view.\n\n"
                 "3. One of the following holds:\n\n   - An index has no statistics yet.\n\n   - The row count grew tenfold.\n\nFar below.")
        self.chunk = self.ingest()[1][-1]
        self.packets()
        write_text(self.ws.atom_files / "p001.jsonl", json.dumps({"chunk": read_json(self.ws.packets / "p001.json")["chunks"][0], "none": "not needed"}) + "\n")
        rows = [self.atom(text="Optimize may analyze a table when an index has no statistics yet.", quote="An index has no statistics yet"),
                self.atom(text="Optimize may analyze a table when its row count grew tenfold.", quote="The row count grew tenfold")]
        write_text(self.ws.atom_files / "p002.jsonl", "".join(json.dumps(a) + "\n" for a in rows))
        write_text(self.ws.atom_files / "p002.verify.jsonl", "")
        digest.check_atoms(self.ws)
        sheet, = (self.ws.root / "second-reading").glob("s*.md")
        self.assertEqual(sheet.read_text(encoding="utf-8").count("only if all of these are true:"), 1)
        self.assertIn("(the same text as in the block above)", sheet.read_text(encoding="utf-8"))

    def waiting_sheet(self):
        self.write(self.atom())
        digest.check_atoms(self.ws)
        self.write(kind=".verify")
        digest.check_atoms(self.ws)
        sheet, = (self.ws.root / "second-reading").glob("s*.md")
        return sheet, read_jsonl(self.ws.atoms)[0]["id"]

    def test_the_form_of_the_packet_review_counts_on_a_sheet(self):
        for said, ok in (({"atom": "", "verdict": "ok"}, True), ({"atom": "", "verdict": "drop", "reason": "misread"}, False)):
            with self.subTest(said):
                sheet, aid = self.waiting_sheet()
                self.assertIn('{"block":"<id>","verdict":"ok"}', sheet.read_text(encoding="utf-8"), "the form of the answer stands on the sheet")
                write_text(sheet.with_suffix(".jsonl"), json.dumps({**said, "atom": aid}) + "\n")
                self.assertEqual(digest.check_atoms(self.ws)[1], ok)
                self.assertEqual(len(read_jsonl(self.ws.atoms)), int(ok))
                for f in (self.ws.root / "second-reading").iterdir():
                    f.unlink()

    def test_a_statement_added_on_a_sheet_is_not_lost_unseen(self):
        """The first reader of the trial wrote a verdict and a new statement: only the verdict can count there."""
        sheet, aid = self.waiting_sheet()
        write_text(sheet.with_suffix(".jsonl"), json.dumps({"block": aid, "verdict": "ok"}) + '\n{"chunk": "p003", "text": "one more"}\n')
        text, ok = digest.check_atoms(self.ws)
        self.assertTrue(ok)
        self.assertIn(f'{sheet.stem}.jsonl answers its sheet; 1 lines of {sheet.stem}.jsonl do not count, the first: {{"chunk": "p003"', text)

    def test_a_packet_review_may_use_the_form_of_a_sheet(self):
        self.write(self.atom(), {"chunk": self.chunk["id"], "none": "nothing else"})
        digest.check_atoms(self.ws)
        aid = read_jsonl(self.ws.atoms)[0]["id"]
        self.write({"block": aid, "verdict": "ok"}, kind=".verify")
        self.assertTrue(digest.check_atoms(self.ws)[1])
        self.write({"block": aid, "verdict": "wrong", "reason": "misread"}, kind=".verify")
        digest.check_atoms(self.ws)
        self.assertEqual(read_jsonl(self.ws.atoms), [])

    def test_an_answer_that_does_not_count_is_named_and_put_aside(self):
        sheet, aid = self.waiting_sheet()
        write_text(sheet.with_suffix(".jsonl"), '{"chunk": "p003", "text": "one more"}\n{"block": "' + aid + '", "verd')
        self.assertIn(f"{sheet.stem}.jsonl", "".join(p.name for p in sheet.parent.iterdir()))
        digest.check_atoms(self.ws, save=False)
        self.assertTrue(sheet.with_suffix(".jsonl").exists(), "status changes nothing")
        text = digest.check_atoms(self.ws)[0]
        self.assertIn(f"{sheet.stem}.jsonl gives no verdict for {aid}; they wait for another reader; 2 lines of {sheet.stem}.jsonl do not count, the first: {{\"chunk\": \"p003\"", text)
        self.assertFalse(sheet.with_suffix(".jsonl").exists(), "or nobody would be asked again")
        self.assertTrue(sheet.exists())
        write_text(sheet.with_suffix(".jsonl"), json.dumps({"block": aid, "verdict": "ok"}) + "\n")
        self.assertTrue(digest.check_atoms(self.ws)[1])

    def test_high_value_statements_are_read_twice(self):
        self.write(self.atom())
        self.assertIn("not read twice 1 packets", digest.check_atoms(self.ws)[0])
        added = self.atom(topic="indexes", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate")
        first = {"atom": read_jsonl(self.ws.atoms)[0]["id"], "verdict": "ok"}
        self.write(added, kind=".verify")
        self.assertIn("not read twice 0 packets, 2 statements", digest.check_atoms(self.ws)[0], "a file without a verdict proves no reading")
        self.write(first, added, kind=".verify")
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok, "nobody has read what the second reader added")
        self.assertIn("not read twice 0 packets, 1 statements", text)
        sheet, = (self.ws.root / "second-reading").glob("s*.md")
        self.assertIn("Choose a partial index for a sparse predicate.\n--- source\n", sheet.read_text(encoding="utf-8"))
        self.assertNotIn("scale factor to 0.01 on tables", sheet.read_text(encoding="utf-8"))
        digest.check_atoms(self.ws)
        self.assertTrue(sheet.exists(), "a new check must not take the sheet from its reader")
        block = re.search(r"=== (a\w+)", sheet.read_text(encoding="utf-8")).group(1)
        write_text(sheet.with_suffix(".jsonl"), json.dumps({"block": block, "verdict": "wrong", "reason": "the source says suits"}) + "\n")
        self.assertFalse(digest.check_atoms(self.ws)[1])
        self.assertEqual(read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")[0]["why"], "the second reader says: the source says suits")
        self.assertEqual([a["topic"] for a in read_jsonl(self.ws.atoms)], ["vacuum"])
        self.assertFalse(digest.check_atoms(self.ws)[1], "a statement called wrong is not forgotten at the next check")
        rid = read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")[0]["id"]
        self.write(first, {**added, "text": "Prefer a partial index for a sparse predicate.", "fixes": rid}, kind=".verify")
        self.assertTrue(self.read_twice()[1])
        self.assertEqual(len(read_jsonl(self.ws.atoms)), 2)

    def test_a_reader_can_mend_a_statement_and_nobody_reads_the_packet_again(self):
        """One word was missing, and a new worker read 10,000 tokens to add it (TRDD-5V5GPHSI)."""
        def answer(**more):
            sheet, aid = self.waiting_sheet()
            write_text(sheet.with_suffix(".jsonl"), json.dumps({"block": aid, "verdict": "wrong", "reason": "only large ones", **more}) + "\n")
            return sheet, digest.check_atoms(self.ws)[0]

        sheet, out = answer(text="Set the autovacuum scale factor to 0.01 on each large table.")
        self.assertIn('add "text"', sheet.read_text(encoding="utf-8") if sheet.exists() else (self.ws.root / "second-reading").glob("s*.md").__next__().read_text(encoding="utf-8"), "the sheet says how")
        self.assertIn("p001: 1 statement mended by its second reader", out)
        mended, = read_jsonl(self.ws.atoms)
        self.assertEqual((mended["text"], mended["quote"], mended["value"]), ("Set the autovacuum scale factor to 0.01 on each large table.", "set it to 0.01 on each large table", "high"))
        self.assertIn("not read twice 0 packets, 1 statements", out, "somebody else reads it")
        self.assertEqual([r["why"] for r in read_jsonl(self.ws.root / "rejected.jsonl")], ["the second reader says: only large ones"], "the audit can tell")
        again = next(f for f in (self.ws.root / "second-reading").glob("s*.md") if mended["id"] in f.read_text(encoding="utf-8"))
        write_text(again.with_suffix(".jsonl"), json.dumps({"block": mended["id"], "verdict": "ok"}) + "\n")
        out, ok = digest.check_atoms(self.ws)
        self.assertTrue(ok, out)
        self.assertNotIn("mended", out)

    def test_a_correction_that_its_source_does_not_give_is_refused(self):
        sheet, aid = self.waiting_sheet()
        for text in ("Set the autovacuum scale factor to 0.07 on each large table.", "", 5, None):
            write_text(sheet.with_suffix(".jsonl"), json.dumps({"block": aid, "verdict": "wrong", "reason": "too wide", "text": text}) + "\n")
            self.assertIn("rejected 1 (the second reader says x1)", digest.check_atoms(self.ws, save=False)[0], text)
        write_text(sheet.with_suffix(".jsonl"), json.dumps({"block": aid, "verdict": "wrong", "reason": "too wide", "text": "Set the autovacuum scale factor to 0.07 on each large table."}) + "\n")
        digest.check_atoms(self.ws)
        self.assertEqual(read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")[0]["why"], "the second reader says: too wide; the text it gave instead was refused: numbers not in the chunk: 0.07")

    def test_a_reader_is_told_which_file_to_write(self):
        """Two bare paths made readers open the file they had to write; one gave up and one blamed the statement (TRDD-OSH1W8VI)."""
        self.write(self.atom())
        digest.check_atoms(self.ws)
        self.write({"atom": "a00000000", "verdict": "ok"}, kind=".verify")
        text = digest.check_atoms(self.ws)[0]
        self.assertLess(text.index('"statement review", "Read: '), text.index('"Write (does not exist yet): '))
        agent = (ROOT / "agents/forge-verifier.md").read_text(encoding="utf-8")
        self.assertIn("It does not exist yet, so reading it fails; that is normal", agent)
        self.assertIn("Write (may not exist yet): <ws>/second-reading/", (ROOT / "skills/forge-router/SKILL.md").read_text(encoding="utf-8"))

    def test_a_ceiling_stops_before_the_workers_start(self):
        text, ok = digest.packets(self.ws, 10000)
        self.assertTrue(ok)
        self.assertIn("expected model use from here to the end of the run", text)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["-w", str(self.ws.root), "ceiling", "1000", "set by the user"]), 0)
            self.assertEqual(cli.main(["-w", str(self.ws.root), "packets"]), 1)
        self.assertIn("STOP: that is over the ceiling", out.getvalue())
        self.assertIn("NEXT PACKETS", audit.status(self.ws), "a session that resumes must not start the workers")
        digest.ceiling(self.ws, 0, "the user lifted it")
        self.assertEqual([r["ceiling"] for r in read_jsonl(self.ws.root / "ceilings.jsonl")], [1000, 0])
        self.assertTrue(digest.packets(self.ws, 10000)[1])
        self.assertIn("NEXT DIGEST", audit.status(self.ws))
        self.assertGreater(digest.expected(20000, 5), digest.expected(10000, 5))
        for limit, reason in ((-1, "why"), (5, " ")):
            with self.assertRaises(ForgeError):
                digest.ceiling(self.ws, limit, reason)

    def test_finished_packets_are_not_digested_again(self):
        self.write(self.atom())
        self.add("more.md", "# More\n\nVacuum freeze prevents transaction id wraparound on old tables in every database.")
        self.ingest()
        self.assertIn("1 to digest", digest.packets(self.ws, 10000)[0])
        self.assertEqual(digest.pending(self.ws), ["p002"])


class Earlier(ForgeCase):
    def test_a_run_of_an_earlier_version_goes_on(self):
        """Ids were made of the text without its signs. New ones would send the whole run to the workers again (TRDD-UZQQB5G6)."""
        self.add("pg.md", TEXT + " Restart when lag > 10.", kind="official")
        chunk, = self.ingest()[1]
        self.packets()
        said = ("Set the scale factor to 0.01 on large tables.", "A partial index suits a sparse predicate.", "A partial index stays small in memory.")
        rows = [{"chunk": chunk["id"], "topic": "vacuum", "type": "rule", "value": "high", "text": t, "quote": "set it to 0.01 on each large table"} for t in said]
        write_text(self.ws.atom_files / "p001.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        self.read_twice()
        verdicts = self.ws.atom_files / "p001.verify.jsonl"
        write_text(verdicts, verdicts.read_text(encoding="utf-8") + json.dumps({"atom": read_jsonl(self.ws.atoms)[2]["id"], "verdict": "drop", "reason": "said before"}) + "\n")
        self.assertTrue(digest.check_atoms(self.ws)[1])
        old = {chunk["id"]: "c" + short_hash(f"{chunk['sid']}\npg.md\n{norm(chunk['text'])}", 9)}
        old.update({"a" + short_hash(chunk["id"] + t, 8): "a" + short_hash(old[chunk["id"]] + norm(t), 8) for t in said})
        for f in (f for f in self.ws.root.rglob("*") if f.suffix in (".json", ".jsonl", ".md") and self.ws.sources not in f.parents):
            write_text(f, re.sub("|".join(old), lambda m: old[m.group()], f.read_text(encoding="utf-8")))
        before = read_jsonl(self.ws.atoms)
        self.assertEqual({a["id"] for a in before} - set(old.values()), set())
        self.assertEqual(self.ingest()[1][0]["id"], old[chunk["id"]])
        self.assertIn("0 to digest", digest.packets(self.ws, 10000)[0])
        text, ok = digest.check_atoms(self.ws)
        self.assertTrue(ok, text)
        self.assertEqual(read_jsonl(self.ws.atoms), before)


class Leaving(ForgeCase):
    """A section that leaves the corpus or the scope costs the others no new digest (TRDD-ISDU5HJ2)."""

    def setUp(self):
        super().setUp()
        self.add("pg.md", TEXT, kind="official")
        self.one, self.two = self.ingest(limit=40)[1]
        self.packets()

    def work(self, *more):
        rows = [{"chunk": self.one["id"], "topic": "vacuum", "type": "rule", "value": "high", "text": "Set the scale factor to 0.01 on large tables.", "quote": "set it to 0.01 on each large table"},
                {"chunk": self.two["id"], "topic": "indexes", "type": "fact", "value": "high", "text": "A partial index suits a sparse predicate.", "quote": "A partial index suits a sparse predicate"}, *more]
        write_text(self.ws.atom_files / "p001.jsonl", "".join(json.dumps(r) + "\n" for r in rows))

    def left(self):
        text, ok = digest.check_atoms(self.ws)
        self.assertTrue(ok, text)
        return [a["chunk"] for a in read_jsonl(self.ws.atoms)]

    def test_the_others_keep_their_results(self):
        self.work()
        self.assertTrue(self.read_twice()[1])
        before = (self.ws.atom_files / "p001.jsonl").read_text(encoding="utf-8")
        digest.scope(self.ws, "Indexes", "r", None)
        self.assertIn("0 to digest", digest.packets(self.ws, 10000)[0])
        self.assertEqual(self.left(), [self.one["id"]])
        sheet = (self.ws.packets / "p001.md").read_text(encoding="utf-8")
        self.assertEqual((self.one["id"] in sheet, "partial index" in sheet), (True, False))
        self.assertEqual(read_json(self.ws.packets / "p001.json")["tokens"], self.one["tokens"])
        digest.scope(self.ws, ".", "r", None)
        digest.packets(self.ws, 10000)
        self.assertEqual(self.left(), [])
        self.assertEqual(digest.audit_list(self.ws, 1), "none left to verify")
        write_text(self.ws.scope, "")  # and all of it comes back
        self.assertIn("0 to digest", digest.packets(self.ws, 10000)[0])
        self.assertEqual(self.left(), [self.one["id"], self.two["id"]])
        self.assertEqual((self.ws.atom_files / "p001.jsonl").read_text(encoding="utf-8"), before)

    def test_a_refused_statement_of_a_section_that_left_holds_nothing_up(self):
        self.work({"chunk": self.two["id"], "topic": "indexes", "type": "fact", "value": "high", "text": "A partial index holds 77 rows at most.", "quote": "A partial index suits a sparse predicate"})
        self.assertFalse(self.read_twice()[1])
        digest.scope(self.ws, "Indexes", "r", None)
        self.packets()
        self.left()

    def test_a_packet_that_waits_is_written_afresh(self):
        digest.scope(self.ws, "Indexes", "r", None)
        self.assertIn("1 to digest", digest.packets(self.ws, 10000)[0])
        self.assertNotIn("partial index", "".join(f.read_text(encoding="utf-8") for f in self.ws.packets.glob("*.md")))

    def test_what_only_differed_from_a_section_that_left_is_digested_in_full(self):
        self.work()
        self.assertTrue(self.read_twice()[1])
        words = " ".join(f"word{n}" for n in range(60))
        self.add("a.md", f"# A\n\n{words}")
        self.add("b.md", f"# B\n\n{words} and a tail")
        first, second = [c for c in self.ingest(limit=400)[1] if "word1" in c["text"]]
        self.assertEqual(second["near"], first["id"])
        digest.packets(self.ws, 10000)
        pid = digest.pending(self.ws)[-1]
        self.assertIn("extract only what differs", (self.ws.packets / f"{pid}.md").read_text(encoding="utf-8"))
        write_text(self.ws.atom_files / f"{pid}.jsonl", "".join(json.dumps({"chunk": c, "none": "words"}) + "\n" for c in read_json(self.ws.packets / f"{pid}.json")["chunks"]))
        sources.remove(self.ws, first["sid"])
        self.ingest(limit=400)
        self.assertIn("1 to digest", digest.packets(self.ws, 10000)[0])
        fresh, = digest.pending(self.ws)
        self.assertEqual(read_json(self.ws.packets / f"{fresh}.json")["chunks"], [second["id"]])
        self.assertNotIn("extract only what differs", (self.ws.packets / f"{fresh}.md").read_text(encoding="utf-8"))
        write_text(self.ws.atom_files / f"{fresh}.jsonl", json.dumps({"chunk": second["id"], "none": "words"}) + "\n" + json.dumps(
            {"chunk": second["id"], "topic": "vacuum", "type": "fact", "value": "high", "text": "The tail has 77 words in it.", "quote": "word58 word59 and a tail"}) + "\n")
        digest.check_atoms(self.ws)
        self.assertFalse(digest.check_atoms(self.ws)[1], "a refused line counts, although the section has left another packet")

    def test_a_packet_that_waits_follows_the_section_it_differs_from(self):
        words = " ".join(f"word{n}" for n in range(60))
        self.add("a.md", f"# A\n\n{words}")
        self.add("b.md", f"# B\n\n{words} and a tail")
        first, _ = [c for c in self.ingest(limit=400)[1] if "word1" in c["text"]]
        digest.packets(self.ws, 10)
        self.assertIn("extract only what differs", "".join(f.read_text(encoding="utf-8") for f in self.ws.packets.glob("*.md")))
        sources.remove(self.ws, first["sid"])
        self.ingest(limit=400)
        digest.packets(self.ws, 10)
        text = "".join(f.read_text(encoding="utf-8") for f in self.ws.packets.glob("*.md"))
        self.assertEqual(("and a tail" in text, "extract only what differs" in text), (True, False))

    def test_lists_of_packets_that_are_gone_go_too(self):
        self.work()
        self.read_twice()
        write_text(self.ws.root / "kept/p009.jsonl", "")
        digest.check_atoms(self.ws)
        self.assertEqual([f.name for f in (self.ws.root / "kept").iterdir()], ["p001.jsonl"])


class Restricted(ForgeCase):
    def test_copied_wording_is_rejected(self):
        self.add("book.md", TEXT, license="All rights reserved")
        c = self.ingest()[1][0]
        self.packets()
        row = {"chunk": c["id"], "topic": "indexes", "type": "fact", "value": "high", "quote": "A partial index suits a sparse predicate",
               "text": "A partial index suits a sparse predicate because it stores only the matching rows and stays small in memory."}
        write_text(self.ws.atom_files / "p001.jsonl", json.dumps(row))
        self.assertFalse(digest.check_atoms(self.ws)[1])
        self.assertIn("reword", read_jsonl(self.ws.atom_files / "p001.rejects.jsonl")[0]["why"])

    def test_prose_does_not_pass_as_a_constant(self):
        """Values may stand as they are, but any sentence could be called a constant (TRDD-VBQ4PUZ3)."""
        table = "shared_buffers 128MB work_mem 4MB maintenance_work_mem 64MB effective_cache_size 4GB wal_buffers 16MB max_connections 100 random_page_cost 4.0 checkpoint_timeout 5min"
        prose = "A partial index suits a sparse predicate because it stores only the matching rows and stays small in memory."
        self.add("book.md", f"# Values\n\n{table}\n\n{prose}", license="All rights reserved")
        c = self.ingest()[1][0]
        for text, copied in ((table, False), (prose, True)):
            a = {"topic": "indexes", "type": "constant", "value": "low", "text": text, "quote": text}
            self.assertEqual("reword" in (digest.judge_atom(a, c, {}) or ""), copied, text)


class Unspaced(ForgeCase):
    """Chinese and Japanese put no space between words, so every rule that counts words was blind or refused good work (TRDD-F6G3AALD, TRDD-CLAOH9Z3)."""

    ZH = ("自动清理进程会定期回收已删除行占用的空间。对于超过一亿行的大表，应当把比例因子设置为0.01，因为默认值0.2会等待两千万行失效之后才开始清理。"
          "如果长事务一直保持打开状态，清理进程就不能回收任何空间，表会持续膨胀。因此必须监控最老的事务，并且设置空闲事务的超时时间。")
    JA = "データベースの掃除は毎晩行います。大きな表では係数を小さくしてください。"

    def judged(self, text, quote, source=None, **more):
        return digest.judge_atom({"topic": "vacuum", "type": "rule", "value": "high", "text": text, "quote": quote, **more}, {"text": source or self.ZH, "reuse": "verbatim", **more}, {})

    def test_quotes_and_statements_of_a_fitting_length_pass(self):
        for text, quote in (("清理进程会定期回收空间，不能停用。", "表会持续膨胀。因此"), ("大表的比例因子应设为0.01。", "应当把比例因子设置为0.01"), ("长事务会阻止清理回收空间。", "长事务一直保持打开状态，清理进程就不能回收"), ("监控最老的事务。", "必须监控最老的事务")):
            self.assertIsNone(self.judged(text, quote), text)
        self.assertIsNone(self.judged("大きな表では係数を小さくする。", "表では係数を小さく", self.JA))
        self.assertIsNone(self.judged("ทำความสะอาดตารางทุกคืนเสมอ", "ตารางทำทุกคืน", "การทำความสะอาดตารางทำทุกคืน"))
        self.assertIn("quote is not", self.judged("清理进程会定期回收空间。", "应当把比例因子设置为0.02"))
        self.assertIn("quote too short", self.judged("清理进程会定期回收空间。", "空间"))
        self.assertIn("text too short", self.judged("回收空间。", "定期回收已删除行占用的空间"))

    def test_a_reader_sees_what_no_script_can_judge(self):
        chunk = {"text": self.ZH, "reuse": "verbatim"}
        for text in ("清理进程会定期回收已删除行占用的空间。", "Autovacuum gives back the space of dead rows at intervals."):
            self.assertIn("language", digest.doubts({"text": text, "quote": "自动清理进程会定期回收已删除行占用的空间"}, chunk))
        self.assertEqual(digest.doubts({"text": "A partial index suits a sparse predicate.", "quote": "A partial index suits a sparse predicate"}, {"text": TEXT}), "")
        self.assertEqual(len(content_words("清理进程") & content_words("定期清理进程表")), 3)

    def test_numbers_in_words_are_evidence(self):
        """'两个月' stood in the source, and '2 months' was refused (TRDD-F6G3AALD)."""
        for source, text in (("两个月内提交", "Send it within 2 months."), ("保留三十天", "Kept for 30 days."), ("超过两千万行", "Above 20000000 rows."), ("超过两千万行", "Above 20 million rows."), ("一百二十五个", "125 of them"), ("二〇二四年", "since 2024"),
                             ("1.5亿行", "150000000 rows"), ("三万亿", "3000000000000 of them"), ("十二个", "12 of them"), ("データを二十日間", "for 20 days")):
            self.assertEqual(unproven(text, source), [], (source, text))
        self.assertEqual(unproven("Send it within 3 months and 45 days.", "两个月内提交"), ["3 months", "45 days"])
        for source, text, lost in (("两个月内提交", "within 2 years", ["2 years"]), ("两个月内提交", "2 GB of it", ["2 GB"]), ("三十分钟之后", "after 30 seconds", ["30 s"]), ("二十四小时", "within 24 hours", []), ("五年", "for 5 years", []), ("三週間以内", "within 3 weeks", []),
                                   ("2个月内提交", "within 2 years", ["2 years"]), ("2 个月内提交", "within 2 months", []), ("保留30天", "30 GB kept", ["30 GB"]), ("30天", "kept for 30 days", []), ("5月3日", "on May 3", []), ("2024年", "since 2024", []), ("within 2 months", "2个月内提交", []),
                                   ("within 2 months", "2年内提交", ["2 years"]), ("百分之十的行", "10% of the rows", []),
                                   ("保留5天", "kept for 5 days", []), ("设置为5", "set to 5", []), ("保留３０天，占１０％", "30 days, 10%", []), ("10周年", "after 10 years", []), ("on May 3", "在5月3日", []), ("最多3个", "at most 4", ["4"]), ("最多五个", "5 GB at most", []), ("超过两千万行", "2 rows", ["2"])):
            self.assertEqual(unproven(text, source), lost, (source, text))
        chunk = {"text": "两个月内提交简要说明。其他文件应当在五天之内补交。\n\n表格最多有七页。", "reuse": "verbatim"}
        self.assertIn("7 does not stand beside", digest.doubts({"text": "Send the form within 7 days.", "quote": "两个月内提交简要说明"}, chunk).replace("7 days", "7"))

    def test_a_reason_in_chinese_has_words(self):
        self.assertEqual([length(t) >= 4 for t in ("不同的条件下都成立，一个是默认值", "两者都对", "one two three four", "too short")], [True, False, True, False])
        self.assertIsNone(digest.drop_problem("a1", "doubtful: 官方文档说明相反的行为而且版本不同", set(), set(), set(), {}, {}))

    def test_copied_text_is_found(self):
        copied = self.judged(self.ZH[:60], self.ZH[:30], reuse="summarize")
        self.assertIn("reword", copied)
        self.assertIsNone(self.judged("比例因子设置为0.01更适合大表。", "应当把比例因子设置为0.01", reuse="summarize"), "ten characters are a term, no copy")
        self.add("book.md", "# 清理\n\n" + self.ZH, license="All rights reserved")
        self.ingest()
        write_text(self.ws.out / "x/skills/a/SKILL.md", "前言。" + self.ZH[20:90] + "结束。")
        text, ok = draft.check_overlap(self.ws, self.ws.out / "x")
        self.assertFalse(ok)
        self.assertRegex(text, r"copied passages: 1 .*\n.*: [34]\d words copied")
        write_text(self.ws.out / "x/skills/a/SKILL.md", "前言。" + self.ZH[20:40] + "结束。")
        self.assertTrue(draft.check_overlap(self.ws, self.ws.out / "x")[1])
        self.assertEqual(opening(self.ZH, 8), self.ZH[:13], "the audit ships, and gives the first words only")
        self.assertEqual(opening("One two three-four five six seven eight nine ten", 8), "One two three-four five six seven eight")

    def test_prose_of_any_language_is_held_to_the_copy_limit(self):
        for text, want in (("Ein partieller Index eignet sich für seltene Werte, weil er nur die passenden Zeilen speichert.", True), (self.ZH, True), ("Un index partiel convient aux valeurs rares, parce qu'il ne contient que les lignes utiles.", True),
                           ("Частичный индекс подходит для редких значений, потому что хранит только нужные строки.", True), ("PRAGMA incremental_vacuum(100) reclaims up to 100 pages.", True), ("btree hash gist spgist gin brin bloom rum hnsw ivfflat rtree bitmap skiplist zorder", False), ("max_connections 100 work_mem 4MB wal_buffers 16MB", False),
                           ("SQLITE_BUSY SQLITE_LOCKED SQLITE_FULL SQLITE_IOERR", False)):
            self.assertEqual(digest.is_prose(text), want, text)

    def test_the_places_of_a_text_fit_its_normal_form(self):
        r = random.Random(1)
        signs = "ab C.,·・ー數据データé\u0301①½²ﬁ_-0 9\nกำ。Ａ＿한글"
        for _ in range(300):
            text = unicodedata.normalize("NFC", "".join(r.choice(signs) for _ in range(30)))
            self.assertEqual(digest.flat(text)[0].strip(), norm(text), repr(text))


class Merge(ForgeCase):
    def setUp(self):
        super().setUp()
        self.add("a.md", TEXT, kind="official")
        self.add("b.md", "# Vacuum\n\nFor large tables set the autovacuum scale factor to 0.05 on each table, a common choice in forums.", kind="qa")
        a, b = self.ingest()[1]
        self.packets()
        rows = [{"chunk": a["id"], "topic": "vacuum", "type": "rule", "value": "high", "text": "Set the autovacuum scale factor to 0.01 on large tables.",
                 "quote": "set it to 0.01 on each large table"},
                {"chunk": b["id"], "topic": "vacuum", "type": "rule", "value": "low", "text": "Set the autovacuum scale factor to 0.05 on large tables.",
                 "quote": "set the autovacuum scale factor to 0.05"}]
        write_text(self.ws.atom_files / "p001.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        self.assertTrue(self.read_twice()[1])
        self.one, self.two = (x["id"] for x in read_jsonl(self.ws.atoms))

    def merged(self, text, dropped="", answers=None, compared=None, read=True):
        verdict = "same" if f"{self.one},{self.two}" in text else "overruled" if self.two in dropped else "apart"
        write_text(self.ws.merged / "vacuum.compared.tsv", f"{self.two}\t{verdict}\t{self.one}\tforum habit\n" if compared is None else compared)
        write_text(self.ws.merged / "vacuum.md", text)
        write_text(self.ws.merged / "vacuum.dropped.tsv", dropped)
        write_text(self.ws.merged / "vacuum.questions.tsv", f"1\tanswered\t{self.one}\n" if answers is None else answers)
        first = self.drops_read()
        return self.passages_read() if read and "merge review" in first[0] else first

    def passages_read(self, verdict="ok", name="merge-review.jsonl"):
        """Stand in for the reader of passages that may say something else than their statements."""
        said = re.findall(r"(?m)^=== (m\w+)", (self.ws.root / "merge-review.md").read_text(encoding="utf-8"))
        write_text(self.ws.root / name, "".join(json.dumps({"block": b, "verdict": verdict, "reason": "the statement says the opposite"}) + "\n" for b in said))
        return digest.check_merge(self.ws)

    def drops_read(self, verdict="ok"):
        """Stand in for the reader who checks why statements were left out."""
        first, sheet = digest.check_merge(self.ws), self.ws.root / "drop-review.md"
        if not sheet.exists():
            return first
        write_text(self.ws.root / "drop-review.jsonl", "".join(json.dumps({"block": b, "verdict": verdict, "reason": "both can stand"}) + "\n" for b in re.findall(r"(?m)^=== (d\w+)", sheet.read_text(encoding="utf-8"))))
        return digest.check_merge(self.ws)

    def beside(self, text, topic="indexes", **more):
        """A second merged topic whose only statement is `text`."""
        rows = [r for r in read_jsonl(self.ws.atoms) if r["topic"] != topic]
        extra = {**rows[0], "id": "a" + digest.short_hash(text, 8), "topic": topic, "text": text, "quote": text, **more}
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in [*rows, extra]))
        write_text(self.ws.merged / f"{topic}.md", f"{text} <!-- a:{extra['id']} -->")
        write_text(self.ws.merged / f"{topic}.questions.tsv", f"1\tanswered\t{extra['id']}\n")
        return digest.check_merge(self.ws)

    def test_the_number_of_a_version_proves_no_setting(self):
        rows = [{**r, "version": "99 and 500ms"} for r in read_jsonl(self.ws.atoms)]  # accepted before versions were checked
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in rows))
        text = f"On version 99 set the autovacuum scale factor to 0.01 on large tables, and the timeout to 500ms. <!-- a:{self.one},{self.two} -->"
        self.assertIn("numbers without evidence 500 ms in", self.merged(text)[0])

    def test_a_contradiction_between_two_topics_needs_a_decision(self):
        """Each merger sees one topic, so nobody had compared these (TRDD-Z9GUO0NA)."""
        rows = [{**r, "text": f"Set work_mem to {n} MB on every server."} for r, n in zip(read_jsonl(self.ws.atoms), (4, 8))]
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in rows))
        first = f"Set work_mem to 4 MB. <!-- a:{self.one} -->"
        self.assertTrue(self.merged(first, f"{self.two}\toverruled by {self.one}\n")[1])
        self.assertTrue(self.beside("Set work_mem to 4 MB for sorting.")[1], "the same value is no contradiction")
        self.assertTrue(self.beside("Set maintenance_work_mem to 64 MB.")[1], "another setting")
        text, ok = self.beside("Set work_mem to 64 MB for sorting.")
        self.assertFalse(ok)
        self.assertIn("1 settings have different values in several topics: work_mem.", text)
        shown = (self.ws.root / "across.md").read_text(encoding="utf-8")
        self.assertIn(f"vacuum:\n- [{self.one}] Set work_mem to 4 MB", shown)
        self.assertNotIn(self.two, shown, "a dropped statement is not in the text")
        one = re.search(r"=== (x\w{8}) \| work_mem", shown).group(1)
        for reason, passes in (("different conditions", False), ("the second is for sessions that sort", True)):
            write_text(self.ws.root / "across.tsv", f"{one}\t{reason}\n")
            self.assertEqual(digest.check_merge(self.ws)[1], passes, reason)
        self.assertFalse((self.ws.root / "across.md").exists())
        self.assertFalse(self.beside("Set work_mem to 128 MB for sorting.")[1], "the decision was about other statements")
        (self.ws.root / "across.md").unlink()
        self.assertFalse(digest.check_merge(self.ws, save=False)[1])
        self.assertFalse((self.ws.root / "across.md").exists(), "status writes nothing")

    def test_a_statement_that_is_dropped_but_still_cited_is_compared(self):
        rows = [{**r, "text": f"Set work_mem to {n} MB on every server."} for r, n in zip(read_jsonl(self.ws.atoms), (4, 8))]
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in rows))
        self.beside("Set `synchronous` to off, and work_mem = 4 MB.")
        write_text(self.ws.merged / "indexes.dropped.tsv", f"{read_jsonl(self.ws.atoms)[-1]['id']}\toff topic\n")
        self.merged(f"Set work_mem to 4 MB. <!-- a:{self.one} -->\n\nOr to 8 MB. <!-- a:{self.two} -->", f"{self.two}\toverruled by {self.one}\n")
        names = {name for _, name, _ in digest.across(self.ws, read_jsonl(self.ws.atoms))}
        self.assertEqual(names, {"work_mem"}, "`synchronous` stands in one topic only")

    def test_an_empty_merge_and_a_made_up_reason_do_not_pass(self):
        """All four passed "nothing lost" (TRDD-SXB62QZI)."""
        good = f"Set the scale factor to 0.01. <!-- a:{self.one} -->"
        for text, drop, why in ((f"<!-- a:{self.one},{self.two} -->", "", "the passage does not say it: "), (f"Follow the manual. <!-- a:{self.one},{self.two} -->", "", "the passage does not say it: "),
                                ("", f"{self.one}\t.\n{self.two}\t.\n", "is dropped for '.'"), (good, f"{self.two}\tduplicate\n", "a duplicate of nothing"),
                                (good, f"{self.two}\tDuplicate of a00000000\n", "a duplicate of a00000000, which is not cited"), (good, f"{self.two}\toverruled\n", "overruled by nothing"),
                                (good, f"{self.two}\toverruled by {self.two}\n", "which is not cited"), (good, f"{self.two}\tobsolete\n", "name the version"), (good, f"{self.two}\tdoubtful: odd\n", "in four words or more"),
                                (f"Set the scale factor to 0.05. <!-- a:{self.two} -->", f"{self.one}\tdoubtful: nobody else says so here\n", "a firm source says it")):
            with self.subTest(why=why, drop=drop):
                report, ok = self.merged(text, drop)
                self.assertFalse(ok)
                self.assertIn(why, report)
        for reason in (f"Duplicate of {self.one}", f"overruled by {self.one}", "obsolete in version 14", "off topic", "trivial", "doubtful: no other source gives such a value"):
            self.assertTrue(self.merged(good, f"{self.two}\t{reason}\n")[1], reason)

    def test_a_second_reader_checks_why_statements_were_left_out(self):
        """The trial lost statements as "overruled" by others that speak of something else."""
        good, drop = f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\toverruled by {self.one}\n"
        self.assertTrue(self.merged(good, drop)[1])
        (self.ws.root / "drop-review.jsonl").unlink()
        text, ok = digest.check_merge(self.ws)
        self.assertFalse(ok)
        self.assertIn("1 statements were left out, whole or in part, and nobody has checked why: start forge-verifier with three lines: \"drop review\", \"Read: ", text)
        sheet = (self.ws.root / "drop-review.md").read_text(encoding="utf-8")
        self.assertRegex(sheet, rf"=== d\w+ \| vacuum \| overruled by {self.one} \| DROP\nSet the autovacuum scale factor to 0.05 on large tables.\n--- statements\n\[{self.one}\] Set the autovacuum")
        text, ok = self.drops_read("wrong")
        self.assertFalse(ok)
        self.assertIn(f"{self.two} must come back, it is not overruled: both can stand", text)
        self.assertTrue(self.merged(good, f"{self.two}\tduplicate of {self.one}\n")[1])
        self.assertNotIn("drop review", digest.check_merge(self.ws)[0], "its words stand in the other statement")

    def test_an_order_is_left_out_as_withheld_and_what_hangs_on_it_too(self):
        """It had to go "as off topic", and the reader of the reasons rightly brought it back: a circle (TRDD-5V5GPHSI)."""
        rows = read_jsonl(self.ws.atoms)
        order = {**rows[1], "id": "a11111111", "text": "Find bloated tables with the `bloat.py` script of the kit.", "quote": "x"}
        output = {**rows[1], "id": "a22222222", "text": "TRUNCATED=1 in its output means that the scan stopped early.", "quote": "x"}
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in (*rows, order, output)))
        good = f"Set the scale factor to 0.01. <!-- a:{self.one},{self.two} -->"
        beside = "".join(f"{i}\tapart\t{self.one}\tspeaks of a script of the kit, not of a setting\n" for i in ("a11111111", "a22222222"))

        def left(*reasons):
            self.merged(good, "".join(f"{i}\t{why}\n" for i, why in zip(("a11111111", "a22222222"), reasons)), compared=f"{self.two}\tsame\t{self.one}\tforum habit\n{beside}")
            return digest.check_merge(self.ws)

        text, ok = left("withheld", "useless without a11111111")
        self.assertTrue(ok, text)
        sheet = [json.loads(line)["block"] for line in (self.ws.root / "drop-review.jsonl").read_text(encoding="utf-8").split("\n") if line]
        self.assertEqual(len(sheet), 1, "a script can see that it is an order; whether the other hangs on it only a reader can")
        self.assertIn("a22222222 is dropped as withheld, and does not tell the reader to run a file", left("withheld", "withheld")[0])
        self.assertIn("a22222222 is dropped as useless without a11111111, which is not withheld", left("trivial", "useless without a11111111")[0])
        self.assertIn("is dropped as useless without nothing", left("withheld", "useless without the script")[0])

    def test_a_later_reader_cannot_overwrite_an_earlier_one(self):
        """All readers of one kind wrote into one file, and one of them did not keep the lines of the others: seven verdicts were gone (TRDD-5V5GPHSI)."""
        def asked(reason):
            self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\t{reason}\n")
            (self.ws.root / "drop-review.jsonl").unlink(missing_ok=True)
            text = digest.check_merge(self.ws)[0]
            return Path(re.search(r'"Write \((.*?)\): ([^"]+)"', text)[2]), re.search(r"(?m)^=== (d\w+)", (self.ws.root / "drop-review.md").read_text(encoding="utf-8"))[1], text

        first, block, text = asked(f"overruled by {self.one}")
        self.assertEqual((first.parent, first.exists()), (self.ws.root / "drop-review", False))
        self.assertIn("Write (does not exist yet)", text)
        write_text(first, "all is well\n")
        self.assertRegex(digest.check_merge(self.ws)[0], r"Write \(write it anew, no line in it counts\).*1 lines of drop-review.jsonl do not count")
        write_text(first, json.dumps({"block": block, "verdict": "ok"}) + "\n")
        self.assertTrue(digest.check_merge(self.ws)[1])
        second, other, _ = asked("doubtful: no other source gives such a value")
        self.assertNotEqual((first, block), (second, other))
        write_text(second, json.dumps({"block": other, "verdict": "wrong", "reason": "both can stand"}) + "\n")
        self.assertIn("must come back", digest.check_merge(self.ws)[0])
        write_text(self.ws.root / "drop-review.jsonl", json.dumps({"block": other, "verdict": "ok"}) + "\n")
        self.assertIn("must come back", digest.check_merge(self.ws)[0], "of two readers the one who objects counts")
        (self.ws.root / "drop-review.jsonl").unlink()
        self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\toverruled by {self.one}\n")
        self.assertTrue(digest.check_merge(self.ws)[1])
        self.assertFalse((self.ws.root / "drop-review.jsonl").exists(), "the first verdict is still there, so the stand-in had nothing to read")

    def test_one_topical_sentence_cannot_carry_ten_statements(self):
        rows = read_jsonl(self.ws.atoms)
        many = [{**rows[0], "id": f"a{n:08d}", "text": f"Set the autovacuum scale factor to 0.01 when a large table has case {'abcdefghij'[n]}."} for n in range(10)]
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in many))
        text = f"Set the autovacuum scale factor to 0.01 on a large table. <!-- a:{','.join(r['id'] for r in many)} -->"
        self.assertIn("10 statements behind 12 words", self.merged(text, compared="")[0])

    def test_a_duplicate_must_stand_in_the_same_topic(self):
        self.beside("Set the autovacuum scale factor to 0.05 on large tables here.")
        other = read_jsonl(self.ws.atoms)[-1]["id"]
        report = self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\tduplicate of {other}\n")[0]
        self.assertIn(f"a duplicate of {other}, which is not cited", report)

    def test_the_audit_names_every_doubtful_drop(self):
        self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\tdoubtful: no other source gives such a value\n")
        audit.audit(self.ws, self.ws.out / "x")
        self.assertIn("- Statement dropped at merge: Set the autovacuum scale factor to 0.05 on large tables. Reason: doubtful: no other source", (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8"))

    def test_topic_packet_ranks_sources_and_marks_the_conflict(self):
        digest.topic_packets(self.ws, 18000)
        text = (self.ws.topics / "vacuum.md").read_text(encoding="utf-8")
        self.assertLess(text.index(self.one), text.index(self.two))
        self.assertIn(f"{self.one} vs {self.two}", text)

    def test_the_first_line_covers_all_topics(self):
        ok = self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\toverruled by {self.one}\n")
        self.assertEqual(ok[0].split("\n")[0], "topics ok 1 of 1; statements cited 1 of 2, dropped 1, of these high-value and not duplicates 0; passages that a second reader found right 0")
        rows = read_jsonl(self.ws.atoms)
        write_text(self.ws.atoms, "".join(json.dumps({**r, "value": "high"}) + "\n" for r in [*rows, {**rows[0], "id": "a0", "topic": "indexes"}]))
        self.assertTrue(digest.check_merge(self.ws)[0].startswith("topics ok 1 of 2; statements cited 1 of 3, dropped 1, of these high-value and not duplicates 1; passages that a second reader found right 0\n"))

    def test_the_audit_names_high_value_drops_with_their_reason(self):
        rows = read_jsonl(self.ws.atoms)
        write_text(self.ws.atoms, "".join(json.dumps({**r, "value": "high"}) + "\n" for r in rows))
        self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\toverruled by {self.one}\n")
        write_text(self.ws.out / "x/.claude-plugin/plugin.json", "{}")
        audit.audit(self.ws, self.ws.out / "x")
        self.assertIn(f"- High-value statement dropped at merge: {rows[1]['text']} Reason: overruled by \"{rows[0]['text']}\"", (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8"))
        self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\tduplicate of {self.one}\n")
        audit.audit(self.ws, self.ws.out / "x")
        self.assertNotIn("High-value statement dropped", (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8"))

    def test_community_knowledge_is_listed_for_confirmation(self):
        digest.topic_packets(self.ws, 18000)
        packet = (self.ws.topics / "vacuum.md").read_text(encoding="utf-8")
        self.assertIn(f"## Community statement: firm statements on the same matter\n- {self.two}: {self.one}\n", packet, "without a setting name shared words decide")
        rows = read_jsonl(self.ws.atoms)
        for r, text in zip(rows, ("work_mem holds for each sort or hash.", "Keep work_mem times max_connections under 25% of RAM.")):
            r.update(text=text, value="high")
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in rows))
        text = digest.topic_packets(self.ws, 18000)[0]
        self.assertIn(f"same matter\n- {self.two}: {self.one}", (self.ws.topics / "vacuum.md").read_text(encoding="utf-8"))
        self.assertIn("vacuum\tcore\t2\t1\t2\t", text)
        self.assertIn("UNCONFIRMED vacuum (core): 1 high-value statements\n", text)
        listed = (self.ws.root / "unconfirmed.md").read_text(encoding="utf-8")
        self.assertIn(f"- [{self.two}] Keep work_mem times", listed)
        self.assertNotIn(self.one, listed)

    def test_snippets_of_the_community_count_as_unconfirmed(self):
        rows = read_jsonl(self.ws.atoms)
        rows[1].update(type="template", text="Node.js: { prepare: false }")
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in rows))
        self.assertEqual(digest.unconfirmed(self.ws), {self.two})

    def test_community_statements_beside_firm_ones_are_named(self):
        both = f"Set the scale factor to 0.01, not 0.05. <!-- a:{self.one},{self.two} -->"
        self.assertTrue(self.merged(both)[1])
        write_text(self.ws.atoms, self.ws.atoms.read_text(encoding="utf-8").replace("Set the autovacuum scale factor to 0.05 on large tables.", "Restart 0.05 often."))
        self.assertIn(f"shown as confirmed: {self.two};", self.merged(both, compared="")[0])

    def test_any_firm_statement_of_the_topic_may_decide_and_none_of_another(self):
        atoms = read_jsonl(self.ws.atoms)
        far = {**next(a for a in atoms if a["id"] == self.one), "id": "a0000beef", "text": "Freeze old rows before the wraparound limit."}
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in [*atoms, far]))
        self.assertEqual([others for _, others in digest.counterparts([*atoms, far], digest.firm_ids(self.ws))], [[self.one]], "it is not on the list of the packet")
        text = f"Set the scale factor to 0.01. <!-- a:{self.one} -->\n\nSome use 0.05. <!-- a:{self.two} -->\n\nFreeze old rows before the wraparound limit. <!-- a:a0000beef -->"
        self.assertNotIn("has no verdict", self.merged(text, compared=f"{self.two}\tapart\ta0000beef\tone is about freezing\n")[0])
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in [*atoms, {**far, "topic": "indexes"}]))
        self.assertIn("has no verdict", self.merged(text, compared=f"{self.two}\tapart\ta0000beef\tone is about freezing\n")[0])

    def test_each_comparison_needs_a_verdict_that_the_text_follows(self):
        one, two = self.one, self.two
        both, apart = f"Set the scale factor to 0.01, not 0.05. <!-- a:{one},{two} -->", f"Set the scale factor to 0.01. <!-- a:{one} -->\n\nSome set the scale factor to 0.05. <!-- a:{two} -->"
        for text, line, why in ((apart, "", "has no verdict"), (apart, f"{two}\tapart\ta00000000\tx", "has no verdict"), (apart, f"{two}\tfine\t{one}\tx", "has no verdict"),
                                (apart, f"{two}\tsame\t{one}\t", "cite both in one mark"), (apart, f"{two}\toverruled\t{one}\t", "but still cited"), (apart, f"{two}\tapart\t{one}\t", "say in what they differ")):
            with self.subTest(why):
                report, ok = self.merged(text, compared=line + "\n")
                self.assertFalse(ok)
                self.assertIn(why, report)
        report, ok = self.merged(apart, compared=f"{two}\tapart\t{one}\tfor test servers\n")
        self.assertTrue(ok, report)
        self.assertIn(f"note: {two} kept beside {one}: for test servers", report)
        self.assertTrue(self.merged(both)[1])

    def test_outdated_advice_meets_the_setting_that_replaced_it(self):
        """The real sentences of the trial: the advice never names the setting."""
        rows = [{"id": "f1", "text": "Protocol-level prepared plans in transaction pooling need max_prepared_statements set to a non-zero value."},
                {"id": "f2", "text": "Autovacuum workers do not count toward the connection limits."}]
        for i, text in enumerate(("Use unnamed prepared statements to avoid this; most ORMs do it automatically.", "For JDBC, set prepareThreshold=0 to disable prepared statements.",
                                  "Named prepared statements break under transaction-mode pooling: the next request can land on a different connection.")):
            self.assertEqual(digest.counterparts([*rows, {"id": f"c{i}", "text": text}], {"f1", "f2"}), [(f"c{i}", ["f1"])], text)

    def test_the_audit_lists_only_what_stays_unconfirmed(self):
        write_text(self.ws.atoms, self.ws.atoms.read_text(encoding="utf-8").replace('"value": "low"', '"value": "high"'))
        write_text(self.ws.out / "x/.claude-plugin/plugin.json", "{}")

        def listed(*merge, **kw):
            self.merged(*merge, **kw)
            audit.audit(self.ws, self.ws.out / "x")
            return "factor to 0.05 on large tables" in (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8").partition("## Not confirmed")[2]

        apart = f"Set the scale factor to 0.01. <!-- a:{self.one} -->\n\nSome use 0.05. <!-- a:{self.two} -->"
        self.assertTrue(listed(apart))
        self.assertFalse(listed(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\toverruled by {self.one}\n"))
        self.assertFalse(listed(f"Both. <!-- a:{self.one},{self.two} -->"))

    def test_the_same_words_in_an_official_source_confirm(self):
        self.assertEqual(digest.firm_ids(self.ws), {self.one})
        official = read_jsonl(self.ws.sources_db)[0]["sid"]
        rows = read_jsonl(self.ws.chunks)
        rows[1]["also"] = [f"{official}/a.md"]
        write_text(self.ws.chunks, "".join(json.dumps(r) + "\n" for r in rows))
        self.assertEqual(digest.firm_ids(self.ws), {self.one, self.two})

    def test_versions_without_a_changelog_are_reported(self):
        self.assertNotIn("NO CHANGELOG", digest.topic_packets(self.ws, 9000)[0])
        self.add("c.md", "# C\n\nVersion bound text about vacuum settings.", version="17")
        self.assertIn("NO CHANGELOG", digest.topic_packets(self.ws, 9000)[0])
        self.add("d.md", "# D\n\nWhat changed in the newest version.", kind="changelog")
        self.assertNotIn("NO CHANGELOG", digest.topic_packets(self.ws, 9000)[0])

    def test_conflict_marks(self):
        def pair(a, b):
            return bool(digest.conflicts([{"id": "a1", "text": a}, {"id": "a2", "text": b}]))

        self.assertTrue(pair("Set idle_session_timeout to 60s as a session setting.", "End idle sessions after 30 seconds with idle_session_timeout set to 30s."))
        self.assertTrue(pair("Use a partial index for sparse predicates.", "Never use a partial index for sparse predicates."))
        self.assertFalse(pair("Set statement_timeout to 30s as a recommended session setting.", "Set lock_timeout to 10s as a recommended session setting."))
        self.assertFalse(pair("Autovacuum never issues VACUUM FULL because it aims at steady disk usage.", "Routine vacuuming aims for steady disk usage between runs."))

    def test_every_atom_needs_a_fate(self):
        good = f"# Vacuum\n\nSet the scale factor to 0.01. <!-- a:{self.one} -->\n"
        self.assertIn("neither cited nor dropped", self.merged(good)[0])
        self.assertTrue(self.merged(good, f"{self.two}\toverruled by {self.one}, the official value\n")[1])

    def test_a_number_must_stand_in_the_statements_of_its_own_mark(self):
        """The mark at the end of a paragraph vouched for every number in it, so two values could change places (TRDD-5V5GPHSI)."""
        text = f"Set the scale factor to 0.05 on large tables. <!-- a:{self.one} --> Some set the scale factor to 0.05. <!-- a:{self.two} -->"
        found, ok = self.merged(text, compared=f"{self.two}\tapart\t{self.one}\ta habit\n")
        self.assertFalse(ok)
        self.assertIn("numbers without evidence 0.05 in 'Set the scale factor to 0.05 on large...'; another mark of this paragraph holds 0.05, so name that statement here too", found)
        for fine in (text.replace("0.05 on large", "0.01 on large"), f"Set the scale factor to 0.01 or 0.05. <!-- a:{self.one} --> <!-- a:{self.two} -->"):
            found, ok = self.merged(fine, compared=f"{self.two}\tapart\t{self.one}\ta habit\n")
            self.assertTrue(ok, found)
        self.assertEqual(digest.marked("One <!-- a:a1 --> two <!-- a:a2 --><!-- a:a3 -->, three.", "Lead:"), [["Lead:\nOne", {"a1"}], ["two , three.", {"a2", "a3"}]])
        self.assertEqual(digest.marked("## Head\nText <!-- a:a1 -->"), [["Text", {"a1"}]])

    def test_a_passage_that_may_say_something_else_is_read_again(self):
        """Nobody compared the merged references with their statements: a rule turned into its opposite passed (TRDD-5V5GPHSI)."""
        drop, mark = f"{self.two}\toverruled by {self.one}\n", f"<!-- a:{self.one} -->"
        for text, why in (("Do not set the scale factor to 0.01 on large tables.", "only one of passage and statements has a 'not' or 'without'"), ("Always set the scale factor to 0.01 on large tables.", "'Always' is not in the statements"),
                          ("Set the scale factor to 0.01 with `--analyze`.", "--analyze is not in the statements"),
                          ("A shop in spring sells yellow flowers to people from town, and its scale factor is 0.01 for large bunches.", "shares few words with its statements")):
            with self.subTest(text):
                found, ok = self.merged(f"## Large tables\n\n{text} {mark}", drop, read=False)
                self.assertFalse(ok)
                self.assertRegex(found, r'1 passages of merged/ may say something else than their statements: start forge-verifier with three lines: "merge review", "Read: .*merge-review.md", "Write \(does not exist yet\): .*merge-review/\w{8}.jsonl"; then run check-merge again')
                sheet = (self.ws.root / "merge-review.md").read_text(encoding="utf-8")
                self.assertRegex(sheet, rf"(?m)^=== m\w{{10}} \| merged/vacuum.md \| Large tables \| FACT \| look at: {re.escape(why)}\n{re.escape(text)}\n--- statements\n\[{self.one}\] Set the autovacuum")
                before = {p: p.read_bytes() for p in self.ws.root.rglob("*") if p.is_file()}
                self.assertFalse(digest.check_merge(self.ws, save=False)[1])
                self.assertEqual(before, {p: p.read_bytes() for p in self.ws.root.rglob("*") if p.is_file()}, "a look at the progress writes nothing")
                found, ok = self.passages_read("wrong")
                self.assertFalse(ok)
                self.assertIn(f"the second reader says of '{' '.join(text.split()[:8])}...': the statement says the opposite", found)
                found, ok = self.passages_read("ok") if (self.ws.root / "merge-review.md").exists() else (found, ok)
        found, ok = self.merged(f"Set the scale factor to 0.01 on large tables. {mark}", drop, read=False)
        self.assertTrue(ok, found)
        self.assertFalse((self.ws.root / "merge-review.md").exists(), "a passage without a sign needs no reader")

    def test_a_verdict_on_a_passage_counts_for_these_words_and_statements_only(self):
        drop, mark = f"{self.two}\toverruled by {self.one}\n", f"<!-- a:{self.one} -->"
        self.merged(f"Never set it above 0.01 on large tables. {mark}", drop, read=False)
        found, ok = self.passages_read(name="merge-review/one.jsonl")
        self.assertTrue(ok, found)
        self.assertIn("passages that a second reader found right 1\n", found)
        self.assertFalse(self.merged(f"Never set it above 0.01 on tables. {mark}", drop, read=False)[1])
        self.merged(f"Never set it above 0.01 on large tables. {mark}", drop, read=False)
        rows = [{**r, "text": r["text"].replace("Set", "Try")} for r in read_jsonl(self.ws.atoms)]
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in rows))
        self.assertIn("may say something else", digest.check_merge(self.ws)[0], "another statement behind it")

    def test_a_long_sheet_is_read_in_parts(self):
        drop, mark = f"{self.two}\toverruled by {self.one}\n", f"<!-- a:{self.one} -->"
        text = "\n\n".join(f"{word} set the scale factor to 0.01 on large tables. {mark}" for word in ("Never", "Always", "Only"))
        with mock.patch.object(digest, "SHEET", 2):
            self.assertIn("3 passages of merged/ may say something else than their statements, 2 of them are on the sheet: start", self.merged(text, drop, read=False)[0])
            self.assertIn("1 passages of merged/ may say", self.passages_read(name="merge-review/one.jsonl")[0])
            self.assertTrue(self.passages_read(name="merge-review/two.jsonl")[1])

    def test_a_script_that_knows_no_sign_in_a_language_leaves_it_to_the_reader(self):
        drop, mark = f"{self.two}\toverruled by {self.one}\n", f"<!-- a:{self.one} -->"
        rows = [{**r, "text": "大きな表では自動バキュームの係数を0.01に設定する。" if r["id"] == self.one else r["text"]} for r in read_jsonl(self.ws.atoms)]
        write_text(self.ws.atoms, "".join(json.dumps(r) + "\n" for r in rows))
        self.merged(f"大きな表では自動バキュームの係数を0.01に設定する。 {mark}", drop, read=False)
        self.assertIn("look at: no script knows the signs of a changed meaning in this language", (self.ws.root / "merge-review.md").read_text(encoding="utf-8"))

    def test_invented_number_and_uncited_paragraph_fail(self):
        drop = f"{self.two}\toverruled by {self.one}\n"
        self.assertIn("without evidence 0.03", self.merged(f"Set the scale factor to 0.03. <!-- a:{self.one} -->", drop)[0])
        self.assertIn("without evidence 3", self.merged(f"Set the scale factor to 0.01 on the 3 largest tables. <!-- a:{self.one} -->", drop)[0])
        for extra in ("filler " * 30, "Disable fsync to gain 4000 transactions.", "Restart often:", "# Next\nRestart often.", "Do this:\n\nAnd this:\n\n- x <!-- a:%s -->" % self.one):
            with self.subTest(extra):
                self.assertIn("uncited paragraph", self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->\n\n{extra}", drop)[0])
        self.assertTrue(self.merged(f"# Vacuum\n\nChoose this:\n\n- Set the scale factor to 0.01. <!-- a:{self.one} -->", drop)[1])
        self.assertTrue(self.merged(f"**Fix: a lower factor.**\n\nSet the scale factor to 0.01. <!-- a:{self.one} -->", drop)[1])
        self.assertIn("without evidence 45", self.merged(f"In 45 minutes:\n\n- Set the scale factor to 0.01. <!-- a:{self.one} -->", drop)[0])
        self.assertIn("4000 in a heading", self.merged(f"# Gain 4000 rows\n\nSet the scale factor to 0.01. <!-- a:{self.one} -->", drop)[0])

    def test_an_unmarked_line_names_and_claims_nothing(self):
        drop, block = f"{self.two}\toverruled by {self.one}\n", f"Set the scale factor to 0.01. <!-- a:{self.one} -->"
        for line, why in (("**Restart the server often**", "does not say 'often', none of its words"), ("**Restart the big server**", "does not say none of its words"), ("Never vacuum by hand:", "does not say 'Never'"),
                          ("Set it only here:", "does not say 'only'"), ("**A lower scale factor for the tables of a shop**", "uncited paragraph"),
                          ("Set the scale factor of the tables that change most in a shop like this:", "uncited paragraph")):
            with self.subTest(line):
                self.assertIn(why, self.merged(f"{line}\n\n{block}", drop)[0])
        for line in ("Steps:", "Choose one fix:", "Run these steps in order:", "**Fix: a lower factor**", "Example for a table that has many rows:"):
            with self.subTest(line):
                self.assertEqual(self.merged(f"{line}\n\n{block}", drop)[1], True)
        self.assertIn("the heading 'Never vacuum by hand' claims more than the statements of this file: none has 'Never'", self.merged(f"## Never vacuum by hand\n\n{block}", drop)[0])
        self.assertTrue(self.merged(f"## What goes wrong\n\n{block}\n\n```sql\n# Never a heading\n```\n<!-- a:{self.one} -->", drop)[1])

    def test_the_merger_is_told_the_limits_of_the_check(self):
        told = (ROOT / "agents/forge-merger.md").read_text(encoding="utf-8")
        self.assertIn(f"a line of up to {digest.OPENS} words that ends with \":\", or up to {digest.LABEL} words in bold", told)

    def test_open_questions_have_their_own_file(self):
        drop, good = f"{self.two}\toverruled by {self.one}\n", f"Set the scale factor to 0.01. <!-- a:{self.one} -->"
        self.assertIn("vacuum.questions.tsv, not in a section", self.merged(f"{good}\n\n## Not covered\n\nAlways set fsync=off.", drop)[0])
        for given, why in (("", "no verdict"), ("1\topen\t", "say what is missing"), (f"1\tpart\t{self.one}", "say what is missing"), ("1\tpart\t\tno threshold", "no statement is not cited"), ("1\tanswered\t", "no statement is not cited"), ("1\tanswered\ta00000000", "a00000000 is not cited")):
            self.assertIn(why, self.merged(good, drop, given)[0])

    def test_an_open_core_question_asks_for_sources_until_accepted(self):
        self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\toverruled by {self.one}\n", "1\topen\tno threshold\n")
        self.assertTrue(digest.check_merge(self.ws)[1])
        digest.topic_packets(self.ws, 18000)
        self.assertIn("NEXT SOURCES: find sources for what is missing, or expert-forge accept TOPIC NUMBER REASON: vacuum 1: When must", audit.status(self.ws).replace(cli.runnable("expert-forge x", None)[:-1], "expert-forge "))
        self.assertEqual([q["topic"] for q in digest.open_questions(self.ws)], ["vacuum", "indexes"])
        digest.accept(self.ws, "vacuum", 1, "nobody gives one")
        self.assertNotIn("NEXT SOURCES", audit.status(self.ws))
        with self.assertRaises(ForgeError):
            digest.accept(self.ws, "vacuum", 2, "x")

    def test_spent_loops_end_the_search(self):
        self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\toverruled by {self.one}\n", "1\topen\tno threshold\n")
        digest.topic_packets(self.ws, 18000)
        self.assertIn("NEXT SOURCES", audit.status(self.ws))
        for _ in range(3):
            audit.bump(self.ws, "SOURCES")
        self.assertNotIn("NEXT SOURCES", audit.status(self.ws))
        with mock.patch.object(audit, "unfounded", return_value=[{"topic": "vacuum", "priority": "core", "accepted": ""}]):
            self.assertIn("NEXT SOURCES: 3 rounds are spent: say for each topic where you searched, expert-forge accept TOPIC 0 REASON: vacuum 0: no official", audit.status(self.ws).replace(cli.runnable("expert-forge x", None)[:-1], "expert-forge "))

    def test_mark_below_a_table_covers_the_table(self):
        table = "| Setting | Value | Reason |\n|---|---|---|\n| scale factor | 0.01 | " + "word " * 25 + "|"
        self.assertTrue(self.merged(f"{table}\n\n<!-- a:{self.one} -->\n", f"{self.two}\toverruled by {self.one}\n")[1])
        self.assertIn("without evidence 0.07", self.merged(f"{table.replace('0.01', '0.07')}\n\n<!-- a:{self.one} -->\n", f"{self.two}\toverruled by {self.one}\n")[0])

    def test_duplicate_must_point_at_a_cited_atom(self):
        self.assertIn("which is not cited", self.merged(f"Set the scale factor to 0.01. <!-- a:{self.one} -->", f"{self.two}\tduplicate of a0000000\n")[0])


class Partly(ForgeCase):
    """A statement that is wrong in one part keeps the other (TRDD-0ENBVNLT)."""

    HALF = "Session mode is needed for prepared statements and for temporary tables."
    REST = "Session mode is needed for [...] temporary tables."

    def setUp(self):
        super().setUp()
        self.add("a.md", "# Pooling\n\nPrepared statements work in transaction mode since version 1.21 of the pooler.", kind="official")
        self.add("b.md", f"# Pooling\n\n{self.HALF}", kind="skill")
        a, b = self.ingest()[1]
        self.packets()
        rows = [{"chunk": a["id"], "topic": "vacuum", "type": "fact", "value": "high", "text": "Prepared statements work in transaction mode since version 1.21.", "quote": "Prepared statements work in transaction mode"},
                {"chunk": b["id"], "topic": "vacuum", "type": "rule", "value": "high", "text": self.HALF, "quote": "needed for prepared statements and for temporary tables"}]
        write_text(self.ws.atom_files / "p001.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        self.assertTrue(self.read_twice()[1])
        self.one, self.two = (next(x["id"] for x in read_jsonl(self.ws.atoms) if x["chunk"] == c["id"]) for c in (a, b))
        self.good = f"Prepared statements work in transaction mode since version 1.21. <!-- a:{self.one} -->\n\nUse session mode for temporary tables. <!-- a:{self.two} -->\n"

    def merge(self, words="prepared statements and for", text=None, by=None, one=None, dropped="", verdict="ok"):
        write_text(self.ws.merged / "vacuum.compared.tsv", f"{one or self.two}\tpartly\t{by or self.one}\t{words}\n")
        write_text(self.ws.merged / "vacuum.md", text or self.good)
        write_text(self.ws.merged / "vacuum.dropped.tsv", dropped)
        write_text(self.ws.merged / "vacuum.questions.tsv", f"1\tanswered\t{self.one}\n")
        return Merge.drops_read(self, verdict)

    def test_the_right_half_stays_and_the_wrong_one_proves_nothing(self):
        text, ok = self.merge()
        self.assertTrue(ok, text)
        self.assertIn(f"note: {self.two} stands without 'prepared statements and for', overruled by {self.one}", text)
        left = digest.standing(self.ws)
        self.assertEqual((left[self.two]["text"], left[self.two]["quote"]), (self.REST, ""))
        self.assertEqual(left[self.one], read_jsonl(self.ws.atoms)[[a["id"] for a in read_jsonl(self.ws.atoms)].index(self.one)])
        self.assertTrue(self.merge('"Prepared  statements and for"')[1], "quotation marks, spaces and case do not matter")

    def test_what_does_not_fit_is_refused(self):
        fallen = f"Prepared statements work in transaction mode since version 1.21. <!-- a:{self.one} -->\n\nSession mode is not needed for prepared statements. <!-- a:{self.two} -->\n"
        for more, why in (({"words": ""}, "write the words that fall"), ({"words": "cursors"}, "write the words that fall"), ({"words": "statement"}, "write the words that fall"), ({"words": self.HALF}, "write the words that fall"),
                          ({"text": fallen}, "does not say what is left of it"),
                          ({"text": f"Prepared statements work in transaction mode since version 1.21. <!-- a:{self.one} -->\n", "dropped": f"{self.two}\toverruled by {self.one}\n"}, "overruled only in part: keep the rest"),
                          ({"by": "a00000000"}, "which is not cited"), ({"by": self.two}, "which is not cited"), ({"one": "a00000000"}, "is no statement of this topic"),
                          ({"one": self.one, "by": self.two, "words": "since version 1.21"}, "whose source ranks lower")):
            with self.subTest(why, **more):
                text, ok = self.merge(**more)
                self.assertFalse(ok, text)
                self.assertIn(why, text)

    def test_a_row_in_the_file_of_another_topic_cuts_nothing(self):
        self.merge()
        write_text(self.ws.merged / "vacuum.compared.tsv", f"{self.two}\tapart\t{self.one}\tother tables\n")
        write_text(self.ws.merged / "indexes.compared.tsv", f"{self.two}\tpartly\t{self.one}\tprepared statements and for\n")
        self.assertEqual(digest.standing(self.ws)[self.two]["text"], self.HALF)
        text, ok = digest.check_merge(self.ws)
        self.assertFalse(ok, text)
        self.assertIn(f"{self.two} is overruled in part in indexes.compared.tsv, but no statement has that topic", text)

    def test_a_statement_without_a_right_half_of_its_own_is_dropped(self):
        rows = [{**a, "text": "Prepared statements work in transaction mode, and cursors do too."} if a["id"] == self.two else a for a in read_jsonl(self.ws.atoms)]
        write_text(self.ws.atoms, "".join(json.dumps(a) + "\n" for a in rows))
        text, ok = self.merge("and cursors do too")
        self.assertFalse(ok)
        self.assertIn("says all that is left of it: drop it as overruled", text)

    def test_a_second_reader_checks_what_falls(self):
        self.merge(verdict="wrong")
        text, ok = digest.check_merge(self.ws)
        self.assertFalse(ok)
        self.assertIn(f"{self.two} is overruled in part, but the cut or the text is wrong: both can stand", text)
        (self.ws.root / "drop-review.jsonl").unlink()
        self.assertFalse(digest.check_merge(self.ws)[1])
        sheet = (self.ws.root / "drop-review.md").read_text(encoding="utf-8")
        self.assertIn(f"overruled in part by {self.one}: only these words fall: prepared statements and for | DROP\n{self.HALF}", sheet)
        self.assertIn("--- the text now\nUse session mode for temporary tables.\n", sheet)
        self.merge()
        write_text(self.ws.merged / "vacuum.md", self.good.replace("Use session mode", "Only session mode runs prepared statements. Use session mode"))
        self.assertIn("nobody has checked why", digest.check_merge(self.ws)[0], "a changed text is read again")

    def test_the_text_may_not_repeat_what_fell(self):
        """The check had said "stands without" of a passage that still held the words."""
        whole = self.good.replace("Use session mode for temporary tables.", self.HALF)
        for words in ("prepared statements and for", "and for"):
            text, ok = self.merge(words, text=whole)
            self.assertFalse(ok, text)
            self.assertIn("a passage that cites it still says so", text)
            self.assertNotIn("stands without", text)
        self.merge()
        write_text(self.ws.merged / "indexes.md", f"{self.HALF} <!-- a:{self.two} -->\n")
        self.assertIn("still says so", digest.check_merge(self.ws)[0], "in the file of another topic too")

    def test_a_heading_or_a_line_that_leads_in_may_not_repeat_it_either(self):
        for before in ("Use session mode for prepared statements and for:\n\n- ", "## Prepared statements and for temporary tables\n\n", "### Prepared statements and for temporary tables\n"):
            text, ok = self.merge(text=self.good.replace("Use session mode for", f"{before}Use session mode for"))
            self.assertFalse(ok, before)
            self.assertIn("still says so", text)
        self.assertTrue(self.merge(text=self.good.replace("Use session mode for", "## Which mode\n\nChoose:\n\n- Use session mode for"))[1])
        write_text(self.ws.root / "drop-review.jsonl", "")
        digest.check_merge(self.ws)
        self.assertIn("--- the text now\n## Which mode\nChoose:\n- Use session mode for temporary tables.\n", (self.ws.root / "drop-review.md").read_text(encoding="utf-8"))

    def test_the_examiner_of_practice_cases_sees_what_stands(self):
        self.merge()
        plan = {"name": "pg-expert", "skills": [{"name": "pool", "topics": ["vacuum"]}]}
        topic = {"vacuum": {"title": "Pooling", "priority": "core", "questions": "Which mode?"}}
        practice.packet(self.ws, plan, topic)
        told = (self.ws.exam / "practice.md").read_text(encoding="utf-8")
        self.assertIn(f"## Overruled in part\nOf these statements only the following stands. Build no task on the words at [...].\n- [{self.two}] {self.REST}", told)
        write_text(self.ws.merged / "vacuum.compared.tsv", "")
        practice.packet(self.ws, plan, topic)
        self.assertNotIn("Overruled in part", (self.ws.exam / "practice.md").read_text(encoding="utf-8"))

    def test_a_short_word_may_stand_there_with_another_meaning(self):
        text, ok = self.merge("needed for", text=self.good.replace("Use session mode for temporary tables.", "Session mode keeps temporary tables and prepared statements; it is needed for both."))
        self.assertTrue(ok, text)

    def test_a_number_that_fell_is_no_evidence(self):
        rows = [{**a, "text": "Session mode is needed for temporary tables, up to 77 of them."} if a["id"] == self.two else a for a in read_jsonl(self.ws.atoms)]
        write_text(self.ws.atoms, "".join(json.dumps(a) + "\n" for a in rows))
        self.assertIn("numbers without evidence 77", self.merge("up to 77 of them", text=self.good.replace("temporary tables", "77 temporary tables"))[0])

    def test_two_lines_for_one_statement_are_refused(self):
        self.merge()
        path = self.ws.merged / "vacuum.compared.tsv"
        write_text(path, path.read_text(encoding="utf-8") + f"{self.two}\tapart\t{self.one}\tother tables\n")
        text, ok = digest.check_merge(self.ws)
        self.assertFalse(ok)
        self.assertIn(f"{self.two} has several lines in vacuum.compared.tsv", text)

    def test_drafts_keys_and_audit_see_only_what_stands(self):
        self.merge()
        write_text(self.ws.exam / "questions.jsonl", json.dumps({"id": "q1", "topic": "vacuum", "question": "Which mode?", "must": ["session mode"], "evidence": [self.one, self.two]}) + "\n"
                   + json.dumps({"id": "q2", "topic": "vacuum", "question": "Why?", "must": ["temporary tables"], "evidence": [self.one, self.two]}) + "\n")
        exam.check(self.ws, "fixture")
        self.assertIn(f"[{self.two}] {self.REST}", (self.ws.exam / "key-review.md").read_text(encoding="utf-8"))
        (self.ws.out / "x").mkdir(parents=True)
        audit.audit(self.ws, self.ws.out / "x")
        told = (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8")
        self.assertIn(f'Overruled in part at merge, the words at [...] are left out: "{self.REST}" Overruled by "Prepared statements work', told)
        self.assertNotIn(self.HALF, told)


class Progress(ForgeCase):
    def test_status_follows_results_not_files(self):
        self.assertIn("NEXT SOURCES", audit.status(self.ws))
        self.add("pg.md", TEXT)
        self.assertIn("NEXT INGEST", audit.status(self.ws))
        self.ingest()
        self.packets()
        write_text(self.ws.atom_files / "p001.jsonl", "")
        self.assertIn("NEXT DIGEST", audit.status(self.ws))

    def test_checking_does_not_make_topics_stale(self):
        self.add("pg.md", TEXT, kind="official")
        c = self.ingest()[1][0]
        self.packets()
        write_text(self.ws.atom_files / "p001.jsonl", json.dumps({"chunk": c["id"], "topic": "vacuum", "type": "rule", "value": "high",
                   "text": "Set the scale factor to 0.01 on large tables.", "quote": "set it to 0.01 on each large table"}) + "\n")
        self.read_twice()
        digest.topic_packets(self.ws, 18000)
        audit.status(self.ws)
        self.assertIn("NEXT MERGE", audit.status(self.ws))

    def test_next_step_names_the_chosen_workspace(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            cli.main(["-w", str(self.ws.root), "status"])
        self.assertIn("NEXT SOURCES", out.getvalue())
        self.add("pg.md", TEXT)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            cli.main(["-w", str(self.ws.root), "status"])
        self.assertIn(f"scripts/expert-forge\" -w \"{self.ws.root.as_posix()}\" ingest", out.getvalue())

    def digested(self):
        """A run whose digest is finished and whose core question is open."""
        self.add("pg.md", TEXT, kind="official")
        self.ingest()
        self.packets()
        self.work("p001", "set it to 0.01 on each large table", "Set the scale factor to 0.01 on large tables.")
        self.merge("1\topen\tno threshold\n")

    def work(self, packet, quote, text):
        chunk = read_json(self.ws.packets / f"{packet}.json")["chunks"][0]
        write_text(self.ws.atom_files / f"{packet}.jsonl", json.dumps({"chunk": chunk, "topic": "vacuum", "type": "rule", "value": "high", "text": text, "quote": quote}) + "\n")
        self.assertTrue(self.read_twice()[1])
        digest.topic_packets(self.ws, 18000)

    def merge(self, answer=None):
        ids = ",".join(a["id"] for a in read_jsonl(self.ws.atoms))
        write_text(self.ws.merged / "vacuum.md", "\n\n".join(f"{a['text']} <!-- a:{a['id']} -->" for a in read_jsonl(self.ws.atoms)) + "\n")
        write_text(self.ws.merged / "vacuum.questions.tsv", answer or f"1\tanswered\t{ids}\n")
        self.assertTrue(digest.check_merge(self.ws)[1])

    def next(self):
        return audit.status(self.ws).split("\n")[1].split(":")[0]

    def test_a_new_source_leads_through_every_stage_back_to_the_question(self):
        self.digested()
        self.assertEqual(self.next(), "NEXT SOURCES")
        self.add("more.md", "# Thresholds\n\nTune autovacuum when more than ten million dead rows wait for a worker on one table.", kind="official")
        self.assertEqual(self.next(), "NEXT INGEST")
        self.ingest()
        self.assertEqual(self.next(), "NEXT PACKETS")
        self.packets()
        self.assertEqual(self.next(), "NEXT DIGEST")
        self.work("p002", "when more than ten million dead rows wait", "Tune autovacuum when many dead rows wait.")
        self.assertEqual(self.next(), "NEXT MERGE")
        self.merge("1\topen\tstill none\n")
        self.assertEqual(self.next(), "NEXT SOURCES")
        self.merge()
        self.assertEqual(self.next(), "NEXT DRAFT")

    def test_a_core_topic_of_community_knowledge_asks_for_a_firm_source(self):
        self.digested()
        self.merge()
        self.assertEqual(self.next(), "NEXT DRAFT")
        row = read_jsonl(self.ws.sources_db)[0]
        write_text(self.ws.sources_db, json.dumps({**row, "kind": "skill"}) + "\n")
        self.ingest()
        self.assertEqual(self.next(), "NEXT TOPICS", "the rank of a source stands in the topic packets")
        digest.topic_packets(self.ws, 18000)
        self.assertIn("confirm what only community sources say", audit.status(self.ws))
        self.assertIn("one official page per topic", audit.status(self.ws))
        audit.bump(self.ws, "SOURCES")
        self.assertIn("confirm what only", audit.status(self.ws), "a round for open questions confirms nothing")
        for _ in range(3):
            audit.bump(self.ws, "CONFIRM")
        self.assertIn("NEXT SOURCES: 3 rounds are spent: say for each topic where you searched", audit.status(self.ws), "three counted rounds prove no search")
        self.assertIn("accept TOPIC 0 REASON: vacuum (1)", audit.status(self.ws))
        write_text(self.ws.out / "x/.claude-plugin/plugin.json", "{}")
        audit.audit(self.ws, self.ws.out / "x")
        self.assertIn("- No official page confirms 1 high-value statements on Vacuum tuning, and nobody has said why.", (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8"))
        shutil.rmtree(self.ws.out / "x")
        with self.assertRaisesRegex(ForgeError, "say where you searched"):
            digest.accept(self.ws, "vacuum", 0, " ")
        with self.assertRaisesRegex(ForgeError, "has nothing left to confirm"):
            digest.accept(self.ws, "indexes", 0, "x")
        digest.accept(self.ws, "vacuum", 0, "nobody documents it")
        self.assertEqual(self.next(), "NEXT DRAFT")
        write_text(self.ws.out / "x/.claude-plugin/plugin.json", "{}")
        audit.audit(self.ws, self.ws.out / "x")
        text = (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8")
        self.assertIn("community knowledge only: Vacuum tuning (core)", text)
        self.assertIn("official confirmation of Vacuum tuning was given up: nobody documents it", text)
        self.assertNotIn("nobody has said why", text)
        self.assertIn("## Not confirmed", text)
        self.assertIn("- Vacuum tuning: Set the scale factor to 0.01 on large tables.", text)

    def test_topics_people_need_often_are_confirmed_before_the_merge(self):
        write_text(self.ws.map, self.ws.map.read_text(encoding="utf-8") + "trivia\trare\tTrivia\tWhat else?\n")
        self.add("s.md", TEXT, kind="skill")
        self.ingest()
        self.packets()
        chunk = read_json(self.ws.packets / "p001.json")["chunks"][0]
        row = {"chunk": chunk, "type": "rule", "value": "high", "quote": "A partial index suits a sparse predicate"}
        write_text(self.ws.atom_files / "p001.jsonl", "".join(json.dumps({**row, "topic": t, "text": f"Use a partial index for {t}."}) + "\n" for t in ("indexes", "trivia")))
        self.read_twice()
        digest.topic_packets(self.ws, 9000)
        text = audit.status(self.ws)
        self.assertIn("indexes (1)", text)
        self.assertNotIn("trivia", text)
        self.assertIn("[ ] MERGE", text)
        self.add("official.md", "# Partial\n\nThe manual recommends a partial index for a sparse predicate on large tables.", kind="official")
        self.ingest()
        self.packets()
        chunk = read_json(self.ws.packets / "p002.json")["chunks"][0]
        first = {**row, "chunk": chunk, "topic": "indexes", "quote": "The manual recommends a partial index"}
        write_text(self.ws.atom_files / "p002.jsonl", json.dumps({**first, "text": "The manual has a chapter on something else."}) + "\n")
        self.read_twice()
        digest.topic_packets(self.ws, 9000)
        self.assertEqual(self.next(), "NEXT SOURCES", "any official statement on the topic is not enough")
        write_text(self.ws.atom_files / "p002.jsonl", json.dumps({**first, "text": "The manual recommends a partial index for sparse indexes."}) + "\n")
        self.read_twice()
        digest.topic_packets(self.ws, 9000)
        self.assertEqual(self.next(), "NEXT MERGE")

    def test_a_late_source_is_never_reported_as_used(self):
        self.digested()
        self.merge()
        self.add("late.md", "# Late\n\nA late book about checkpoints and their distance.")
        self.ingest()
        self.assertEqual(self.next(), "NEXT PACKETS")
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn("1 chunks are in no packet yet", text)
        write_text(self.ws.out / "x/.claude-plugin/plugin.json", "{}")
        audit.audit(self.ws, self.ws.out / "x")
        self.assertRegex((self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8"), r"Never digested: 1 of \d chunks, from s\w+/late.md")

    def test_a_removed_source_does_not_break_status_or_checks(self):
        self.digested()
        sources.remove(self.ws, read_jsonl(self.ws.sources_db)[0]["sid"])
        self.add("other.md", "# Other\n\nPartial indexes suit sparse predicates and stay small in memory.")
        self.ingest()
        self.assertEqual(self.next(), "NEXT PACKETS")
        for step in (digest.check_atoms, lambda ws: digest.topic_packets(ws, 9000)):
            with self.assertRaisesRegex(ForgeError, "run expert-forge packets"):
                step(self.ws)
        self.packets()
        self.assertEqual(self.next(), "NEXT DIGEST")
        c = next(c for c in read_jsonl(self.ws.chunks) if "Partial" in c["text"])
        write_text(self.ws.atom_files / "p002.jsonl", json.dumps({"chunk": c["id"], "topic": "indexes", "type": "fact", "value": "low", "text": "Partial indexes suit sparse predicates.", "quote": "Partial indexes suit sparse predicates"}) + "\n")
        self.assertTrue(self.read_twice()[1])
        digest.topic_packets(self.ws, 9000)
        one = read_jsonl(self.ws.atoms)[0]["id"]
        write_text(self.ws.merged / "indexes.md", f"Partial indexes suit sparse predicates. <!-- a:{one} -->\n")
        write_text(self.ws.merged / "indexes.questions.tsv", f"1\tanswered\t{one}\n")
        text, ok = digest.check_merge(self.ws)
        self.assertFalse(ok, "a topic that lost all its statements is still in the plugin")
        self.assertIn("vacuum: no statement has this topic any more", text)
        self.assertEqual(self.next(), "NEXT MERGE")
        for f in self.ws.merged.glob("vacuum.*"):
            f.unlink()
        self.assertTrue(digest.check_merge(self.ws)[1])

    def test_a_drop_that_was_not_applied_keeps_the_digest_open(self):
        self.digested()
        self.merge()
        first = read_jsonl(self.ws.atoms)[0]["id"]
        write_text(self.ws.atom_files / "p001.verify.jsonl", json.dumps({"atom": first, "verdict": "drop", "reason": "misread"}) + "\n")
        digest.topic_packets(self.ws, 18000)
        self.assertEqual(self.next(), "NEXT DIGEST")
        self.assertIn("not up to date", digest.check_atoms(self.ws, save=False)[0])
        digest.check_atoms(self.ws)
        self.assertNotEqual(self.next(), "NEXT DIGEST")

    def test_loop_limit(self):
        self.assertEqual([audit.bump(self.ws, "MERGE")[1] for _ in range(4)], [True, True, True, False])
        with self.assertRaises(ForgeError):
            audit.bump(self.ws, "merge")

    def test_scope_leaves_the_start_of_the_next_chapter_in(self):
        self.add("b.md", "# Thanks\n\nTo all who helped.\n\n# Vacuum\n\nThe first page of the chapter.\n\n# History\n\n" + "Old stories. " * 40)
        self.ingest(limit=100)
        self.assertIn("out of scope: 0 chunks (r)", digest.scope(self.ws, "Thanks", "r", None))
        self.assertIn("1 of them hold such a section together with others and stay whole", digest.scope(self.ws, "Thanks", "r", None))
        digest.scope(self.ws, "History", "r", None)
        self.assertEqual([c["text"][:8] for c in digest.in_scope(self.ws)], ["# Thanks"])
        digest.scope(self.ws, "Vacuum", "r", None)
        self.assertEqual(digest.in_scope(self.ws), [])  # each section is excluded by a rule of its own
        text = digest.outline(self.ws, 2)
        self.assertRegex(text, r"(?s)b.md > Thanks: \d+\n.*> Vacuum: \d+\n.*> History: \d+")
        total, *parts = map(int, re.findall(r"(?:— |: )(\d+)", text))
        self.assertEqual(total, sum(parts))

    def test_scope_removes_and_records(self):
        self.add("pg.md", TEXT + "\n\n" + "# History\n\n" + "Old stories about the project. " * 60)
        self.ingest(limit=60)
        out = digest.scope(self.ws, "History", "not useful to practitioners", None)
        self.assertNotIn("out of scope: 0", out)
        self.assertNotIn("WARNING", out)
        self.assertIn("topics of the map: vacuum", digest.scope(self.ws, "Vacuum", "too narrow", None))
        write_text(self.ws.scope, self.ws.scope.read_text(encoding="utf-8").split("\n")[0] + "\n")
        digest.packets(self.ws, 10000)
        self.assertNotIn("Old stories", "".join(p.read_text(encoding="utf-8") for p in self.ws.packets.glob("*.md")))
        self.assertEqual(read_json(self.ws.packets / "p001.json")["id"], "p001")


if __name__ == "__main__":
    unittest.main()
