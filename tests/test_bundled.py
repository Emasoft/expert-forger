"""The shell examples of the bundled guides do what their text says: forged plugins copy them (TRDD-BS8XRWH0, TRDD-PN3QJA4B)."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from helper import ROOT

# isort: split
from forgekit import validate
from forgekit.core import as_list

SETTINGS, HOOKS = ROOT / "skills/plugin-settings", ROOT / "skills/hook-development"


@unittest.skipUnless(os.name != "nt" and all(map(shutil.which, ("bash", "jq", "openssl"))), "needs no Windows, bash, jq and openssl")
class Examples(unittest.TestCase):
    def test_no_example_lets_an_argument_into_a_shell_command(self):
        """`!`git add '$0'`` runs whatever stands in the argument, and nobody is asked: forged commands copied it (TRDD-66E08367)."""
        seen = 0
        for path in [*ROOT.glob("skills/**/*.md"), *ROOT.glob("commands/*.md"), *ROOT.glob("agents/*.md")]:
            text = path.read_text(encoding="utf-8")
            for run in re.findall(r"(?:!|BANG)`([^`\n]+)`", text):
                seen += 1
                self.assertNotRegex(run, r"\$(\d|ARGUMENTS)", path)
            for line in re.findall(r"(?m)^\s*allowed-tools:(.*)$", text):
                self.assertEqual([t for t in as_list(line) if (validate.EVERY_COMMAND.match(t) or re.search(r"/\*\)$", t) and "scripts" in t) and "❌" not in line], [], path)
        self.assertGreater(seen, 15)  # just under the real number, so that the search cannot go blind unseen

    def test_an_example_approves_each_command_that_it_injects(self):
        """An injected command never asks, so one without a grant ends the whole example (TRDD-66E08367)."""
        seen = 0
        for path in [*ROOT.glob("skills/**/*.md"), *ROOT.glob("commands/*.md")]:
            text = path.read_text(encoding="utf-8").replace("<PLUGIN_ROOT>", "${CLAUDE_PLUGIN_ROOT}")
            whole = re.findall(r"(?ms)\A---\n(.*?)\n---\n(.*)", re.sub(r"(?ms)^[ \t]*(```+).*?^[ \t]*\1[ \t]*$", "", text))  # the guide itself, and each example with a head of its own
            for head, body in [*whole, *re.findall(r"(?ms)(?:^[ \t]*```+\w*|<< 'EOF')\n[ \t]*---\n(.*?)\n[ \t]*---\n(.*?)(?=^[ \t]*```+[ \t]*$|^EOF$)", text)]:
                line = re.search(r"(?m)^[ \t]*allowed-tools:(.*)$", head)
                grants = re.findall(r"Bash\((.*?)\)(?=\s*[,\]\"']|\s*$)", line[1]) if line else []
                for run in re.findall(r"(?:!|BANG)`([^`\n]+)`", body):
                    for part in re.split(r"\s*(?:\|\||&&|\||;)\s*", re.sub(r"\s*\d?>\S*", "", run)):
                        seen += 1
                        if part.split()[0] in ("ls", "cat", "echo", "head", "tail", "grep", "find", "wc") or part in ("command", "command here") or re.match(r"git (status|diff|log|branch|show|rev-parse)\b", part):  # the documented commands that only read, inside the project
                            continue
                        self.assertTrue(any(part == g or g.endswith(":*") and f"{part} ".startswith(g[:-2] + " ") for g in grants), f"{path}: {part} is not in {grants}")
        self.assertGreater(seen, 21, seen)

    @staticmethod
    def blocks(text):
        """(language, text) of each fenced block, without the indent of a list."""
        for m in re.finditer(r"(?ms)^([ \t]*)(`{3,}|~{3,})[ \t]*(\w*)[^\n]*\n(.*?)^\1\2`*[ \t]*$", text):
            yield m[3].lower(), re.sub(rf"(?m)^{m[1]}", "", m[4])

    def test_every_template_and_script_in_the_guides_parses(self):
        """17 templates had an argument-hint that is no YAML, and three scripts an empty branch (TRDD-069332WF)."""
        seen = Counter()
        for path in [*ROOT.glob("skills/**/*.md"), *ROOT.glob("agents/*.md"), *ROOT.glob("commands/*.md")]:
            text = path.read_text(encoding="utf-8")
            self.assertEqual(validate.loose_yaml(text), [], path)
            for kind, block in self.blocks(text):
                if re.match(r"\s*---\n", block):
                    seen["frontmatter"] += 1
                    self.assertEqual(validate.loose_yaml(block.lstrip()), [], f"{path}\n{block[:300]}")
                elif kind in ("bash", "sh") and block.startswith("#!"):
                    seen["script"] += 1
                    r = subprocess.run(["bash", "-n"], input=block, capture_output=True, text=True, timeout=30)
                    self.assertEqual(r.returncode, 0, f"{path}: {r.stderr}")
                elif kind == "json" and "❌" not in block and "✅" not in block:
                    seen["json"] += 1
                    plain = block.replace("[...]", "[]").strip()
                    if plain[:1] not in "{[":  # a few lines of one entry each, with remarks; whoever copies a whole file gets no remarks with it
                        plain = "[%s]" % ",".join("{%s}" % line for line in re.sub(r'("(?:[^"\\]|\\.)*")|//[^\n]*', lambda m: m[1] or "", plain).split("\n") if line.strip())
                    try:
                        json.loads(plain)
                    except ValueError as e:
                        self.fail(f"{path}: {e}\n{block[:400]}")
        self.assertGreater(min(seen["frontmatter"], seen["json"], seen["script"]), 32, seen)

    def test_the_examples_for_servers_are_json(self):
        found = [json.loads(path.read_text(encoding="utf-8")) for path in ROOT.glob("skills/*/examples/*.json")]
        self.assertGreaterEqual(len(found), 3)

    def test_every_script_on_disk_runs(self):
        """Each script is run once so that it is content, and once so that it objects. A new script has no row here and fails."""
        good, bad, home = self.tmp / "good.md", self.tmp / "bad.md", self.tmp / "home"
        good.write_text("---\nenabled: true\n---\nbody\n")
        bad.write_text("no markers\n")
        (home / ".claude").mkdir(parents=True)
        (home / ".claude/my-plugin.local.md").write_text(good.read_text(encoding="utf-8"))
        env, write = {"CLAUDE_PROJECT_DIR": str(home), "CLAUDE_ENV_FILE": str(self.tmp / "env")}, lambda path: json.dumps({"tool_input": {"file_path": path, "command": f"ls {path}"}})
        rows = {"hook-development/scripts/test-hook.sh": (["--help"], "", ["gone.sh", "gone.json"], "", 1), "hook-development/scripts/hook-linter.sh": ([str(HOOKS / "examples/validate-write.sh")], "", ["gone.sh"], "", 1),
                "hook-development/examples/validate-write.sh": ([], write("a.py"), [], write("/etc/hosts"), 2), "hook-development/examples/validate-bash.sh": ([], write("a"), [], json.dumps({"tool_input": {"command": "mkfs x"}}), 2),
                "hook-development/examples/load-context.sh": ([], "", None, "", 1), "plugin-settings/scripts/parse-frontmatter.sh": ([str(good), "enabled"], "", [str(bad)], "", 1),
                "plugin-settings/scripts/validate-settings.sh": ([str(good)], "", [str(bad)], "", 1), "plugin-settings/examples/read-settings-hook.sh": ([], write("a.py"), [], write("/etc/hosts"), 2)}
        found = {p.relative_to(ROOT / "skills").as_posix(): p for p in ROOT.glob("skills/**/*.sh")}
        self.assertEqual(found.keys(), rows.keys())
        for name, (args, given, wrong, broken, code) in rows.items():
            with self.subTest(name):
                self.assertEqual(self.run_script(found[name], *args, given=given, **env).returncode, 0)
                again = env if wrong is not None else {**env, "CLAUDE_PROJECT_DIR": str(self.tmp / "gone")}
                self.assertEqual(self.run_script(found[name], *(wrong or []), given=broken, **again).returncode, code)

    def test_the_hook_tester_gives_the_verdict_of_the_hook(self):
        """A path with a space, or a bare name, made it call every hook failed, and missing arguments ended with 0 (TRDD-069332WF)."""
        tester, folder = HOOKS / "scripts/test-hook.sh", self.tmp / "a b"
        folder.mkdir()
        for event in ("PreToolUse", "PostToolUse", "Stop", "SubagentStop", "UserPromptSubmit", "SessionStart", "SessionEnd"):
            r = self.run_script(tester, "--create-sample", event)
            self.assertEqual((r.returncode, json.loads(r.stdout)["hook_event_name"]), (0, event))
        given = folder / "in put.json"
        given.write_text(self.run_script(tester, "--create-sample", "PreToolUse").stdout)
        for code, said, end in ((0, "Hook approved", 0), (2, "Hook blocked", 0), (1, "unexpected exit code: 1", 1)):
            for runnable in (0o755, 0o644):
                hook = folder / "it's a hook.sh"
                hook.write_text(f'#!/bin/bash\ngrep -q test.txt || exit 9\necho "said so"\nexit {code}\n')
                hook.chmod(runnable)
                r = self.run_script(tester, str(hook), str(given), CLAUDE_PROJECT_DIR=str(self.tmp), CLAUDE_ENV_FILE=str(self.tmp / "env"))
                self.assertEqual((r.returncode, said in r.stdout, "said so" in r.stdout), (end, True, True), r.stdout + r.stderr)
        bare = subprocess.run(["bash", str(tester), hook.name, given.name], cwd=folder, input="", capture_output=True, text=True, timeout=30)
        self.assertIn("unexpected exit code: 1", bare.stdout)
        for wrong in ([], ["x.sh"], ["--create-sample"], ["--create-sample", "Nope"], ["-t"], ["gone.sh", str(given)], [str(hook), "gone.json"], [str(hook), str(hook)]):
            self.assertEqual(self.run_script(tester, *wrong).returncode, 1, wrong)
        self.assertEqual(self.run_script(tester, "--help").returncode, 0)

    def test_the_hook_linter_tells_good_from_bad(self):
        """It warned of unquoted variables in every script, because its pattern also matched the first half of a quoted name."""
        linter, good = HOOKS / "scripts/hook-linter.sh", [HOOKS / "examples/validate-write.sh", HOOKS / "examples/validate-bash.sh", SETTINGS / "examples/read-settings-hook.sh"]
        r = self.run_script(linter, *map(str, good))
        self.assertEqual((r.returncode, r.stdout.count("No issues found")), (0, 3), r.stdout)
        bad = self.tmp / "bad.sh"
        for text, why, code in (("#!/bin/bash\nset -euo pipefail\nx=$(cat)\necho $x\nexit 0\n", "Unquoted variables" if shutil.which("shellcheck") else "Install shellcheck", 0), ("#!/bin/bash\nif true; then\n", "Does not parse", 1),
                                ("echo hi\n", "Missing shebang", 1), ("#!/bin/bash\ncat /Users/me/x\nexit 0\n", "Hardcoded absolute paths", 0), ("#!/bin/bash\ncat /opt/x\nexit 0\n", "Hardcoded absolute paths", 0)):
            bad.write_text(text)
            bad.chmod(0o755)
            r = self.run_script(linter, str(bad))
            self.assertEqual((r.returncode, why in r.stdout), (code, True), r.stdout)

    def test_the_settings_validator_always_gives_a_verdict(self):
        """It stopped without a word when no field was written in small letters."""
        settings = self.tmp / "s.md"
        for text, code, why in (("---\nenabled: true\nstrict_mode: false\n---\nbody\n", 0, "- enabled"), ("---\nEnabled: true\n---\nbody\n", 0, "- Enabled"), ("---\n- a list\n---\n", 0, "no key:value pairs"),
                                ("---\nenabled: maybe\n---\n", 0, "should be boolean"), ("no markers\n", 1, "found 0 '---' markers"), ("---\n---\n", 1, "Empty frontmatter")):
            settings.write_text(text)
            r = self.run_script(SETTINGS / "scripts/validate-settings.sh", str(settings))
            self.assertEqual((r.returncode, why in r.stdout, "structure is valid" in r.stdout), (code, True, code == 0), r.stdout + r.stderr)

    def test_the_example_hooks_decide_as_their_text_says(self):
        tool = lambda **given: json.dumps({"tool_input": given})  # noqa: E731
        for name, given, code, said in (("validate-write.sh", tool(file_path="src/a.py"), 0, ""), ("validate-write.sh", tool(file_path="../a"), 2, "Path traversal"), ("validate-write.sh", tool(file_path="/etc/hosts"), 2, "system directory"),
                                        ("validate-write.sh", tool(file_path="my.env"), 0, '"permissionDecision": "ask"'), ("validate-write.sh", "{}", 0, "continue"),
                                        ("validate-bash.sh", tool(command="ls -l"), 0, ""), ("validate-bash.sh", tool(command="x; rm -" + "rf y"), 2, "Dangerous command"), ("validate-bash.sh", tool(command="su -"), 0, '"permissionDecision": "ask"')):
            with self.subTest(name=name, given=given):
                r = self.run_script(HOOKS / "examples" / name, given=given)
                self.assertEqual((r.returncode, said in r.stdout + r.stderr), (code, True), r)
        for made, kind in (("package.json", "nodejs"), ("Cargo.toml", "rust"), ("pyproject.toml", "python"), (None, "unknown")):
            home, env = self.tmp / f"p-{kind}", self.tmp / f"env-{kind}"
            home.mkdir()
            if made:
                (home / made).write_text("")
            r = self.run_script(HOOKS / "examples/load-context.sh", CLAUDE_PROJECT_DIR=str(home), CLAUDE_ENV_FILE=str(env))
            self.assertEqual((r.returncode, env.read_text(encoding="utf-8")), (0, f"export PROJECT_TYPE={kind}\n"), r)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)

    def run_script(self, script, *args, given="", **env):
        return subprocess.run(["bash", str(script), *args], input=given, capture_output=True, text=True, timeout=120, env={**os.environ, **env})  # ends a script that hangs; a busy machine needed over 30 seconds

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
                for line in re.findall(r"(?m)^.*=\$\(.*\| *grep .*$", path.read_text(encoding="utf-8")):
                    self.assertIn("|| true", line, path)

    def test_a_cached_check_is_about_the_content_and_decides_nothing(self):
        """The cache was keyed on the path and answered "allow": any later content for that path went through without a question."""
        guide = (HOOKS / "references/advanced.md").read_text(encoding="utf-8")
        (self.tmp / "hook.sh").write_text(re.search(r"(?s)### Caching.*?```bash\n(.*?)```", guide)[1])
        (self.tmp / "validate.sh").write_text('echo run >> "$CLAUDE_PLUGIN_DATA/runs"\n! grep -q secret\n')
        said = lambda content, raw=None: self.run_script(self.tmp / "hook.sh", given=raw if raw is not None else json.dumps({"tool_input": {"file_path": "a.txt", "content": content}}), CLAUDE_PLUGIN_DATA=str(self.tmp))  # noqa: E731
        codes = [(r.returncode, r.stdout) for r in map(said, ("fine", "fine", "secret", "secret", "other"))]
        self.assertEqual(codes, [(0, ""), (0, ""), (2, ""), (2, ""), (0, "")])
        self.assertEqual((self.tmp / "runs").read_text(encoding="utf-8").count("run"), 4, "only the second one came from the cache")
        (self.tmp / "validate.sh").write_text("! grep -q -e secret -e fine\n")
        self.assertEqual([said(text).returncode for text in ("fine", "other")], [2, 0], "a stricter check asks again")
        for broken in ("no json", "{}", ""):
            self.assertEqual(said("", broken).returncode, 2, "an input that cannot be read must not pass as checked")
        self.assertNotRegex(guide, r"VALUES \([^)]*\$input", "hook input inside SQL text")


if __name__ == "__main__":
    unittest.main()
