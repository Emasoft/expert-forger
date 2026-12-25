"""The shell examples of the bundled guides do what their text says: forged plugins copy them (TRDD-BS8XRWH0, TRDD-PN3QJA4B)."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from helper import ROOT

from forgekit import validate
from forgekit.core import as_list

SETTINGS, HOOKS = ROOT / "skills/plugin-settings", ROOT / "skills/hook-development"


@unittest.skipUnless(all(map(shutil.which, ("bash", "jq", "openssl"))), "needs bash, jq and openssl")
class Examples(unittest.TestCase):
    def test_no_example_lets_an_argument_into_a_shell_command(self):
        """`!`git add '$0'`` runs whatever stands in the argument, and nobody is asked: forged commands copied it (TRDD-66E08367)."""
        seen = 0
        for path in [*ROOT.glob("skills/**/*.md"), *ROOT.glob("commands/*.md"), *ROOT.glob("agents/*.md")]:
            text = path.read_text()
            for run in re.findall(r"(?:!|BANG)`([^`\n]+)`", text):
                seen += 1
                self.assertNotRegex(run, r"\$(\d|ARGUMENTS)", path)
            for line in re.findall(r"(?m)^\s*allowed-tools:(.*)$", text):
                self.assertEqual([t for t in as_list(line) if validate.EVERY_COMMAND.match(t) and "❌" not in line], [], path)
        self.assertGreater(seen, 20)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)

    def run_script(self, script, *args, given="", **env):
        return subprocess.run(["bash", str(script), *args], input=given, capture_output=True, text=True, timeout=30, env={**os.environ, **env})

    def test_an_absent_setting_does_not_end_the_hook(self):
        """grep failed on the field that was not there, `set -e` ended the hook, and the write went ahead unguarded."""
        (self.tmp / ".claude").mkdir()
        (self.tmp / ".claude/my-plugin.local.md").write_text("---\nenabled: true\nmode: standard\n---\n")
        for path, code in (("/etc/passwd", 2), ("notes.txt", 0)):
            r = self.run_script(SETTINGS / "examples/read-settings-hook.sh", given=json.dumps({"tool_input": {"file_path": path}}), CLAUDE_PROJECT_DIR=str(self.tmp))
            self.assertEqual(r.returncode, code, r)

    def test_the_parser_says_which_field_is_missing(self):
        settings = self.tmp / "s.md"
        settings.write_text("---\nenabled: true\nname: \"a b\"\n---\nenabled: no\n")
        for field, code, out, err in (("missing", 1, "", "Error: Field 'missing' not found in frontmatter\n"), ("enabled", 0, "true\n", ""), ("name", 0, "a b\n", "")):
            r = self.run_script(SETTINGS / "scripts/parse-frontmatter.sh", str(settings), field)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (code, out, err))

    def test_no_example_reads_a_field_with_a_command_that_fails(self):
        for path in sorted(SETTINGS.rglob("*")):
            if path.is_file():
                for line in re.findall(r"(?m)^.*=\$\(.*\| *grep .*$", path.read_text()):
                    self.assertIn("|| true", line, path)

    def test_a_cached_check_is_about_the_content_and_decides_nothing(self):
        """The cache was keyed on the path and answered "allow": any later content for that path went through without a question."""
        guide = (HOOKS / "references/advanced.md").read_text()
        (self.tmp / "hook.sh").write_text(re.search(r"(?s)### Caching.*?```bash\n(.*?)```", guide)[1])
        (self.tmp / "validate.sh").write_text('echo run >> "$CLAUDE_PLUGIN_DATA/runs"\n! grep -q secret\n')
        said = lambda content, raw=None: self.run_script(self.tmp / "hook.sh", given=raw if raw is not None else json.dumps({"tool_input": {"file_path": "a.txt", "content": content}}), CLAUDE_PLUGIN_DATA=str(self.tmp))  # noqa: E731
        codes = [(r.returncode, r.stdout) for r in map(said, ("fine", "fine", "secret", "secret", "other"))]
        self.assertEqual(codes, [(0, ""), (0, ""), (2, ""), (2, ""), (0, "")])
        self.assertEqual((self.tmp / "runs").read_text().count("run"), 4, "only the second one came from the cache")
        (self.tmp / "validate.sh").write_text("! grep -q -e secret -e fine\n")
        self.assertEqual([said(text).returncode for text in ("fine", "other")], [2, 0], "a stricter check asks again")
        for broken in ("no json", "{}", ""):
            self.assertEqual(said("", broken).returncode, 2, "an input that cannot be read must not pass as checked")
        self.assertNotRegex(guide, r"VALUES \([^)]*\$input", "hook input inside SQL text")


if __name__ == "__main__":
    unittest.main()
