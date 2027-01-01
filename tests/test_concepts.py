"""Picking skills by what they are about (TRDD-YN8IX5RQ)."""
import contextlib
import hashlib
import http.server
import io
import json
import os
import threading
import unittest
from pathlib import Path
from unittest import mock

from helper import ForgeCase

# isort: split
from forgekit import cli, concepts, sources
from forgekit.core import ForgeError, write_json, write_text

HOME = concepts.home  # before a test puts another in its place
REAL = HOME()
SKILL = "---\nname: {}\ndescription: {}\n---\n# Text\n\n{}"


class Search(ForgeCase):
    def setUp(self):
        super().setUp()
        self.root = self.tmp.resolve() / "home/.claude"
        roots = mock.patch.object(Path, "home", return_value=self.tmp / "home")
        roots.start()
        self.addCleanup(roots.stop)

    def skill(self, where, name, about="Keep databases fast by looking at their plans.", text="Words."):
        write_text(self.root / where / "SKILL.md", SKILL.format(name, about, text))

    def found(self, **how):
        return {row[2]: row[1].relative_to(self.root).as_posix() for row in sources.told_skills(sources.local_roots(), **{"agents": False, **how}).values()}

    def test_only_the_folder_of_claude_code_is_searched_and_nothing_put_away(self):
        self.skill("skills/one", "one")
        self.skill("plugins/marketplaces/m/p/skills/two", "two")
        self.skill("_orphaned/three", "three")
        for gone in ("plugins/.trash/x", "SECURITY_QUARANTINE/x", "skills/node_modules/x", "../elsewhere/x"):
            self.skill(gone, "gone")
        write_text(self.root / "agents/four.md", "---\nname: four\ndescription: An agent that looks at slow databases and their plans.\n---\nText.")
        self.assertEqual(self.found(), {"one": "skills/one", "two": "plugins/marketplaces/m/p/skills/two", "three": "_orphaned/three"})
        self.assertIn("four", self.found(agents=True))

    def test_an_installed_copy_counts_before_one_of_a_marketplace(self):
        for where in ("plugins/marketplaces/m/p/skills/one", "plugins/cache/m/p/1.0/skills/one", "plugins/cache/m/p/2.0/skills/one"):
            self.skill(where, "one", text=where)
        os.utime(self.root / "plugins/cache/m/p/1.0", (1, 1))
        self.assertEqual(self.found(), {"one": "plugins/cache/m/p/2.0/skills/one"})
        self.skill("plugins/cache/m/p/1.0/skills/old", "old")
        os.utime(self.root / "plugins/cache/m/p/1.0", (1, 1))
        self.assertNotIn("old", self.found(), "an older version of a plugin is not walked again as a part of the whole folder")

    def test_without_the_model_the_words_have_to_do_and_the_reader_is_told(self):
        self.skill("skills/one", "one")
        self.skill("skills/two", "two", "Bake bread with a slow rise.")
        out = sources.discover_local(["fast databases"], None, 5)
        self.assertIn("/skills/one\t", out)
        self.assertNotIn("/skills/two\t", out)
        self.assertIn("# ranked by the words of the query only", out)
        self.assertIn("setup-concepts", out)
        with self.assertRaisesRegex(ForgeError, "not set up"):
            sources.index_skills(None, False)

    def ready(self):
        write_json(concepts.home() / "ready.json", {})

    def test_the_answer_of_the_model_is_shown_with_its_reasons(self):
        self.ready()
        for name in ("one", "two", "three"):
            self.skill(f"skills/{name}", name, f"Keep databases of kind {name} fast by looking at their plans.")
        asked = {}

        def work(texts, queries=(), top=25):
            asked.update(texts=texts, queries=queries, top=top)
            one, three, two = sorted(texts, key=texts.get)
            first = {"key": three, "score": 0.91, "near": [one], "concepts": ["Databases"], "about": []}
            return [{"query": ["Databases"], "hits": [first]}, {"query": [], "hits": [{"key": two, "score": 0.4, "near": [], "concepts": [], "about": ["Speed", "Plans", "Other"]}, {**first, "near": []}]}]

        with mock.patch.object(concepts, "work", side_effect=work):
            out = sources.discover_local(["fast databases", "plans"], None, 7).split("\n")
        self.assertEqual((asked["queries"], asked["top"], len(asked["texts"])), (["fast databases", "plans"], 7, 3), "one call for all questions")
        self.assertIn("three: Keep databases of kind three fast by looking at their plans.", asked["texts"].values())
        self.assertEqual((out[1], out[3]), ("# fast databases: about Databases", "# plans: about no concept that the model knows"))
        self.assertRegex(out[2], r"^0\.91\t.*/skills/three\tDatabases\tKeep databases of kind three")
        self.assertEqual(out[4], "# the best score is 0.40, so probably no skill here is about this")
        self.assertRegex(out[5], r"^0\.40\t.*/skills/two\tSpeed, Plans\t", "without a shared concept it says what the skill is about")
        self.assertEqual(out[6:], ["# listed above, and fit here too: three", "# 2 of 3 different skills, the best 7 for each question; 1 other versions of these left out; raise --limit for more"])

    def test_several_questions_get_short_lists(self):
        """A model reads the whole answer: 25 skills for each topic of a map would be hundreds of lines."""
        self.assertEqual([concepts.room(n) for n in (1, 2, 8, 10, 11, 25)], [25, 20, 5, 4, 3, 3])
        said = io.StringIO()
        with contextlib.redirect_stdout(said), self.assertRaises(SystemExit):
            cli.main(["discover-local", "--help"])
        self.assertIn("and 3 from 11 on", " ".join(said.getvalue().split()))
        self.ready()
        self.skill("skills/one", "one")
        with mock.patch.object(concepts, "work", side_effect=lambda texts, queries, top: [{"query": [], "hits": []}] * len(queries)) as work:
            sources.discover_local(["a"] * 8, None)
            self.assertEqual(work.call_args[0][2], 5)
            sources.discover_local(["a"] * 8, None, 30)
            self.assertEqual(work.call_args[0][2], 30)

    def test_many_new_skills_are_encoded_on_request_only(self):
        self.ready()
        for n in range(4):
            self.skill(f"skills/s{n}", f"s{n}")
        with mock.patch.object(concepts, "AT_ONCE", 2), mock.patch.object(concepts, "work") as work:
            out = sources.discover_local(["databases"], None, 5)
            self.assertIn("4 of 4 skills are not encoded yet. Run expert-forge index-skills once", out)
            self.assertNotIn("taken together", out)
            self.assertIn("all questions were taken together", sources.discover_local(["databases", "plans"], None, 5))
            self.assertIn("/skills/s0\t", out, "until then the words have to do")
            self.assertFalse(work.called)
            self.assertIn("4 different skills, 4 of them encoded now", sources.index_skills(None, False))
            texts = work.call_args[0][0]
            write_text(concepts.cache() / "keys.txt", "\n".join(list(texts)[:3]) + "\n")
            sources.index_skills(None, False)
            self.assertEqual(list(work.call_args[0][0]), list(texts)[3:], "what is encoded stays")

    def test_a_skill_that_says_little_is_told_by_its_headings(self):
        self.assertEqual(concepts.gist("x", {"description": "Fast."}, "# Vacuum\n\n```sh\n# no heading\n```\nTune it."), "x: Fast. Vacuum # Vacuum ```sh # no heading ``` Tune it.")
        self.assertEqual(len(concepts.gist("x", {"description": "word " * 400}, "")), 603)

    def test_commands_reach_the_search(self):
        with mock.patch.object(sources, "discover_local", return_value="") as search:
            cli.main(["discover-local", "databases", "--agents", "--everywhere"])
        search.assert_called_once_with(["databases"], None, None, True, True)


class Setup(ForgeCase):
    """Nothing is fetched without the word of the user, and nothing is kept that is not the expected file."""

    DATA = b"weights " * 5000

    def setUp(self):
        super().setUp()
        case = self
        self.asked = []

        class Files(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                case.asked.append(self.headers.get("Range"))
                at = int((self.headers.get("Range") or "bytes=0-")[6:-1])
                self.send_response(206 if at else 200)
                self.send_header("Content-Length", str(len(case.DATA) - at))
                self.end_headers()
                self.wfile.write(case.DATA[at:])

            def log_message(self, *_):
                pass

        server = http.server.HTTPServer(("127.0.0.1", 0), Files)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_port}/model.bin"

    def test_the_model_lies_in_the_data_folder_and_no_variable_moves_it(self):
        """The settings of a repository can set variables, and a program is started from there."""
        with mock.patch.dict(os.environ, {"EXPERT_FORGE_DATA": "/repo", "CLAUDE_PLUGIN_DATA": "/repo"}), mock.patch.object(Path, "home", return_value=Path("/home/me")):
            self.assertEqual(HOME().as_posix(), "/home/me/.claude/plugins/data/expert-forger/uce-250b1e7e")
            with mock.patch.object(concepts, "HERE", Path("/home/me/.claude/plugins/cache/shop/forge/1.0/scripts/forgekit")):
                self.assertEqual(HOME().as_posix(), "/home/me/.claude/plugins/data/forge-shop/uce-250b1e7e")

    def test_nothing_happens_without_a_yes(self):
        text, done = concepts.setup(False)
        self.assertFalse(done)
        self.assertRegex(text, r"needs 1\.5 GB, once.*Nothing was downloaded yet: ask the user")
        self.assertFalse(concepts.home().exists())

    def test_a_wrong_file_is_refused_and_a_stopped_download_goes_on(self):
        target = self.tmp / "model.bin"
        with self.assertRaisesRegex(ForgeError, "its hash differs"):
            concepts.fetch(self.url, len(self.DATA), "0" * 64, self.tmp)
        self.assertEqual([p.name for p in self.tmp.glob("model.bin*")], [])
        (self.tmp / "model.bin.part").write_bytes(self.DATA[:1000])
        concepts.fetch(self.url, len(self.DATA), hashlib.sha256(self.DATA).hexdigest(), self.tmp)
        self.assertEqual((target.read_bytes(), self.asked), (self.DATA, [None, "bytes=1000-"]))
        concepts.fetch(self.url, len(self.DATA), "0" * 64, self.tmp)
        self.assertEqual(len(self.asked), 2, "a file with its final name was checked before")

    def test_the_runtime_is_pinned_by_hash_and_never_compiled(self):
        lines = (concepts.HERE / "uce-requirements.txt").read_text(encoding="utf-8").split("\n")
        self.assertEqual([line.split("==")[0] for line in lines if "==" in line], ["numpy", "onnxruntime", "tokenizers"])
        self.assertGreater(sum("--hash=sha256:" in line for line in lines), 50)
        for uv in ("/bin/uv", None):
            with mock.patch.object(concepts.shutil, "which", return_value=uv), mock.patch.object(concepts, "told") as told, mock.patch.object(concepts.sys, "version_info", (3, 13, 0)):
                concepts.make_runtime(self.tmp / "env")
            self.assertLessEqual({"--no-deps", "--require-hashes", "--only-binary=:all:"}, set(told.call_args[0][0]))
        with mock.patch.object(concepts.shutil, "which", return_value=None), mock.patch.object(concepts.sys, "version_info", (3, 9, 0)), self.assertRaisesRegex(ForgeError, "UNAVAILABLE: the concept search needs uv"):
            concepts.make_runtime(self.tmp / "env")

    def test_a_model_with_another_answer_is_not_used(self):
        def fetch(url, size, digest, folder):
            write_text(folder / url.rsplit("/", 1)[1], "concept_id,label,category\n1,Tennis,semantic\n0,Speed,semantic\n")

        for answer, fine in ((["Tennis"], False), ([concepts.CONCEPT], True)):
            with self.subTest(answer), mock.patch.object(concepts, "make_runtime"), mock.patch.object(concepts, "fetch", side_effect=fetch), mock.patch.object(concepts, "work", return_value=[{"query": answer}]):
                if fine:
                    self.assertTrue(concepts.setup(True)[1])
                else:
                    with self.assertRaisesRegex(ForgeError, "does not give the published result"):
                        concepts.setup(True)
                self.assertEqual(concepts.ready(), fine)
        self.assertEqual(json.loads((concepts.home() / "labels.json").read_text(encoding="utf-8")), [["Speed", "semantic"], ["Tennis", "semantic"]])


@unittest.skipUnless((REAL / "ready.json").exists(), "needs the model: expert-forge setup-concepts")
class Model(ForgeCase):
    def test_the_model_finds_a_skill_by_what_it_is_about(self):
        texts = {concepts.key(t): t for t in ("tune-pg: Fix slow queries in PostgreSQL with indexes and EXPLAIN.", "tune-pg-2: Fix slow queries in PostgreSQL with indexes and EXPLAIN!", "bread: Bake bread with a slow rise and good flour.",
                                              "a11y: Make web pages work with screen readers and the keyboard.")}
        with mock.patch.object(concepts, "home", return_value=REAL), mock.patch.object(concepts, "cache", return_value=self.tmp / "cache"):
            answer, bread = concepts.work(texts, ["speed up a relational database", "how do I make a loaf"], 3)
            self.assertEqual(concepts.encoded(), set(texts))
            before = sorted(p.stat().st_mtime_ns for p in (self.tmp / "cache").glob("*.npz"))
            again, = concepts.work(texts, ["help blind people use a site"], 3)
        self.assertIn("PostgreSQL", texts[answer["hits"][0]["key"]])
        self.assertIn("bread", texts[bread["hits"][0]["key"]], "each question has an answer of its own")
        self.assertEqual(len(answer["hits"][0]["near"]), 1, "another version of the same skill is no second hit")
        self.assertTrue(answer["hits"][0]["concepts"], answer)
        self.assertIn("a11y", texts[again["hits"][0]["key"]], "no word of the query stands in it")
        self.assertEqual(sorted(p.stat().st_mtime_ns for p in (self.tmp / "cache").glob("*.npz")), before, "nothing is encoded twice")


if __name__ == "__main__":
    unittest.main()
