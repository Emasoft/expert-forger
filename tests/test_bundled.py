"""The shell examples of the bundled guides do what their text says: forged plugins copy them (TRDD-BS8XRWH0)."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from helper import ROOT

SETTINGS = ROOT / "skills/plugin-settings"


@unittest.skipUnless(all(map(shutil.which, ("bash", "jq", "openssl"))), "needs bash, jq and openssl")
class Examples(unittest.TestCase):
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



if __name__ == "__main__":
    unittest.main()
