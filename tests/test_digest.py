"""Nothing is invented and nothing is lost between the corpus and the merged topics (TRDD-HI85RPPQ)."""
import contextlib
import io
import json
import unittest

from helper import ForgeCase

from forgekit import audit, cli, digest
from forgekit.core import ForgeError, read_json, read_jsonl, write_text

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
        text, ok = digest.check_atoms(self.ws)
        self.assertTrue(ok, text)
        self.assertEqual(len(read_jsonl(self.ws.atoms)), 1)

    def test_invented_content_is_rejected(self):
        self.assertIn("quote is not", self.rejected(quote="set it to zero on every table"))
        self.assertIn("numbers not in", self.rejected(text="Set the autovacuum scale factor to 0.05 on large tables."))
        self.assertIn("unknown topic", self.rejected(topic="sharding"))
        self.assertIn("too short", self.rejected(quote="0.01"))

    def test_status_does_not_hide_rejects_from_the_check(self):
        self.write(self.atom(quote="set it to zero on every table"))
        audit.status(self.ws)
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn("rejected 1", text)

    def test_a_chunk_without_result_fails(self):
        write_text(self.ws.atom_files / "p001.jsonl", "")
        text, ok = digest.check_atoms(self.ws)
        self.assertFalse(ok)
        self.assertIn(self.chunk["id"], text)
        self.write({"chunk": self.chunk["id"], "none": "table of contents"})
        self.assertTrue(digest.check_atoms(self.ws)[1])

    def test_new_topic_needs_a_decision(self):
        self.write(self.atom(topic="new:bloat"))
        self.assertIn("new:bloat", digest.check_atoms(self.ws)[0])
        digest.alias(self.ws, "new:bloat", "vacuum")
        self.assertTrue(digest.check_atoms(self.ws)[1])

    def test_out_of_scope_topic_is_discarded_and_recorded(self):
        self.write(self.atom(topic="new:gossip"))
        digest.alias(self.ws, "new:gossip", digest.OUT)
        self.assertTrue(digest.check_atoms(self.ws)[1])
        self.assertEqual(read_jsonl(self.ws.atoms), [])

    def test_verifier_can_add_and_drop(self):
        self.write(self.atom())
        digest.check_atoms(self.ws)
        first = read_jsonl(self.ws.atoms)[0]["id"]
        self.write({"atom": first, "verdict": "drop", "reason": "misread"},
                   self.atom(topic="indexes", type="decision", text="Choose a partial index for a sparse predicate.", quote="A partial index suits a sparse predicate"), kind=".verify")
        digest.check_atoms(self.ws)
        self.assertEqual([a["topic"] for a in read_jsonl(self.ws.atoms)], ["indexes"])

    def test_finished_packets_are_not_digested_again(self):
        self.write(self.atom())
        self.add("more.md", "# More\n\nVacuum freeze prevents transaction id wraparound on old tables in every database.")
        self.ingest()
        self.assertIn("1 to digest", digest.packets(self.ws, 10000))
        self.assertEqual(digest.pending(self.ws), ["p002"])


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
        self.assertTrue(digest.check_atoms(self.ws)[1])
        self.one, self.two = (x["id"] for x in read_jsonl(self.ws.atoms))

    def merged(self, text, dropped=""):
        write_text(self.ws.merged / "vacuum.md", text)
        write_text(self.ws.merged / "vacuum.dropped.tsv", dropped)
        return digest.check_merge(self.ws)

    def test_topic_packet_ranks_sources_and_marks_the_conflict(self):
        digest.topic_packets(self.ws, 18000)
        text = (self.ws.topics / "vacuum.md").read_text()
        self.assertLess(text.index(self.one), text.index(self.two))
        self.assertIn(f"{self.one} vs {self.two}", text)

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
        self.assertTrue(self.merged(good, f"{self.two}\toverruled by the official value\n")[1])

    def test_invented_number_and_uncited_paragraph_fail(self):
        drop = f"{self.two}\toverruled\n"
        self.assertIn("without evidence 0.03", self.merged(f"Set the scale factor to 0.03. <!-- a:{self.one} -->", drop)[0])
        self.assertIn("uncited paragraph", self.merged(f"Use 0.01. <!-- a:{self.one} -->\n\n" + "filler " * 30, drop)[0])

    def test_mark_below_a_table_covers_the_table(self):
        table = "| Setting | Value | Reason |\n|---|---|---|\n| scale factor | 0.01 | " + "word " * 25 + "|"
        self.assertTrue(self.merged(f"{table}\n\n<!-- a:{self.one} -->\n\nEnd.", f"{self.two}\toverruled\n")[1])
        self.assertIn("without evidence 0.07", self.merged(f"{table.replace('0.01', '0.07')}\n\n<!-- a:{self.one} -->\n\nEnd.", f"{self.two}\toverruled\n")[0])

    def test_duplicate_must_point_at_a_cited_atom(self):
        self.assertIn("which is not cited", self.merged(f"Use 0.01. <!-- a:{self.one} -->", f"{self.two}\tduplicate of a0000000\n")[0])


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
        self.add("pg.md", TEXT)
        c = self.ingest()[1][0]
        self.packets()
        write_text(self.ws.atom_files / "p001.jsonl", json.dumps({"chunk": c["id"], "topic": "vacuum", "type": "rule", "value": "high",
                   "text": "Set the scale factor to 0.01 on large tables.", "quote": "set it to 0.01 on each large table"}) + "\n")
        digest.check_atoms(self.ws)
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
        self.assertIn(f"scripts/expert-forge\" -w \"{self.ws.root}\" ingest", out.getvalue())

    def test_loop_limit(self):
        self.assertEqual([audit.bump(self.ws, "MERGE")[1] for _ in range(4)], [True, True, True, False])
        with self.assertRaises(ForgeError):
            audit.bump(self.ws, "merge")

    def test_scope_removes_and_records(self):
        self.add("pg.md", TEXT + "\n\n" + "# History\n\n" + "Old stories about the project. " * 60)
        self.ingest(limit=60)
        out = digest.scope(self.ws, "History", "not useful to practitioners", None)
        self.assertNotIn("out of scope: 0", out)
        digest.packets(self.ws, 10000)
        self.assertNotIn("Old stories", "".join(p.read_text() for p in self.ws.packets.glob("*.md")))
        self.assertEqual(read_json(self.ws.packets / "p001.json")["id"], "p001")


if __name__ == "__main__":
    unittest.main()
