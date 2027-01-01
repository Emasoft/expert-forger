"""The exam: what each arm of subagents is handed, which of them was the expert, and what a key may ask (TRDD-GPNUBANV, GD2SA9S4, LR1V05AQ)."""
import functools
import json
import os
import re
import tempfile
import unittest.mock
from pathlib import Path

import test_guard
import test_output
from forgekit import exam
from forgekit.core import frontmatter, write_text


class Arms(test_output.ExamCase):
    def hand_out(self):
        """Hand out to subagents. Return the folder of the expert, the folder of the baseline and the start lines of both."""
        self.keys()
        lines = [line for line in exam.sheet(self.ws).split("\n") if line.startswith(("expert", "baseline"))]
        self.assertEqual(len(lines), 2)
        return (*(Path(re.search(r"Read: (.*?)[\\/]sheet\.md", line)[1]) for line in lines), lines)

    def test_neither_arm_gets_a_path_to_the_key(self):
        write_text(self.out / "evals/mine/prompt.md", "scale factor of 0.01")
        try:  # a link can lead back to the keys
            os.symlink(self.ws.exam / "questions.jsonl", self.out / "skills/leak.md")
        except OSError:
            pass
        expert, bare, lines = self.hand_out()
        self.assertNotEqual(expert, bare)
        for line in lines:
            for inside in (self.ws.root, self.out):
                self.assertNotIn(str(inside.resolve()), line)
                self.assertNotIn(str(inside), line)
        self.assertEqual(sorted(p.name for p in bare.iterdir()), [".gitignore", "sheet.md"])
        self.assertEqual(sorted(p.name for p in expert.iterdir()), [".gitignore", "plugin", "sheet.md", "skills.md"])
        self.assertEqual({(f / ".gitignore").read_text(encoding="utf-8") for f in (expert, bare)}, {"*\n"})  # they lie outside the workspace, which ignores itself
        self.assertTrue((expert / "plugin/skills/tune-vacuum/SKILL.md").is_file())
        self.assertFalse((expert / "plugin/evals").exists())
        self.assertFalse(os.path.lexists(expert / "plugin/skills/leak.md"))
        self.assertNotIn("0.01", (bare / "sheet.md").read_text(encoding="utf-8"))

    def test_the_guard_lets_each_arm_do_what_its_line_says(self):
        """The guard and the hand-out were each right by their own tests, and no examinee could have written an answer (TRDD-DXMSCXT5)."""
        who = "expert-forger:forge-examinee"
        ask = functools.partial(test_guard.Case.call, None, agent=who, cwd=self.tmp)
        for line in self.hand_out()[2]:
            told = re.findall(r'"(Read|Act as|Skills|Write)(?: \([^)]*\))?: ([^"]+)"', line)
            self.assertEqual([tool for tool, _ in told], ["Read", "Act as", "Skills", "Write"] if line.startswith("expert") else ["Read", "Write"], line)
            for tool, path in told:
                self.assertEqual(ask("Write" if tool == "Write" else "Read", file_path=path), "", line)
                self.assertTrue(tool == "Write" or Path(path).is_file(), f"an examinee can read files, and cannot list a folder: {path}")
        for key in ("questions.jsonl", "field.jsonl"):
            self.assertIn("is not for an examinee", ask("Read", file_path=str(self.ws.exam / key)))

    def test_the_expert_is_told_which_skills_there_are(self):
        """An agent that names no skill answered 28 questions without opening one (TRDD-IG9350Z6)."""
        expert, _, (line, _) = self.hand_out()
        listed = (expert / "skills.md").read_text(encoding="utf-8")
        files = re.findall(r"(?m)^File: (.+)$", listed)
        self.assertEqual(sorted(files), sorted(str(p) for p in (expert / "plugin/skills").glob("*/SKILL.md")))
        self.assertIn("## tune-vacuum\nFile: ", listed)
        self.assertLess(listed.index("Before you answer, open with Read"), listed.index("## tune-vacuum"))
        self.assertIn(frontmatter((self.out / "skills/tune-vacuum/SKILL.md").read_text(encoding="utf-8"))[0]["description"], listed)
        self.assertEqual(test_guard.Case.call(None, "Read", agent="expert-forger:forge-examinee", cwd=self.tmp, file_path=files[0]), "")
        for agent in (self.out / "agents").glob("*.md"):
            agent.unlink()
        self.assertRegex(self.hand_out()[2][0], r'sheet\.md", "Skills: [^"]+skills\.md", "Write')
        for skill in (self.out / "skills").glob("*/SKILL.md"):
            skill.unlink()
        with self.assertRaisesRegex(exam.ForgeError, "no agent and no skill"):
            exam.sheet(self.ws)

    def test_the_answers_come_from_the_folders_and_the_next_hand_out_removes_them(self):
        expert, bare, _ = self.hand_out()
        for folder, letter in ((expert, "a"), (bare, "b")):
            write_text(folder / f"answers-{letter}.md", f"## q1\nA right answer by {letter}.\n")
        write_text(bare / "answers-a.md", "## q1\nWritten under the letter of the other arm.\n")
        self.assertIn("gradings wait", exam.grading(self.ws)[0])
        self.assertEqual(sorted(p.name for p in self.ws.exam.glob("answers-*.md")), ["answers-a.md", "answers-b.md"])
        self.assertIn("by a.", (self.ws.exam / "answers-a.md").read_text(encoding="utf-8"))
        again, *_ = self.hand_out()
        self.assertFalse(expert.exists() or bare.exists())
        self.assertNotEqual(again, expert)

    def test_the_hand_out_fixes_which_arm_was_the_expert(self):
        self.graded([True, True], [True, False])
        for letters in (("b",), ("a", None, "b")):  # the other letter would swap the plugin and the baseline
            with self.assertRaisesRegex(exam.ForgeError, "exam-sheet made arm a the plugin's"):
                exam.score(self.ws, None, *letters)
        exam.score(self.ws, None)
        self.assertEqual(exam.handed(self.ws)["expert"], "a")
        self.assertIn("The plugin's arm was answers-a.", self.audited())

    def test_without_a_recorded_letter_the_audit_says_who_stated_it(self):
        self.graded([True, True], [True, False])
        history = self.ws.exam / "history.jsonl"
        write_text(history, re.sub(r', "expert": "a", "baseline": "b"', "", history.read_text(encoding="utf-8")))  # a hand-out of an earlier version
        exam.score(self.ws, None)
        self.assertIn("The plugin's arm was answers-a, as stated by the forger.", self.audited())

    def test_a_run_in_the_plugin_folder_itself_is_not_handed_out(self):
        self.keys()
        with unittest.mock.patch.object(exam, "output", lambda ws: self.ws.root), self.assertRaisesRegex(exam.ForgeError, "folder of its own"):
            exam.sheet(self.ws)


class Copy(unittest.TestCase):
    """What the expert's copy of a plugin from elsewhere holds (TRDD-GPNUBANV)."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home = self.tmp / "plugin"
        write_text(self.home / "skills/tune/SKILL.md", "Tune.")

    def run_at(self, where):
        """What `init` leaves of a run, with a key."""
        for name in ("brief.json", "map.tsv", "sources/page.md", "exam/field.jsonl"):
            write_text(self.home / where / name, "{}")

    def copied(self):
        target = self.home / "forge/arm-0123abcd/plugin"  # where the copy lies when the run is in the forge folder of the plugin
        exam.copy_plugin(self.home, target)
        return target

    def test_no_run_of_the_forger_is_copied_wherever_it_lies(self):
        self.run_at("forge/vacuum-audit")
        write_text(self.home / "forge/first-try/exam/field.jsonl", "{}")  # what is left of an older run
        self.run_at("notes/audit")
        write_text(self.home / "notes/arm-89abcdef/plugin/skills/old.md", "An older copy.")
        write_text(self.home / "notes/read.md", "Read.")
        target = self.copied()
        self.assertEqual(sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()), ["notes/read.md", "skills/tune/SKILL.md"])

    def test_a_link_inside_the_plugin_still_leads_to_its_text_and_none_leads_out_of_the_copy(self):
        self.run_at("notes/audit")
        write_text(self.tmp / "secret", "Not yours.")
        (self.home / "skills").rename(self.home / "shared")
        write_text(self.home / "shared/agent.txt", "You tune.")
        (self.home / "agents").mkdir()
        barred = {"key": self.home / "notes/audit/exam/field.jsonl", "run": self.home / "notes/audit", "out": self.tmp / "secret", "gone": self.home / "none"}
        try:
            os.symlink("shared", self.home / "skills")
            os.symlink("../shared/agent.txt", self.home / "agents/vac.md")
            os.symlink("..", self.home / "shared/around")  # a loop
            os.symlink("self", self.home / "shared/self")
            for name, to in barred.items():
                os.symlink(to, self.home / "shared" / name)
        except OSError:
            self.skipTest("no links here")
        target = self.copied()
        self.assertEqual((target / "skills/tune/SKILL.md").read_text(encoding="utf-8"), "Tune.")
        self.assertEqual([(p.name, p.read_text(encoding="utf-8")) for p in target.glob("agents/*.md")], [("vac.md", "You tune.")])
        for p in target.rglob("*"):
            self.assertTrue(Path(os.path.realpath(p)).is_relative_to(target), p)
        for name in (*barred, "self"):
            self.assertFalse(os.path.lexists(target / "shared" / name), name)


# Two questions of the trial forge with their keys rewritten by the rule. An answer with the advice but without the phrase had failed each (TRDD-LR1V05AQ).
TRIAL = (({"id": "plan-assertion-broke", "topic": "query-plans", "question": "Our test suite checks that critical queries stay fast by comparing the exact text the database returns when asked how it will run them. After a library upgrade a dozen of these tests fail although nothing got slower. How should we treat this?",
           "must": ["the format of this output can change between releases", "tests should not depend on its exact text"], "optional": ["this output is meant for interactive debugging"]}, "interactive"),
         ({"id": "composite-index-or-scan", "topic": "indexing", "question": "We have one index on (email, phone). The login lookup 'WHERE email = ?1 OR phone = ?1' reads the whole table anyway. Why, and what is the fix?",
           "must": ["the index cannot serve the search for phone, which is its second column", "each OR term needs its own usable index, so add an index that starts with phone"],
           "must_not": ["reordering the columns of the single index solves it"], "optional": ["a multi-column index only serves terms connected by AND"]}, "connected by AND"))


class Substance(test_output.ExamCase):
    def test_a_phrase_is_optional_and_never_graded(self):
        for q, phrase in TRIAL:
            self.assertIsNone(exam.misshapen(q))
            for graded in (exam.rubric(q), exam.block(q, "An answer.")[1], exam.control(q, 0)[1]):
                self.assertNotIn(phrase, graded)
            self.assertIn("lists of texts", exam.misshapen({**q, "optional": phrase}) or "")
            self.assertIn("is not optional", exam.misshapen({**q, "must": [*q["must"], q["optional"][0].upper()]}) or "")

    def test_the_key_reader_marks_such_a_point_and_it_costs_nothing(self):
        exam.check(self.ws)
        packet = (self.ws.exam / "key-review.md").read_text(encoding="utf-8")
        self.assertIn("a correct expert who never read these statements", packet)
        write_text(self.ws.exam / "key-review.jsonl", "".join(f'{{"block": "{b}", "verdict": "ok", "reason": "Extra: scale factor of 0.01"}}\n' for b in re.findall(r"(?m)^=== (k\w+)", packet)))
        text, ok = exam.check(self.ws)
        self.assertTrue(ok, text)
        self.assertIn("note: q1: the key reader would not expect this from an expert who never read the source: scale factor of 0.01", text)

    def mark(self, *names):
        """The key reader calls a point of these questions extra."""
        exam.check(self.ws)
        packet = (self.ws.exam / "key-review.md").read_text(encoding="utf-8")
        write_text(self.ws.exam / "key-review.jsonl", "".join(json.dumps({"block": b, "verdict": "ok", "reason": "extra: the 0.01" if q in names else "each point is proven"}) + "\n" for b, q in re.findall(r"(?m)^=== (k\w+) \| (\w+)", packet)))

    def test_the_score_and_the_audit_say_which_wins_may_rest_on_a_phrase(self):
        self.mark("q1", "q2")
        self.graded([True, True], [False, True])
        text, passed = exam.score(self.ws, None)
        self.assertTrue(passed, "a mark changes no verdict")
        said = ("uses its corpus: the keys of 1 of 1 questions won (q1) hold a point that, as their reader judged, an expert who never read the source would not name. "
                "With these taken for draws: gain +0%: no gain shown")
        self.assertIn(said, text)
        self.assertNotIn(said, "\n".join(text.split("\n")[:2]), "the record of the check keeps the first two lines, and they tell whether there was a gain")
        self.assertIn(said, self.audited())

    def test_a_score_without_such_a_win_says_nothing_of_it(self):
        self.mark("q2")
        self.graded([True, True], [False, True])
        self.assertNotIn("taken for draws", exam.score(self.ws, None)[0])

    def test_the_examiner_is_shown_the_form(self):
        guide = (test_output.ROOT / "agents/forge-examiner.md").read_text(encoding="utf-8")
        shown = [json.loads(line) for line in guide.split("\n") if line.startswith("{") and '"must"' in line]
        self.assertEqual(len(shown), 2)
        for q in shown:
            self.assertTrue(q["optional"])
            self.assertIsNone(exam.misshapen(q))
