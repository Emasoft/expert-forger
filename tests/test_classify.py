"""The classifier that may send more statements to a second reader: off by default, and never a reason to let one pass (TRDD-YNAHMXVD)."""
import json
import subprocess
from unittest import mock

from helper import ForgeCase

# isort: split
from forgekit import audit, classify, digest
from forgekit.core import ForgeError, read_json, read_jsonl, write_text

TEXT = "# Vacuum\n\nFor large tables set the autovacuum scale factor per table. The default waits for a fifth of the table to change, so set it to 0.01 on each large table.\n\n# Indexes\n\nA partial index suits a sparse predicate and stays small.\n"
RIGHT, WRONG = "Set the autovacuum scale factor to 0.01 on a large table.", "Set the autovacuum scale factor to 0.01 on a small table."


class Classifier(ForgeCase):
    def setUp(self):
        super().setUp()
        self.sid = self.add("a.md", TEXT, kind="official").split()[0]
        self.chunks = self.ingest()[1]
        self.packets()
        self.asked, self.answer = [], None
        for patch in (mock.patch.object(classify.shutil, "which", return_value="/usr/bin/llm-ext"), mock.patch.object(classify.subprocess, "run", self.fake)):
            patch.start()
            self.addCleanup(patch.stop)

    def fake(self, args, **more):
        """Stands for llm-ext: a statement about a small table finds little support."""
        self.assertEqual(args[:5], ["llm-ext", "classify", "verify", "--profile", "kept-here"])
        given = json.loads(more["input"])
        self.asked.append(given)
        if self.answer is not None:
            if isinstance(self.answer, Exception):
                raise self.answer
            return subprocess.CompletedProcess(args, 3 if self.answer == "" else 0, self.answer, "no key for this profile\n")
        rows = [{"id": c["id"], "probabilities": {"supports": 0.12 if "small" in c["text"] else 0.99, "contradicts": 0, "says_nothing": 0}} for c in given["claims"]]
        return subprocess.CompletedProcess(args, 0, "a line before\n" + json.dumps({"decision": {"results": rows}}), "")

    def digested(self, *texts, value="medium", save=True):
        cid = next(c["id"] for c in self.chunks if "scale factor" in c["text"])
        rows = [{"chunk": cid, "topic": "vacuum", "type": "rule", "value": value, "text": t, "quote": "set it to 0.01 on each large table"} for t in texts]
        rows += [{"chunk": c["id"], "none": "nothing on the topic"} for c in self.chunks if c["id"] != cid]
        write_text(self.ws.atom_files / "p001.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        with mock.patch.object(digest, "doubts", return_value=""):  # what a script sees is tested elsewhere
            return digest.check_atoms(self.ws, save)

    def on(self, without=()):
        return classify.choose(self.ws, "kept-here", "the user, on 1 May", without)

    def test_nothing_is_sent_until_somebody_agrees(self):
        self.assertTrue(self.digested(RIGHT, WRONG)[1])
        self.assertEqual(self.asked, [])
        for reason in (None, " "):
            with self.assertRaisesRegex(ForgeError, "who agreed"):
                classify.choose(self.ws, "kept-here", reason, ())
        with mock.patch.object(classify.shutil, "which", return_value=None), self.assertRaisesRegex(ForgeError, "not installed"):
            self.on()
        with self.assertRaisesRegex(ForgeError, "no such source: s0"):
            self.on(["s0"])
        self.assertNotIn("classifier", read_json(self.ws.brief))
        self.assertIn(f"Never sent: {self.sid}", self.on([self.sid]))
        self.digested(RIGHT, WRONG)
        self.assertEqual(self.asked, [], "a source can be kept out of it")

    def test_a_statement_with_little_support_goes_to_a_reader(self):
        self.on()
        also = "The default waits for a fifth of the table to change."
        text, ok = self.digested(RIGHT, WRONG, also)
        self.assertFalse(ok)
        self.assertIn("classifier (kept-here): 3 statements compared with their sections, 1 with little support", text)
        self.assertIn("p001: high-value or doubtful statements that only one worker has read", text)
        self.assertEqual([(len(q["claims"]), q["evidence"][0]["text"]) for q in self.asked], [(3, next(c["text"] for c in self.chunks if "scale factor" in c["text"]))], "one question for a section")
        kept = {a["text"]: a.get("doubt", "") for a in read_jsonl(self.ws.root / "kept/p001.jsonl")}
        self.assertEqual((kept[RIGHT], kept[WRONG]), ("", "a classifier finds little support for it in this text (0.12)"))
        self.digested(RIGHT, WRONG, also)
        self.assertEqual(len(self.asked), 1, "each statement is asked about once")
        audit.audit(self.ws, self.ws.out / "x")
        self.assertIn("compared 3 statements of middle and low value with their sections and 0 merged passages with their statements, to find those that a second reader must see. Who agreed: the user, on 1 May", (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8"))
        classify.choose(self.ws, "off", None, ())
        self.assertTrue(self.digested(RIGHT, WRONG)[1])

    def test_a_merged_passage_with_little_support_goes_to_a_reader(self):
        """The signs of the script see no reversed sense, a script sees no lost condition; of 60 altered passages the classifier found 24 that it had missed (TRDD-5V5GPHSI)."""
        self.on()
        self.digested(RIGHT)
        one = read_jsonl(self.ws.atoms)[0]["id"]
        write_text(self.ws.merged / "vacuum.questions.tsv", f"1\tanswered\t{one}\n")
        write_text(self.ws.merged / "vacuum.md", f"## Tables\n\n{RIGHT} <!-- a:{one} -->\n\n{WRONG} <!-- a:{one} -->\n\nNever forget 0.01. <!-- a:{one} -->")
        self.asked.clear()
        self.assertIn("2 merged passages wait for the classifier; run expert-forge check-merge", digest.check_merge(self.ws, save=False)[0])
        self.assertEqual(self.asked, [], "a look at the progress asks nothing")
        text, ok = digest.check_merge(self.ws)
        self.assertFalse(ok)
        self.assertIn("classifier (kept-here): 2 merged passages compared with their statements, 1 with little support", text)
        self.assertEqual([([c["text"] for c in q["claims"]], q["evidence"][0]["text"]) for q in self.asked], [([RIGHT, WRONG], RIGHT)], "the third goes to a reader anyway")
        sheet = (self.ws.root / "merge-review.md").read_text(encoding="utf-8")
        self.assertIn(f"look at: a classifier finds little support for it in the statements (0.12), and in the trials each such passage was wrong: compare word by word\n{WRONG}", sheet)
        self.assertNotIn(f"\n{RIGHT}", sheet)
        digest.check_merge(self.ws)
        self.assertEqual(len(self.asked), 1, "each passage is asked about once")
        self.assertEqual(len(read_jsonl(self.ws.root / "classified.jsonl")), 1, "or the result of check-atoms would end with every merge")
        audit.audit(self.ws, self.ws.out / "x")
        self.assertIn("compared 1 statements of middle and low value with their sections and 2 merged passages with their statements", (self.ws.out / "x/AUDIT.md").read_text(encoding="utf-8"))

    def test_a_passage_that_rests_on_a_source_kept_out_is_not_sent(self):
        self.on([self.sid])
        self.digested(RIGHT)
        one = read_jsonl(self.ws.atoms)[0]["id"]
        write_text(self.ws.merged / "vacuum.questions.tsv", f"1\tanswered\t{one}\n")
        write_text(self.ws.merged / "vacuum.md", f"{RIGHT} <!-- a:{one} -->")
        self.assertTrue(digest.check_merge(self.ws)[1])
        self.assertEqual(self.asked, [])

    def test_high_values_and_doubts_of_the_script_are_read_anyway(self):
        self.on()
        self.assertFalse(self.digested(RIGHT, value="high")[1])
        self.assertEqual(self.asked, [])

    def test_without_an_answer_everything_goes_on_as_before(self):
        self.on()
        shape = {"decision": {"results": [{"id": "x", "probabilities": {"supports": 0.1}}]}}
        for answer, why in (("", "no key for this profile"), (subprocess.TimeoutExpired("llm-ext", 1), "no answer in 300 seconds"), (FileNotFoundError(2, "No such file"), "llm-ext: No such file"),
                            ("{}", "no key for this profile"), ("not json", "no key"), (json.dumps(shape), "an answer of another shape"), ("[1]", "no key")):
            with self.subTest(answer):
                self.answer = answer
                text, ok = self.digested(RIGHT, WRONG)
                self.assertTrue(ok, text)
                self.assertRegex(text, rf"no answer for 2 \({why}.*\): they go on as without a classifier")
                self.assertTrue(self.digested(RIGHT, WRONG, save=False)[1], "a look at the progress does not wait for it")
        for odd in (True, 7, -0.1, "0.99", None):
            self.answer = json.dumps({"decision": {"results": [{"id": a["id"], "probabilities": {"supports": odd}} for a in read_jsonl(self.ws.atoms)]}})
            self.assertIn("an answer of another shape", self.digested(RIGHT, WRONG)[0], odd)
        self.answer = None
        self.assertFalse(self.digested(RIGHT, WRONG)[1], "and it is asked again at the next check")

    def test_if_the_service_is_not_there_it_is_asked_once(self):
        with mock.patch.object(classify, "TOGETHER", 1):
            self.on()
            self.answer = ""
            self.digested(RIGHT, WRONG, RIGHT.replace("Set", "Always set"))
            self.assertEqual(len(self.asked), 1)

    def test_a_look_at_the_progress_asks_nothing(self):
        self.digested(RIGHT, WRONG)
        self.on()
        text, ok = self.digested(RIGHT, WRONG, save=False)
        self.assertFalse(ok)
        self.assertIn("2 statements wait for the classifier; run expert-forge check-atoms", text)
        self.assertEqual(self.asked, [])
