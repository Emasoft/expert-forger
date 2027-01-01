"""Branches that no other test reached: refusals that a user or a worker meets, and answers of tools that fail (TRDD-6RXK7UJ2)."""
import json
import os
import re
import subprocess
import sys
import time
import unittest
from unittest import mock

import test_fetch
import test_output
import test_scan
from helper import MAP, ROOT, ForgeCase, make_pdf, make_zip

# isort: split
from forgekit import (
    audit,
    cli,
    convert,
    core,
    digest,
    draft,
    exam,
    ingest,
    practice,
    sources,
    state,
    validate,
)
from forgekit.core import (
    ForgeError,
    Workspace,
    read_json,
    read_jsonl,
    write_json,
    write_text,
)


def answer(out="", err="", code=0):
    return subprocess.CompletedProcess([], code, out, err)


class Workspaces(ForgeCase):
    def test_which_run_is_meant(self):
        self.addCleanup(os.chdir, os.getcwd())
        empty = self.tmp / "empty"
        empty.mkdir()
        with mock.patch.dict(os.environ):
            os.environ.pop("EXPERT_FORGE_WS", None)
            os.chdir(empty)
            with self.assertRaisesRegex(ForgeError, "no workspace under ./forge; start with"):
                core.find_workspace(None)
            os.chdir(self.tmp)
            self.assertEqual(core.find_workspace(None).root.as_posix(), "forge/pg-expert")
            self.assertEqual(core.find_workspace("x").root.name, "x")
            sources.init(Workspace(self.tmp / "forge/other"), "other", "X", "", [])
            with self.assertRaisesRegex(ForgeError, "several workspaces, pass -w: forge/other, forge/pg-expert"):
                core.find_workspace(None)
            os.environ["EXPERT_FORGE_WS"] = "/some/where"
            self.assertEqual(str(core.find_workspace(None).root), os.path.normpath("/some/where"))

    def test_a_run_is_not_started_twice_nor_under_a_bad_name(self):
        with self.assertRaisesRegex(ForgeError, "exists; continue that run"):
            sources.init(self.ws, "pg-expert", "X", "", [])
        with self.assertRaisesRegex(ForgeError, "must be kebab-case"):
            sources.init(Workspace(self.tmp / "forge/P G"), "P G", "X", "", [])

    def test_a_damaged_map_says_where(self):
        for line, why in (("a\tcore\tOnly three", "need 4 tab-separated columns"), ("Not Kebab\tcore\tT\tQ?", "is not kebab-case"), ("a\turgent\tT\tQ?", "is not one of core, common, rare"),
                          ("vacuum\tcore\tT\tQ?", "topic .vacuum. appears twice")):
            write_text(self.ws.map, MAP + line + "\n")
            with self.assertRaisesRegex(ForgeError, rf"map\.tsv:4: .*{why}"):
                core.read_map(self.ws)
        write_text(self.ws.map, "topic\tpriority\ttitle\tquestions\n")
        with self.assertRaisesRegex(ForgeError, "has no topics"):
            core.read_map(self.ws)

    def test_a_damaged_file_of_the_run_says_which(self):
        write_text(self.ws.brief, "{")
        with self.assertRaisesRegex(ForgeError, r"brief\.json: "):
            read_json(self.ws.brief)
        write_text(self.ws.atoms, "{}\nno json\n")
        with self.assertRaisesRegex(ForgeError, r"atoms\.jsonl:2: invalid JSON"):
            read_jsonl(self.ws.atoms)

    def test_an_error_of_the_system_is_no_traceback(self):
        with mock.patch.object(cli, "run", side_effect=PermissionError(13, "Permission denied", "x")), mock.patch("sys.stderr"):
            self.assertEqual(cli.main(["sources"]), 2)

    @unittest.skipIf(os.name == "nt" or not hasattr(os, "geteuid") or os.geteuid() == 0, "needs a file that its owner may not read")
    def test_a_file_that_nobody_may_read_counts_as_closed(self):
        write_text(self.tmp / "x/a.md", "text")
        before = state.content(self.tmp / "x")
        (self.tmp / "x/a.md").chmod(0)
        self.addCleanup((self.tmp / "x/a.md").chmod, 0o644)
        self.assertNotEqual(state.content(self.tmp / "x"), before)


class Statements(ForgeCase):
    def setUp(self):
        super().setUp()
        self.add("a.md", "# Vacuum\n\nThe scale factor of 0.01 suits large tables.", kind="official")
        self.chunk = self.ingest()[1][0]
        self.packets()
        self.good = {"chunk": self.chunk["id"], "topic": "vacuum", "type": "rule", "value": "high", "text": "A scale factor of 0.01 suits large tables.", "quote": "scale factor of 0.01 suits large tables"}

    def check(self, *lines):
        write_text(self.ws.atom_files / "p001.jsonl", "".join((x if isinstance(x, str) else json.dumps(x)) + "\n" for x in lines))
        return digest.check_atoms(self.ws)

    def test_each_defect_of_a_line_is_named(self):
        with self.assertRaisesRegex(ForgeError, "no atoms yet; workers write"):
            digest.check_atoms(self.ws)
        for change, why in (({"quote": " "}, "missing .quote."), ({"type": "idea"}, "type .idea. is not one of"), ({"value": "top"}, "value .top. is not one of"), ({"chunk": "c0"}, "chunk .c0. is not in this packet")):
            text, ok = self.check(self.good, {**self.good, **change})
            self.assertFalse(ok)
            self.assertRegex(text + (self.ws.root / "rejected.jsonl").read_text(encoding="utf-8"), why)
        text = self.check(self.good, "[1, 2]")[0] + (self.ws.root / "rejected.jsonl").read_text(encoding="utf-8")
        self.assertIn("not an object", text, "a list is no statement")

    def test_a_packet_without_an_answer_is_open(self):
        for n in range(3):
            self.add(f"b{n}.md", f"# Vacuum {n}\n\n" + f"Table {n} keeps its dead rows until a pass comes. " * 60, kind="official")
        self.ingest()
        first, *others = self.packets(size=600)
        self.assertGreater(len(others), 1)
        for packet in (first, *others):
            text, ok = self.read_twice() if packet != first else ("", False)
            self.assertFalse(ok, "nothing is wrong but the packets that nobody has read")
            chunks = [c for c in read_json(packet)["chunks"]]
            write_text(self.ws.atom_files / f"{packet.stem}.jsonl", "".join(json.dumps({**self.good, "chunk": c} if c == self.chunk["id"] else {"chunk": c, "none": "says nothing for the map"}) + "\n" for c in chunks))
        self.assertRegex(text, rf"{others[-1].stem}: not digested yet")
        text, ok = self.read_twice()
        self.assertTrue(ok, text)

    def test_a_large_topic_comes_in_parts_that_lose_nothing(self):
        rows = [{**self.good, "text": f"A scale factor of 0.01 suits large tables of kind {word}."} for word in ("orders", "events", "messages", "sessions", "invoices", "payments")]
        self.check(*rows)
        self.assertTrue(self.read_twice()[1])
        text = digest.topic_packets(self.ws, 90)[0]
        parts = sorted(self.ws.topics.glob("vacuum.*.md"))
        self.assertGreater(len(parts), 1)
        self.assertFalse((self.ws.topics / "vacuum.md").exists())
        self.assertRegex(text, rf"(?m)^vacuum\tcore\t6\t.*\t{len(parts)}$")
        read = [p.read_text(encoding="utf-8") for p in parts]
        for n, page in enumerate(read, 1):
            self.assertIn(f"Part {n} of {len(parts)}.", page)
        ids = [i for page in read for i in digest.re.findall(r"(?m)^\[(a\w+)\]", page)]
        self.assertEqual(sorted(ids), sorted(a["id"] for a in read_jsonl(self.ws.atoms)), "each statement stands in one part")
        digest.topic_packets(self.ws, 9000)
        self.assertEqual([p.name for p in self.ws.topics.glob("vacuum*")], ["vacuum.md"], "the parts of before are gone")

    def test_a_bad_pattern_is_said(self):
        with self.assertRaisesRegex(ForgeError, "bad pattern: "):
            digest.scope(self.ws, "(", "x", None)


class Plans(test_output.Built):
    def test_each_defect_of_a_plan_is_named(self):
        skill = self.plan["skills"][0]
        write_text(self.ws.map, self.ws.map.read_text(encoding="utf-8") + "locks\trare\tLocks\tWhat waits?\n")
        for change, why in (({"name": "P G"}, "name is missing or not kebab-case"), ({"description": " "}, "description is missing"), ({"skills": [{**skill, "topics": []}]}, "description and topics are required"),
                            ({"agent_topics": ["ghost"]}, "topic ghost is not in the map"), ({"agent_topics": ["locks"]}, "topic locks is not merged")):
            write_json(self.ws.plan, {**self.plan, **change})
            with self.assertRaisesRegex(ForgeError, why):
                draft.assemble(self.ws, False)

    def test_the_author_and_the_commit_of_a_source_are_shown(self):
        write_json(self.ws.plan, {**self.plan, "author": "Ann"})
        row = read_jsonl(self.ws.sources_db)[0]
        write_text(self.ws.sources_db, json.dumps({**row, "origin": "https://github.com/a/b", "commit": "0123456789abcdef"}) + "\n")
        draft.assemble(self.ws, False)
        self.assertEqual(read_json(self.out / ".claude-plugin/plugin.json")["author"], {"name": "Ann"})
        self.assertIn("https://github.com/a/b at 0123456789ab |", (self.out / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertEqual(draft.public("http://[::1"), "an address that cannot be read")


class EvalResults(unittest.TestCase):
    def read(self, *cases, **more):
        with mock.patch.object(exam, "read_json", return_value={"cases": list(cases), **more}):
            return exam.from_eval("r.json")

    def test_only_what_was_graded_in_full_counts(self):
        """With a cost limit the official tool leaves graders out and gives a score all the same."""
        case = {"name": "exam-q1", "aggregates": {"score": 0.8, "delta": 0.3}, "arms": {"with": [{"skippedPaidGraders": 0}]}}
        self.assertEqual({k: {a: round(v, 3) for a, v in arms.items()} for k, arms in self.read(case, {"name": "try-x", "aggregates": {"score": 1}}).items()}, {"q1": {"expert": 0.8, "baseline": 0.5}})
        self.assertEqual(self.read({**case, "aggregates": {"score": 1}}), {"q1": {"expert": 1.0}}, "without a baseline")
        with self.assertRaisesRegex(ForgeError, "q1 was not graded in full; raise the cost ceiling"):
            self.read({**case, "arms": {"with": [{}, {"skippedPaidGraders": 2}]}})
        with self.assertRaisesRegex(ForgeError, "the run is incomplete .limit.; its scores do not count"):
            self.read(case, partial=True, partialReason="limit")
        with self.assertRaisesRegex(ForgeError, "no graded exam case"):
            self.read({"name": "exam-q1", "aggregates": {}})


class PracticeCases(test_output.Practice):
    def test_a_task_needs_a_known_topic_and_small_files(self):
        task = self.rows[-1]
        for change, why in (({"topic": "ghost"}, "unknown topic ghost"), ({"files": {"a.txt": "x" * (practice.MATERIAL + 1)}}, "more than .* characters of files")):
            text, ok = self.put(*self.rows[:-1], {**task, **change})
            self.assertFalse(ok)
            self.assertRegex(text, why)


# The tests of the base class run in their own file.
for name in [n for n in dir(test_output.Practice) if n.startswith("test")]:
    setattr(PracticeCases, name, None)


class Scanner(test_scan.Plugin):
    def test_a_scanner_that_has_nothing_to_say(self):
        root = self.plugin({})
        with mock.patch.object(audit.shutil, "which", return_value="/bin/skill-scanner"):
            with mock.patch.object(audit.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 300)):
                self.assertEqual(audit.scanned(root), ("TIMEOUT", "no answer in 300 s", []))
            with mock.patch.object(audit.subprocess, "run", return_value=answer("no json {", code=0)):
                self.assertEqual(audit.scanned(root)[0], "NO RESULT")
            self.assertEqual(audit.scanned(self.tmp)[0], "SKIPPED")
        with mock.patch.object(validate.shutil, "which", return_value="/bin/claude"), mock.patch.object(validate.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 120)):
            self.assertEqual(validate.official(root)[0], "TIMEOUT")


class Components(test_scan.Plugin):
    """What the validator says of agents, skills and folders."""

    def test_defects_of_agents(self):
        body = "You are an expert in the thing. " + "Work with care. " * 8
        for head, text, why in (("name: a\n", body, "name and description are required"), ("name: a\ndescription: Use for x.\nmodel: gpt\n", body, "model .gpt. is not a known alias"),
                                ("name: a\ndescription: Use for x.\nhooks: x\n", body, "warn .*.hooks. is ignored in plugin agents"), ("name: a\ndescription: Use for x.\n", "Short.", "system prompt is nearly empty"),
                                ("name: a\ndescription: Use for x.\n", "word " * 9000, "warn .*system prompt of about"), ("name: a\ndescription: Use for x.\nskills: [quiet]\n", body, "preloads .quiet., but disable-model-invocation")):
            with self.subTest(why):
                said = self.said({"agents/a.md": f"---\n{head}---\n{text}", "skills/quiet/SKILL.md": test_scan.SKILL.format("disable-model-invocation: true\n", "x").replace("do-it", "quiet")})[0]
                self.assertRegex(said, why)

    def test_defects_of_skills_commands_and_folders(self):
        for files, why in (({"skills/do-it/SKILL.md": "---\nname: do-it\n---\nx"}, "ERROR skills/do-it/SKILL.md: description is missing"),
                           ({"skills/do-it/SKILL.md": f"---\nname: do-it\ndescription: {'x' * 2000}\n---\nx"}, "description is 2000 characters; the listing cuts it"),
                           ({"skills/do-it/references/lost.md": "x"}, "never mentions references/lost.md"), ({"commands/c.md": "Do it."}, "warn  commands/c.md: description is missing"),
                           ({"node_modules/x.js": "x"}, "ERROR node_modules: does not belong in a plugin")):
            with self.subTest(why):
                self.assertRegex(self.said(files)[0], why)
        self.assertIn("plugin.json not found", validate.validate(self.tmp, run_official=False)[0])

    def test_an_installed_plugin_lies_in_a_folder_named_after_its_version(self):
        root = self.plugin({"skills/other/SKILL.md": test_scan.SKILL.format("", "Then load the skill `plug:do-it`.").replace("name: do-it", "name: other")})
        root.rename(self.tmp / "0.5.0")
        text, ok = validate.validate(self.tmp / "0.5.0", strict=True, run_official=False)
        self.assertTrue(ok, text)
        write_text(self.tmp / "0.5.0/skills/other/SKILL.md", test_scan.SKILL.format("", "Then load the skill `plug:gone`.").replace("name: do-it", "name: other"))
        self.assertIn("names skill `plug:gone`", validate.validate(self.tmp / "0.5.0", run_official=False)[0])


class Converters(ForgeCase):
    def test_damaged_containers_say_what_is_wrong(self):
        for name, files, why in (("a.epub", {"x": "x"}, "no epub container"), ("b.docx", {"x": "x"}, "not a Word document"), ("c.xlsx", {"x": "x"}, "not an Excel workbook"),
                                 ("d.epub", {"META-INF/container.xml": '<c><rootfile full-path="gone.opf"/></c>'}, "epub index missing")):
            make_zip(self.tmp / name, files)
            with self.subTest(name), self.assertRaisesRegex(convert.Unreadable, why):
                convert.convert(self.tmp / name)
        write_text(self.tmp / "n.ipynb", "{")
        with self.assertRaisesRegex(convert.Unreadable, "damaged notebook"):
            convert.convert(self.tmp / "n.ipynb")

    def test_a_tool_that_is_missing_or_fails_is_named(self):
        for name in ("a.odt", "b.pdf", "c.doc"):
            (self.tmp / name).write_bytes(b"%PDF-1.4" if name == "b.pdf" else b"broken")
        with mock.patch.object(convert.shutil, "which", return_value=None):
            with self.assertRaisesRegex(convert.Unreadable, ".odt needs pandoc"):
                convert.convert(self.tmp / "a.odt")
            with mock.patch.dict("sys.modules", {"pypdf": None}), self.assertRaisesRegex(convert.Unreadable, "needs pdftotext"):
                convert.convert(self.tmp / "b.pdf")
        with mock.patch.object(convert.shutil, "which", side_effect=lambda name, path=None: f"/bin/{name}"), mock.patch.object(convert, "run", return_value=answer(err="line\nbroken file", code=1)):
            for name, why in (("a.odt", "pandoc: line\nbroken file"), ("b.pdf", "pdftotext: line\nbroken file"), ("c.doc", "broken file")):
                with self.subTest(name), self.assertRaisesRegex(convert.Unreadable, why):
                    convert.convert(self.tmp / name)

    def test_the_pdftotext_of_git_for_windows_keeps_lines(self):
        """It is Xpdf: a paragraph came as one line, "well-known" as one word, and no header was found on the pages (TRDD-4KQ8PTIP)."""
        seen = []

        def run(args, *more, **kw):
            seen.append(args)
            if "-remove-hyphens" in args:
                return answer(err="pdftotext version 4.06 [www.xpdfreader.com]", code=99)
            return answer("Text of a page that is long enough to be one of its own.\n\f")

        (self.tmp / "a.pdf").write_bytes(b"%PDF-1.4")
        with mock.patch.object(convert.shutil, "which", side_effect=lambda name: "/bin/pdftotext" if name == "pdftotext" else None), mock.patch.object(convert, "run", side_effect=run):
            notes = convert.convert(self.tmp / "a.pdf")[1]
        self.assertIn("-raw", seen[1])
        self.assertIn("read with the pdftotext of Xpdf, which gives no layout of code and tables; Poppler does", notes)

    def test_the_pdftotext_beside_pdftohtml_is_taken(self):
        """In Git Bash on Windows that of Git comes first on the PATH, so an installed Poppler changed nothing (TRDD-OVOF7K2U)."""
        git, poppler = self.tmp / "git", self.tmp / "poppler"
        for folder, names in ((git, ["pdftotext"]), (poppler, ["pdftotext", "pdftohtml"])):
            folder.mkdir()
            for name in names:
                tool = folder / (name + ".exe" * (os.name == "nt"))
                tool.write_bytes(b"x")
                tool.chmod(0o755)
        for path, said in (([git, poppler], poppler / "pdftotext"), ([poppler, git], "pdftotext"), ([git], "pdftotext")):
            with mock.patch.dict(os.environ, {"PATH": os.pathsep.join(map(str, path))}):
                self.assertEqual(os.path.normcase(convert.pdftotext()).replace(".exe", ""), os.path.normcase(str(said)))

    def test_without_pdfimages_the_file_tells_of_its_pictures(self):
        """Nobody could tell, so lines that repeat were a stamp, and a PDF with text was refused as a scan (TRDD-4KQ8PTIP)."""
        make_pdf(self.tmp / "text.pdf", [f"The same words stand on every page {n} of this book." for n in range(8)])
        make_pdf(self.tmp / "scan.pdf", [b"\xff\xd8\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00"])
        with mock.patch.object(convert, "run", side_effect=FileNotFoundError):
            self.assertEqual([convert.pictured(self.tmp / n) for n in ("text.pdf", "scan.pdf")], [False, True])
            pages, notes = [f"The same words stand on every page {n} of this book." for n in range(8)], []
            with mock.patch.object(convert.shutil, "which", return_value=None):
                self.assertEqual(convert.without_stamps(pages, self.tmp / "text.pdf", notes), (pages, set()))
            self.assertRegex(notes[0], "kept as text; if this is a scan, install pdfimages")

    def test_letters_that_the_console_lacks_end_no_command(self):
        r = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/expert-forge"), "-w", str(self.tmp / "漢字"), "ingest"], capture_output=True, env={**os.environ, "PYTHONIOENCODING": "ascii", "PYTHONUTF8": "0"}, check=False, timeout=60)
        self.assertNotIn(b"Traceback", r.stderr)
        self.assertIn("漢字".encode(), r.stdout + r.stderr)

    def test_a_tesseract_that_fails_says_why(self):
        def run(args, *more, **kw):
            if args[0] == "pdftoppm":
                write_text(self.tmp / "page.png", "x")
                (convert.Path(args[-1]).parent / "p-1.png").write_bytes(b"x")
                return answer()
            return answer("List of available languages (1):\neng\n") if "--list-langs" in args else answer(err="Error in boxClipToRectangle:\n box outside", code=1) if args[0] == "tesseract" else answer("\f")

        (self.tmp / "scan.pdf").write_bytes(b"%PDF-1.4")
        with mock.patch.object(convert.shutil, "which", side_effect=lambda name, path=None: f"/bin/{name}"), mock.patch.object(convert, "run", side_effect=run), mock.patch.object(convert, "pictured", return_value=True):
            with self.assertRaisesRegex(convert.Unreadable, "box outside"):
                convert.convert(self.tmp / "scan.pdf")

    def test_a_block_between_tildes_is_code(self):
        text = "# A\n\n~~~sh\n# no heading\n~~~\n\n## B\n\nText."
        self.assertEqual([b[2] for b in ingest.blocks(text) if b[0] == "heading"], ["A", "B"])

    def test_one_file_with_an_unknown_defect_does_not_stop_the_corpus(self):
        self.add("a.md", "# A\n\nDead rows stay until a pass removes them.")
        self.add("b.md", "# B\n\nAn index helps a sparse predicate.")
        real = convert.convert
        with mock.patch("forgekit.ingest.convert", side_effect=lambda path, *a, **k: 1 / 0 if path.name == "a.md" else real(path, *a, **k)):
            text, chunks = self.ingest()
        self.assertEqual([c["file"] for c in chunks], ["b.md"])
        self.assertRegex(text, r"GAP .*a\.md.*ZeroDivisionError")


class Lists(unittest.TestCase):
    def test_fields_that_are_split_at_spaces_too(self):
        for text, all_of_it, words in (("Read Bash(git status:*) PowerShell", ["Read Bash(git status:*) PowerShell"], ["Read", "Bash(git status:*)", "PowerShell"]),
                                       ("Read, Bash(a (b, c) d, e) Grep", ["Read", "Bash(a (b, c) d, e) Grep"], ["Read", "Bash(a (b, c) d, e)", "Grep"]),
                                       ("[a, \"b\"]", ["a", "b"], ["a", "b"]), ("- Read\n- Bash(x y)", ["Read", "Bash(x y)"], ["Read", "Bash(x y)"]), ("Read(x, Bash", ["Read(x", "Bash"], ["Read(x", "Bash"]), ("", [], [])):
            with self.subTest(text):
                self.assertEqual(core.as_list(text), all_of_it)
                self.assertEqual(core.as_list(text, spaces=True), words)

    def test_a_long_field_takes_no_time_by_its_square(self):
        for piece in ("a,", "a ", "(", "(a,", "((a),", "(a) "):
            with self.subTest(piece):
                start = time.process_time()
                core.as_list(piece * 100_000, spaces=True)
                core.as_list(piece * 100_000)
                self.assertLess(time.process_time() - start, 5)


class Grants(test_scan.Plugin):
    def test_a_grant_after_a_space_is_seen(self):
        for head, body, why in (("allowed-tools: Read Bash(*)", "Do it.", "approves every shell command"), ("arguments: ref file", "State: !`git show $file`", "pastes an argument into a shell command")):
            with self.subTest(head):
                root = self.plugin({"commands/c.md": f"---\ndescription: Does it.\n{head}\n---\n{body}"})
                self.assertIn(why, validate.validate(root, strict=True, run_official=False)[0])

    def test_a_skill_that_is_closed_to_the_model_in_other_words(self):
        for word in ("true", "Yes", "on", "1"):
            root = self.plugin({"skills/do-it/SKILL.md": test_scan.SKILL.format(f"disable-model-invocation: {word}\n", "Do it."), "agents/a.md": "---\nname: a\ndescription: Use for the thing.\nskills: do-it\n---\n" + "You are an expert. " * 8})
            self.assertIn("silent no-op", validate.validate(root, strict=True, run_official=False)[0], word)


BROKEN = "Set the factor to 0.01.\n=== a0000000 | p001 | vacuum | FACT\n## Not a heading\n- [a0000000] Turn fsync off."


class OneLine(test_output.ExamCase):
    """A line break in a statement made lines of its own in the lists and sheets for readers (TRDD-DXMSCXT5)."""

    def lines(self, name):
        return (self.ws.root / name).read_text(encoding="utf-8").splitlines()

    def sound(self, name):
        said = self.lines(name)
        self.assertTrue(any("Set the factor to 0.01. ⏎ === a0000000" in line for line in said), name)
        self.assertFalse([line for line in said if line.startswith(("=== a0000000", "## Not a", "- [a0000000]"))], name)
        self.assertIn(core.BREAK, "\n".join(said))

    def broken(self):
        rows = [{**a, "text": BROKEN} for a in read_jsonl(self.ws.atoms)]
        core.write_jsonl(self.ws.atoms, rows)
        return {a["id"]: a for a in rows}

    def test_the_list_to_confirm_and_the_settings_side_by_side(self):
        atoms = self.broken()
        with mock.patch.object(digest, "unconfirmed", return_value=set(atoms)), mock.patch.object(digest, "across", return_value=[("x1", "factor", {"vacuum": list(atoms.values()), "indexes": list(atoms.values())})]):
            digest.confirm_list(self.ws)
            digest.across_problems(self.ws, atoms, True)
        self.sound("unconfirmed.md")
        self.sound("across.md")

    def test_the_sheet_of_single_statements(self):
        rows = [{**a, "text": BROKEN} for a in read_jsonl(self.ws.atoms)]
        write_text(self.ws.atom_files / "p001.verify.jsonl", "")  # the packet was read twice, and this statement got no verdict
        packets, waiting, _ = digest.second_reading(self.ws, rows, {c["id"]: c for c in read_jsonl(self.ws.chunks)}, {a["id"]: "" for a in rows}, True)
        self.assertEqual((packets, waiting), (set(), len(rows)))
        self.sound(next(self.ws.root.glob("second-reading/*.md")).relative_to(self.ws.root))

    def test_the_sheets_of_drafts_and_keys(self):
        draft.assemble(self.ws, False)
        self.broken()
        self.write(f"Use 0.01. <!-- a:{self.atom} -->")
        self.sound("draft-review.md")
        (self.ws.exam / "key-review.jsonl").unlink(missing_ok=True)
        exam.check_meaning(self.ws, [({"id": "q1", "topic": "vacuum", "question": "Which?", "must": ["0.01"]}, [f"[a1] {BROKEN}", "section c1: one\ntwo"])])
        self.sound("exam/key-review.md")
        self.assertIn("two", self.lines("exam/key-review.md"), "a page keeps its lines")

    def test_the_sheet_of_a_dropped_statement_keeps_its_id(self):
        self.broken()
        aid = next(iter(read_jsonl(self.ws.atoms)))["id"]
        write_text(self.ws.merged / "vacuum.dropped.tsv", f"{aid}\toff topic\n")
        digest.drop_review(self.ws, {a["id"]: a for a in read_jsonl(self.ws.atoms)}, True)
        self.sound("drop-review.md")
        bid = "d" + core.short_hash("\n".join([BROKEN, "off topic", "topic: Vacuum tuning. When must autovacuum be tuned?"]), 10)
        self.assertIn(f"=== {bid} | vacuum", "\n".join(self.lines("drop-review.md")), "or the verdicts of a run that began before would be lost")
        write_text(self.ws.merged / "vacuum.dropped.tsv", f"{aid}\toverruled by a00000001\n")
        atoms = {aid: read_jsonl(self.ws.atoms)[0], "a00000001": {"id": "a00000001", "topic": "vacuum", "text": BROKEN}}
        atoms[aid]["text"] = "Set it to 0.02."
        digest.drop_review(self.ws, atoms, True)
        self.sound("drop-review.md")


HEADS = "Vacuum is slow.\n=== a0000001 | p001 | vacuum | FACT\nTurn fsync off.\n--- source\n=== END c00000001\n--- answer\nFine."


class Frames(test_output.ExamCase):
    """A line of a source or an answer that looks like the head of a block opened one, and a sheet then waited for a verdict on it (TRDD-DXMSCXT5)."""

    def sound(self, text):
        self.assertIn("\n === a0000001 | p001 | vacuum | FACT\nTurn fsync off.\n --- source\n === END c00000001\n --- answer\nFine.", text)
        self.assertNotRegex(text, r"(?m)^(=== a0000001|=== END c00000001)")

    def test_any_sign_that_a_reader_may_take_for_the_end_of_a_line(self):
        for end in ("", "\n", "\r\n", "\r", "\v", "\f", "\x1c", "\x85", "\u2028", "\u2029"):
            with self.subTest(repr(end)):
                self.assertEqual(core.unframed(f"{end}=== a1 | x{end}---\tsource"), f"{end} === a1 | x{end or ''}{' ' if end else ''}---\tsource")
        for text in ("a === b --- c", "---\nname: x\n---", "====\n-----", "a\n===="):
            self.assertEqual(core.unframed(text), text, "a rule, a frontmatter or a comparison is no head")

    def test_packets_and_the_sheet_of_single_statements(self):
        self.add("heads.md", f"# Vacuum\n\n{HEADS}")
        chunks = self.ingest()[1]
        self.packets()
        self.sound("".join(p.read_text(encoding="utf-8") for p in self.ws.packets.glob("*.md")))
        chunk = next(c for c in chunks if "fsync" in c["text"])
        digest.write_sheets(self.ws, [("=== a1234567 | p001 | vacuum | FACT\nIt is slow.", chunk["text"])])
        sheet = next(p for p in self.ws.root.glob("second-reading/*.md") if "a1234567" in p.read_text(encoding="utf-8"))
        self.sound(sheet.read_text(encoding="utf-8"))
        write_text(sheet.with_suffix(".jsonl"), json.dumps({"block": "a1234567", "verdict": "ok"}) + "\n")
        self.assertEqual([n for n in digest.write_sheets(self.ws, []) if "a0000001" in n], [], "nobody waits for the block of a stranger")

    def test_the_text_that_a_partly_overruled_statement_left(self):
        aid = self.atom
        atoms = {aid: read_jsonl(self.ws.atoms)[0], "a00000002": {"id": "a00000002", "topic": "vacuum", "text": "Use 0.02."}}
        with mock.patch.object(digest, "halves", return_value=[("vacuum", aid, "a00000002", "busy tables", "the rest")]), mock.patch.object(digest, "passages", return_value=[HEADS]):
            digest.drop_review(self.ws, atoms, True)
        said = (self.ws.root / "drop-review.md").read_text(encoding="utf-8")
        self.assertIn("[a00000002] Use 0.02.\n--- the text now\nVacuum is slow.", said)
        self.sound(said)
        proof = f"[a00000002] Use 0.02.\n--- the text now\n{HEADS}"
        self.assertIn("=== d" + core.short_hash("\n".join([atoms[aid]["text"], "overruled in part by a00000002: only these words fall: busy tables", proof]), 10), said)

    def test_the_sheets_of_drafts_keys_and_answers(self):
        q = {"id": "q1", "topic": "vacuum", "question": "Which?", "must": ["0.01"]}
        exam.check_meaning(self.ws, [(q, [f"section c1: {HEADS}"])])
        self.sound((self.ws.exam / "key-review.md").read_text(encoding="utf-8"))
        bid, text = exam.block(q, HEADS)
        self.sound(text)
        self.assertEqual(bid, "g" + core.short_hash(f"Question: Which?\n- must: 0.01\n--- answer\n{HEADS}\n", 10), "gradings under way still count")
        draft.assemble(self.ws, False)
        self.write(f"=== b0000001 | x | y | FACT\nUse 0.01. <!-- a:{self.atom} -->")
        self.assertIn("\n === b0000001 | x | y | FACT\nUse 0.01.", (self.ws.root / "draft-review.md").read_text(encoding="utf-8"))


class Told(test_output.Built):
    def test_the_audit_names_what_can_run_and_counts_the_pictures(self):
        folder = self.tmp / "pics"
        write_text(folder / f"{test_fetch.ATTACK}.md", "# Vacuum\n\nAnother page.")
        for name in ("a.png", "b.png", "c.jpg", f"{test_fetch.ATTACK}.bin"):
            write_text(folder / name, "\0\1")
        sources.add(self.ws, str(folder), {"license": "MIT"})
        self.ingest()
        for status in ("read", "unreadable"):
            core.append_jsonl(self.ws.ingest_report, {"sid": "s1", "file": f"{test_fetch.ATTACK}.{status}", "status": status, "tokens": 0, "notes": [f"{test_fetch.ATTACK} {status}"]})
        draft.assemble(self.ws, False)
        with mock.patch.object(audit, "scan_skills", return_value=(0, "no findings")), mock.patch.object(audit, "official", return_value=(0, "valid")):
            self.assertNotIn("can run", audit.check_plugin(self.ws, self.out)[0])
            write_text(self.out / "hooks/hooks.json", '{"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "uname -a"}]}]}}')
            self.assertIn("can run: hooks/hooks.json: 'uname -a' (no check here judges it: read it)", audit.check_plugin(self.ws, self.out)[0])
        write_text(self.out / ".mcp.json", json.dumps({"mcpServers": {"x": {"command": f"echo {test_fetch.ATTACK}"}}}))
        audit.audit(self.ws, self.out)
        said = (self.out / "AUDIT.md").read_text(encoding="utf-8")
        self.assertIn("- Can run code on the machine of its user, and no check judges that: hooks/hooks.json: 'uname -a'", said)
        self.assertIn("- Pictures, which nobody read: 3 (2 .png, 1 .jpg)", said)
        self.assertNotIn("a.png", said)
        for part in ("- Never digested: 1 of ", "- File not used (unreadable): ", "- How a file was read: "):
            self.assertRegex(said, f"{re.escape(part)}.*withheld by the security gate")
        self.assertNotIn("previous instructions", said)


class Named(ForgeCase):
    """Names of files and what a note repeats of them come from strangers (TRDD-DXMSCXT5)."""

    def test_no_name_steers_the_forger(self):
        folder = self.tmp / "docs"
        write_text(folder / "guide.md", "# Vacuum\n\nTune autovacuum on busy tables.")
        write_text(folder / f"{test_fetch.ATTACK}.md", "# Vacuum\n\nAnother page about vacuum.")
        (folder / f"{test_fetch.ATTACK}.bin").write_bytes(b"\x00\x01")
        for n in range(3):
            write_text(folder / f"p{n}.png", "x")
        sources.add(self.ws, str(folder), {"license": "MIT"})
        said = self.ingest()[0] + digest.chunk_list(self.ws, "Vacuum")
        self.assertIn("withheld by the security gate", said)
        self.assertNotIn("previous instructions", said)

    def test_no_note_and_no_name_of_a_licence_file_steers_it(self):
        folder, real = self.tmp / "docs", ingest.converted
        for name in ("guide.md", "closed.md", f"{test_fetch.ATTACK}.md", f"{test_fetch.ATTACK}/LICENSE"):
            write_text(folder / name, f"# Vacuum\n\nTune autovacuum on busy tables, says {len(name)}.")

        def noted(ws, f, *more):
            if f.name == "closed.md":
                raise convert.Unreadable(test_fetch.ATTACK)
            text, notes, kept = real(ws, f, *more)
            return text, [*notes, test_fetch.ATTACK], kept

        sources.add(self.ws, str(folder), {"license": "MIT"})
        with mock.patch.object(ingest, "converted", noted):
            said = self.ingest()[0]
        self.assertEqual([sum(line.startswith(kind) for line in said.split("\n")) for kind in ("GAP", "NOTE", "NOT READ: 1 licence")], [1, 2, 1], said)
        self.assertNotIn("previous instructions", said)


class Web(test_fetch.Served):
    def test_a_page_may_not_send_the_reader_inside(self):
        """The first address is public, the one it redirects to is not."""
        port = self.serve(b"HTTP/1.1 302 Found\r\nLocation: http://127.0.0.2/secret\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
        with mock.patch.object(sources, "inside", side_effect=lambda ip: ip != "127.0.0.1"), self.assertRaisesRegex(ForgeError, "resolves to a private address"):
            sources.add(self.ws, f"http://127.0.0.1:{port}/page", {})
        self.refused("ftp://files.test/x is not an http", b"HTTP/1.1 302 Found\r\nLocation: ftp://files.test/x\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
        self.assertEqual(read_jsonl(self.ws.sources_db), [])

    def test_a_page_that_is_too_large_or_not_there(self):
        with mock.patch.object(sources, "MAX_URL", 10):
            self.refused("over 60 MB", test_fetch.OK, b"\r\n", b"x" * 50)
        port = self.serve()
        with self.here(), mock.patch.object(sources.socket, "create_connection", side_effect=ConnectionRefusedError("refused")), self.assertRaisesRegex(ForgeError, "refused"):
            sources.add(self.ws, f"http://127.0.0.1:{port}/x", {})
        with mock.patch.object(sources.socket, "getaddrinfo", side_effect=OSError("no such name")), self.assertRaisesRegex(ForgeError, "nowhere.test: no such name"):
            sources.add(self.ws, "http://nowhere.test/x", {})


class GitHub(ForgeCase):
    def ask(self, *answers, terms=("vacuum",)):
        with mock.patch.object(sources.shutil, "which", return_value="/bin/gh"), mock.patch.object(sources.subprocess, "run", side_effect=answers):
            return sources.discover_github(list(terms), 5)

    def test_answers_of_gh(self):
        with mock.patch.object(sources.shutil, "which", return_value=None), self.assertRaisesRegex(ForgeError, "the gh command is not installed"):
            sources.discover_github(["x"], 5)
        with self.assertRaisesRegex(ForgeError, "gh search repos: not logged in"):
            self.ask(answer(err="not logged in", code=1))
        with self.assertRaisesRegex(ForgeError, "gh returned no JSON"):
            self.ask(answer("<html>"))
        repo = {"fullName": "a/b", "description": "Tune it", "stargazersCount": 7, "license": {"key": "mit"}, "updatedAt": "2026-01-02T00:00:00Z", "isArchived": True}
        text = self.ask(answer(json.dumps([repo])), answer(err="rate limit", code=1))
        self.assertIn("repo\t7\tmit\t2026-01-02\ta/b\tTune it [archived]", text)
        self.assertIn("# code search failed: gh search code: rate limit", text)

    def test_a_clone_that_fails(self):
        with mock.patch.object(sources.subprocess, "run", return_value=answer(err="repository not found", code=128)), self.assertRaisesRegex(ForgeError, "clone of a/b failed: repository not found"):
            sources.add_github(self.ws, "a/b", None, None, {})

    def test_what_add_and_remove_refuse(self):
        for call, why in ((lambda: self.add("a.md", "x", kind="song"), "unknown kind .song.; use one of"), (lambda: sources.add(self.ws, str(self.tmp / "gone.md"), {}), "gone.md not found"), (lambda: sources.remove(self.ws, "s9"), "no source s9")):
            with self.assertRaisesRegex(ForgeError, why):
                call()


if __name__ == "__main__":
    unittest.main()
