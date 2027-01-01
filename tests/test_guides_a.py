"""The guides about hooks, commands, MCP servers and settings say what Claude Code does (TRDD-P2KODFZD and the cards named at each test)."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from helper import ROOT

# isort: split
from forgekit import validate

HOOKS = ROOT / "skills/hook-development"


def bash(script, *args, given="", **env):
    return subprocess.run(["bash", str(script), *args], input=given, capture_output=True, text=True, timeout=120, env={**os.environ, **env})


@unittest.skipUnless(os.name != "nt" and shutil.which("bash") and shutil.which("jq"), "needs no Windows, bash and jq")
class BashGuard(unittest.TestCase):
    def test_the_guard_reads_the_whole_command(self):
        """A command that began like a safe one was passed unread, "sum" counted as "su", and /dev/null as a disk (TRDD-P2KODFZD)."""
        drop = "rm -" + "rf y"  # in two pieces, so that no guard stops this file
        # A harmless name has to end there: /dev/tty is also the start of serial lines and of other terminals
        longer = [(f"echo x > /dev/{name}", 2, False) for name in ("ttyUSB0", "tty.usbserial-1", "ttys003", "null/../sda", "stdout0")]
        ended = [(command, 0, False) for command in ("(make > /dev/null)", "make > /dev/null;ls", "make > /dev/null&", "make > /dev/null|cat", "make > /dev/null\nls")]
        for command, code, asks in (*longer, *ended, ("lss; " + drop, 2, False), ("echo x; " + drop, 2, False), ("echo x > /dev/sda", 2, False), ("cat a > /dev/mem", 2, False), ("echo a > /dev/null > /dev/sda", 2, False), ("su;id", 0, True), ("su-exec app", 0, False),
                                    ("sum file", 0, False), ("suite run", 0, False), ("su", 0, True), ("su -", 0, True), ("sudo ls", 0, True),
                                    ("echo x > /dev/null", 0, False), ("make 2> /dev/null", 0, False), ("echo no > /dev/stderr", 0, False), ("echo ask > /dev/tty", 0, False), ("ls -l", 0, False)):
            with self.subTest(command):
                r = bash(HOOKS / "examples/validate-bash.sh", given=json.dumps({"tool_input": {"command": command}}))
                self.assertEqual((r.returncode, '"ask"' in r.stdout), (code, asks), r)


@unittest.skipUnless(os.name != "nt" and shutil.which("bash"), "needs no Windows, bash")
class Linter(unittest.TestCase):
    def test_the_linter_leaves_other_languages_alone(self):
        """A Python hook got "does not parse" and shell advice (TRDD-MXHQMACL)."""
        with tempfile.TemporaryDirectory() as folder:
            def lint(name, text):
                script = Path(folder) / name
                script.write_text(text)
                script.chmod(0o755)
                return bash(HOOKS / "scripts/hook-linter.sh", script)
            for name, text in (("a.py", "#!/usr/bin/env python3\nif x:\n    pass\n"), ("b.py", "print('no shebang')\n"), ("c.js", "const a = 1\n"),
                               ("d", "#!/usr/bin/env node\nrun()\n"), ("e", "#!/usr/bin/fish\nend\n")):
                with self.subTest(name):
                    r = lint(name, text)
                    self.assertEqual((r.returncode, "Skipped: not a shell script" in r.stdout, "⚠" in r.stdout, "❌" in r.stdout), (0, True, False, False), r.stdout)
            for name, head in (("f", "#!/usr/bin/env bash"), ("g", "#!/bin/sh"), ("h", "#!/bin/bash -e"), ("i.sh", "#! /usr/bin/env -S zsh")):
                with self.subTest(head):
                    self.assertNotIn("Skipped", lint(name, head + "\nif true; then\n").stdout)


GUIDES = [ROOT / "skills" / name for name in ("hook-development", "command-development", "mcp-integration", "plugin-settings")]


def pages():
    return [path for guide in GUIDES for path in sorted(guide.rglob("*.md"))]


def fenced(path, kind):
    """The fenced blocks of one language, without the indent of a list."""
    return [re.sub(rf"(?m)^{m[1]}", "", m[3]) for m in re.finditer(rf"(?ms)^([ \t]*)(`{{3,}}){kind}[^\n]*\n(.*?)^\1\2`*[ \t]*$", path.read_text(encoding="utf-8"))]


def script_after(path, label):
    return re.search(r"(?ms)^```bash\n(.*?)^```", path.read_text(encoding="utf-8").split(label, 1)[1])[1]


class HookPatterns(unittest.TestCase):
    """TRDD-T0GBLB1S."""

    def test_a_denial_by_a_prompt_hook_does_not_end_the_turn(self):
        """Without continueOnBlock the first "ok: false" on a tool call stops Claude."""
        def hooks(value):
            for key, inner in value.items() if isinstance(value, dict) else ():
                if key in ("PreToolUse", "PostToolUse"):
                    yield from (hook for group in inner for hook in group.get("hooks", []))
                else:
                    yield from hooks(inner)
        seen = 0
        for path in pages():
            for block in fenced(path, "json"):
                try:
                    value = json.loads(block)
                except ValueError:
                    continue
                for hook in hooks(value):
                    if hook.get("type") == "prompt":
                        seen += 1
                        self.assertIs(hook.get("continueOnBlock"), True, f"{path}: {hook}")
        self.assertGreater(seen, 7)

    def test_no_text_says_that_one_matching_hook_can_spare_another(self):
        for path in HOOKS.rglob("*.md"):
            self.assertIsNone(re.search(r"quickly approves obviously safe|followed by intelligent analysis|multi-stage validation", path.read_text(encoding="utf-8")), path)

    @unittest.skipUnless(os.name != "nt" and shutil.which("bash") and shutil.which("jq"), "needs no Windows, bash and jq")
    def test_the_stop_hook_of_the_guide_blocks_only_once(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "stop.sh"
            script.write_text(script_after(HOOKS / "references/advanced.md", "**Stop - Verify based on tracking:**"))
            for active, code in ((False, 2), (True, 0)):
                r = bash(script, given=json.dumps({"session_id": "no-such-" + Path(folder).name, "stop_hook_active": active}))
                self.assertEqual(r.returncode, code, r)

    @unittest.skipUnless(os.name != "nt" and shutil.which("bash") and shutil.which("jq"), "needs no Windows, bash and jq")
    def test_what_the_linter_of_the_guide_finds_reaches_claude(self):
        """Output of a PostToolUse hook that exits 0 goes to the debug log only."""
        with tempfile.TemporaryDirectory() as folder:
            script, npx = Path(folder) / "check.sh", Path(folder) / "npx"
            script.write_text(script_after(HOOKS / "references/patterns.md", "**Example script (check-quality.sh):**"))
            for found, code in ((1, 2), (0, 0)):
                npx.write_text(f"#!/bin/sh\necho 'a.js: finding'\nexit {found}\n")
                npx.chmod(0o755)
                r = bash(script, given=json.dumps({"tool_input": {"file_path": "a.js"}}), PATH=folder + os.pathsep + os.environ["PATH"])
                self.assertEqual((r.returncode, "finding" in r.stderr), (code, True), r)
                r = bash(script, given=json.dumps({"tool_input": {"file_path": "a.py"}}), PATH=folder + os.pathsep + os.environ["PATH"])
                self.assertEqual(r.returncode, 0, r)


@unittest.skipUnless(os.name != "nt" and shutil.which("bash"), "needs no Windows, bash")
class Tmux(unittest.TestCase):
    def test_no_value_of_a_settings_file_is_typed_unchecked(self):
        """Whatever stood in the file was typed into another session, followed by Enter (TRDD-X19M9543)."""
        settings = ROOT / "skills/plugin-settings"
        hook = script_after(settings / "references/real-world-examples.md", "**Implementation:**")
        short = 'FRONTMATTER=$(cat "$CLAUDE_PROJECT_DIR/.claude/multi-agent-swarm.local.md")\n' + next(b for b in fenced(settings / "SKILL.md", "bash") if "send-keys" in b)
        # (agent, session, task, the name that gets typed or None). Quotes, a comment, a slash and an accent are everyday YAML and names
        cases = (("auth-agent", "team-leader", "3.5", "auth-agent"), ('"auth-agent"', '"team-leader"', '"3.5"', "auth-agent"), ("'auth-agent'", "'team-leader'", "'3.5'", "auth-agent"),
                 ("auth-agent # first", "team-leader # lead", "3.5 # first", "auth-agent"), ('"auth-agent" # first', "team-leader", "3.5", "auth-agent"),
                 ("feature/auth", "team-leader", "3.5", "feature/auth"), ("auth-agént", "team-leader", "3.5", "auth-agént"),
                 ("$(id)", "team-leader", "3.5", None), ("a; id", "team-leader", "3.5", None), ('"a; id"', "team-leader", "3.5", None), ("a`id`", "team-leader", "3.5", None),
                 ("auth-agent\nagent_name: second", "team-leader", "3.5", None), ("auth-agent", "a:1.0", "3.5", None), ("auth-agent", "$(id)", "3.5", None))
        with tempfile.TemporaryDirectory() as folder:
            home, log = Path(folder), Path(folder) / "log"
            (home / "tmux").write_text('#!/bin/sh\nprintf "%s|" "$@" >> "$LOG"\necho >> "$LOG"\n')
            (home / "tmux").chmod(0o755)
            (home / ".claude").mkdir()
            for text, script in (("hook", hook), ("skill", short)):
                (home / "hook.sh").write_text(script)
                for agent, session, task, name in cases:
                    with self.subTest(text, agent=agent, session=session, task=task):
                        log.write_text("")
                        (home / ".claude/multi-agent-swarm.local.md").write_text(f"---\nagent_name: {agent}\ntask_number: {task}\npr_number: 12\ncoordinator_session: {session}\nenabled: true\n---\n", encoding="utf-8")
                        r = bash(home / "hook.sh", CLAUDE_PROJECT_DIR=folder, LOG=str(log), PATH=folder + os.pathsep + os.environ["PATH"], LC_ALL="C.UTF-8")
                        sent = [line for line in log.read_text(encoding="utf-8").splitlines() if line.startswith("send-keys|")]
                        self.assertEqual((r.returncode, bool(sent)), (0, name is not None), r)
                        if name is None:
                            # Exit 0 keeps stderr in the debug log, so the user is told with systemMessage
                            self.assertIn("no notification sent", json.loads(r.stdout)["systemMessage"])
                        else:
                            self.assertIn("|team-leader|-l|", sent[0])
                            self.assertIn(f"Agent {name} ", sent[0])
                        for line in sent:
                            self.assertTrue(line.endswith("|Enter|") or "|-l|" in line, line)
                            self.assertFalse("|-l|" in line and line.endswith("|Enter|"), line)


class Commands(unittest.TestCase):
    def test_no_distributed_command_carries_a_script_that_never_runs(self):
        """Shell lines in the body of a command are text to the model, and a command that "monitors processes" starts none (TRDD-KB4IDBSS)."""
        for path in (ROOT / "skills/command-development").rglob("*.md"):
            name = path.name
            for block in fenced(path, "markdown"):
                self.assertEqual(re.findall(r"(?m)^\s*(?:if \[.*|if command .*|elif .*|fi|for \w+ in .*|case .* in|esac|done|[A-Z_]+=.*|.*\$\(.*|echo .*|rm .*)$", block), [], name)
                # A result or a saved file that no step of the command produces is reported as fact by the model
                self.assertEqual(re.findall(r"(?m)^(?:- [\w ]+: PASS|(?:Running validation|Updating state to|Written to|Reading deployment state|Creating workflow state).*)$", block), [], name)
            self.assertNotIn("monitor all processes", path.read_text(encoding="utf-8"))

    def test_the_guide_gives_both_rules_of_a_failing_command(self):
        """An unapproved command ends the invocation too, and a search that finds nothing does not (TRDD-HG0ZV8PL)."""
        section = (ROOT / "skills/command-development/SKILL.md").read_text(encoding="utf-8").split("## Bash Execution in Commands")[1].split("\n## ")[0]
        self.assertRegex(section, r"not already allow.{0,60}aborts")
        self.assertRegex(section, r"except exit 1 .{0,60}`grep`.{0,80}`git diff`")

    def test_the_guide_names_the_declaration_that_the_validator_asks_for(self):
        """Ten of its own examples were refused, and nothing said why before the check did (TRDD-YJGRWWLG)."""
        named = re.search(r"unless its frontmatter says `([\w-]+): (\w+)`", (ROOT / "skills/command-development/SKILL.md").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as folder:
            command, manifest = Path(folder) / "commands/status.md", Path(folder) / ".claude-plugin/plugin.json"
            for path in (command, manifest):
                path.parent.mkdir()
            manifest.write_text('{"name": "status"}')
            for line, refused in (("", True), (f"{named[1]}: {named[2]}\n", False)):
                command.write_text(f"---\ndescription: Say what changed\n{line}---\n\nStatus: !`git status --short`\n")
                said = validate.validate(folder, strict=False, run_official=False)[0].split("\n")
                self.assertEqual(any(row.startswith("ERROR") and "runs a shell command when loaded" in row for row in said), refused, said)

    def test_no_guide_uses_a_condition_syntax_that_does_not_exist(self):
        """$IF(...) reaches the model as text, with the argument pasted into both branches (TRDD-DO3GN2EU)."""
        for path in pages():
            self.assertNotIn("$IF(", path.read_text(encoding="utf-8"), path)


class Mcp(unittest.TestCase):
    def test_the_github_server_has_the_documented_address(self):
        """The examples named an SSE address that the documentation does not (TRDD-FY3FVSUG)."""
        guide = ROOT / "skills/mcp-integration"
        for path in guide.rglob("*"):
            if path.is_file():
                self.assertNotIn("mcp.github.com", path.read_text(encoding="utf-8"), path)
        server = json.loads((guide / "examples/http-server.json").read_text(encoding="utf-8"))["mcpServers"]["github"]
        self.assertEqual((server["type"], server["url"], "Authorization" in server["headers"]), ("http", "https://api.githubcopilot.com/mcp/", True))


class Features(unittest.TestCase):
    def test_each_guide_names_the_features_that_a_forger_needs(self):
        """TRDD-JSH99K8G."""
        for name, facts in (("hook-development/SKILL.md", (r"`args`", r"`statusMessage`", r"`once\b", r"`asyncRewake\b", r"`shell`", r"8 times in a row", r"CLAUDE_CODE_STOP_HOOK_BLOCK_CAP")),
                            ("command-development/SKILL.md", (r"<SKILL_DIR>", r"\{CLAUDE_SKILL_DIR\}", r"5,000 tokens", r"25,000", r"claude plugin eval")),
                            ("command-development/references/interactive-commands.md", (r"subagent has no `AskUserQuestion`",)),
                            ("mcp-integration/SKILL.md", (r"`url` and no `type`", r"`timeout`.{0,80}milliseconds", r"becomes `_`")),
                            ("mcp-integration/references/server-types.md", (r"`timeout`.{0,80}milliseconds",))):
            text = (ROOT / "skills" / name).read_text(encoding="utf-8")
            for fact in facts:
                with self.subTest(name, fact=fact):
                    self.assertIsNotNone(re.search(fact, text))
        self.assertNotIn("${CLAUDE_SKILL_DIR}", (ROOT / "skills/command-development/SKILL.md").read_text(encoding="utf-8"), "Claude Code would fill in a folder of this machine")


@unittest.skipUnless(os.name != "nt" and shutil.which("bash") and shutil.which("awk"), "needs no Windows, bash and awk")
class Frontmatter(unittest.TestCase):
    """TRDD-LYH4WT1W."""

    HEAD, BODY = "enabled: true\n", "intro\n---\nsecret: from-body\n---\ntail\n"

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "s.md"
        self.file.write_text(f"---\n{self.HEAD}---\n{self.BODY}")

    def test_a_marker_in_the_body_starts_no_second_frontmatter(self):
        scripts = ROOT / "skills/plugin-settings/scripts"
        r = bash(scripts / "parse-frontmatter.sh", self.file, "secret")
        self.assertEqual((r.returncode, r.stdout), (1, ""), r)
        self.assertEqual(bash(scripts / "parse-frontmatter.sh", self.file).stdout, self.HEAD)
        r = bash(scripts / "validate-settings.sh", self.file)
        self.assertEqual((r.returncode, "- enabled" in r.stdout, "- secret" in r.stdout, "body present (5 lines)" in r.stdout), (0, True, False, True), r.stdout)

    def test_every_command_of_the_guides_cuts_at_the_second_marker(self):
        seen = 0
        for path in sorted((ROOT / "skills").glob("*/**/*")):
            if path.suffix not in (".md", ".sh") or path.relative_to(ROOT / "skills").parts[0] not in {guide.name for guide in GUIDES}:
                continue
            text = path.read_text(encoding="utf-8").split("# BAD: the range")[0]
            self.assertNotIn(r"sed -n '/^---$/,/^---$/", text, path)
            for program in re.findall(r"awk '([^'\n]*\^---\$[^'\n]*)'", path.read_text(encoding="utf-8")):
                seen += 1
                out = subprocess.run(["awk", program, str(self.file)], capture_output=True, text=True, timeout=30).stdout
                self.assertIn(out, (self.HEAD, self.BODY), f"{path}: {program}")
        self.assertGreater(seen, 15)


if __name__ == "__main__":
    unittest.main()
