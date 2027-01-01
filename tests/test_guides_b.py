"""The bundled authoring guides for agents, skills and plugin layout say what is true: forged plugins copy them."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

from helper import ROOT

# isort: split
from forgekit import validate
from forgekit.core import frontmatter

AGENTS = [ROOT / "agents" / f"{n}.md" for n in ("agent-creator", "plugin-validator", "skill-reviewer")]
SKILLS = [ROOT / "skills" / n for n in ("agent-development", "skill-development", "plugin-structure")]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class AgentTemplate(unittest.TestCase):
    def test_the_template_is_strict_yaml_with_a_prose_description(self):
        """Unquoted text with 'user:' lines is no YAML, and the agent then loads without its tool limit (TRDD-LUATYOWB)."""
        block = textwrap.dedent(re.search(r"(?ms)^ *```markdown\n(.*?)^ *```$", read("agents/agent-creator.md"))[1])
        value = re.search(r"(?m)^description: (.*)$", block)[1]
        self.assertRegex(value, r'^"Use this agent when [^"]*"$')
        self.assertNotIn("<example>", value)
        self.assertEqual(validate.loose_yaml(block), [])
        self.assertIn("## When to invoke", block)


class OneDescriptionRule(unittest.TestCase):
    def test_no_bundled_agent_carries_an_example_in_its_description(self):
        for path in AGENTS:
            self.assertNotIn("<example>", frontmatter(path.read_text(encoding="utf-8"))[0]["description"], path)

    def test_no_guide_asks_for_examples_in_a_description(self):
        """The guides asked for flat prose in one place and for <example> blocks in another (TRDD-CRLBX6TB)."""
        for path in [*AGENTS, *ROOT.glob("skills/agent-development/**/*.md")]:
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)description[^\n]{0,30}(with|includes|has)\b[^\n]{0,40}(examples|<example>)|conditions and examples|characters with 2-4 examples", path)


class QuotedDescription(unittest.TestCase):
    def test_a_filled_in_agent_template_stays_yaml(self):
        """The templates showed the description unquoted, so a scenario with ": " in it broke the frontmatter (TRDD-LUATYOWB, TRDD-CRLBX6TB)."""
        values = [v for path in ROOT.glob("skills/agent-development/**/*.md") for v in re.findall(r"(?m)^description: (.*)$", frontmatter(path.read_text(encoding="utf-8"))[1])]
        for name in ("SKILL.md", "examples/standard-plugin.md"):
            values += re.findall(r"(?m)^name: (?:code-reviewer|test-generator)\ndescription: (.*)$", read("skills/plugin-structure/" + name))
        self.assertGreater(len(values), 10)
        for value in values:
            filled = re.sub(r"\[[^\]]*\]", "a new PR: review it", value)
            self.assertEqual(validate.loose_yaml(f"---\ndescription: {filled}\n---"), [], value)
            self.assertRegex(value, r'^"[^"]*"$')
        for name in ("SKILL.md", "references/triggering-examples.md"):
            self.assertIn("no double quote inside it", read("skills/agent-development/" + name), name)


class NoLengthToReach(unittest.TestCase):
    def test_no_guide_sets_a_length_to_reach(self):
        """A minimum or a "best" size asks for padding, and every token of a guide is paid on each load (TRDD-YU20NGCN)."""
        files = [*AGENTS, *(p for skill in SKILLS for p in skill.rglob("*.md"))]
        for path in files:
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(?i)\b\d{2,}[\d,]*\+?k? words|\dk words|total words|word count\]|\b\d{2,}[\d,]*-\d[\d,]* characters|under \d+,\d{3} characters|>20 chars", path)
            if path in AGENTS or path.name == "SKILL.md":
                self.assertNotRegex(text, r"(?i)comprehensive (system prompt|instructions)|is comprehensive|\*\*Architect Comprehensive", path)


class StaleSkillCreator(unittest.TestCase):
    def test_the_old_copy_is_gone_and_the_skill_points_to_its_own_reference(self):
        """The copy of the original text called every field required and most of it repeated SKILL.md (TRDD-3I67UFTC)."""
        self.assertEqual([p for p in ROOT.glob("skills/**/*.md") if p.name == "skill-creator-original.md" or "skill-creator-original" in p.read_text(encoding="utf-8")], [])
        outside = re.sub(r"(?ms)^\s*(`{3,}).*?^\s*\1`*\s*$", "", read("skills/skill-development/SKILL.md"))
        self.assertIn("references/mistakes-and-layouts.md", outside)


class SkillReviewer(unittest.TestCase):
    def test_it_accepts_the_description_form_of_forged_skills(self):
        """The reviewer runs on forged skills and asked to rewrite the form that forge-draft demands (TRDD-0RFWWBXK)."""
        text = read("agents/skill-reviewer.md")
        self.assertIn("`Use for`", text)
        self.assertNotRegex(text, r"\*\*Third Person\*\*|must be imperative")


class RealTools(unittest.TestCase):
    def test_no_guide_calls_a_tool_like_a_function(self):
        """An example called `await tools.github_actions_trigger_workflow({...})`, which nothing can run (TRDD-GPV91G75)."""
        for path in sorted((ROOT / "skills").rglob("*.md")):
            with self.subTest(path.relative_to(ROOT)):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"\btools\.\w+\(")


class NoVersionInSkills(unittest.TestCase):
    def test_no_skill_or_skill_template_of_these_guides_has_a_version_field(self):
        """`version` is no skill field: Claude Code ignores it, and an upload to claude.ai refuses it (TRDD-AUT3TQ0O)."""
        for skill in SKILLS:
            for path in skill.rglob("*.md"):
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?m)^[ \t]*version:|Update version in SKILL", path)


class PluginValidator(unittest.TestCase):
    def test_a_version_that_is_not_semver_is_only_a_warning(self):
        """Claude Code takes any string, and the manifest reference says so (TRDD-NGDNGMDW)."""
        line = re.search(r"(?m)^ *- `version`:.*$", read("agents/plugin-validator.md"))[0]
        self.assertIn("warn only", line)


class ConnectedAgents(unittest.TestCase):
    def test_the_validator_runs_the_validator_of_this_plugin(self):
        """Without the step it could not find the checks it was told to use (TRDD-8NBVK6ZT)."""
        text = read("agents/plugin-validator.md")
        self.assertIn('"${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge"', text)
        self.assertIn("expert-forge validate <path> --strict", text)
        self.assertIn("Bash", frontmatter(text)[0]["tools"])

    def test_the_agent_guide_starts_the_agent_creator(self):
        """Nothing named the agent, so no guide led to it (TRDD-8NBVK6ZT)."""
        self.assertIn("`agent-creator` agent", read("skills/agent-development/SKILL.md"))


class NoRedundantFiles(unittest.TestCase):
    def test_the_copies_are_gone_and_nothing_names_them(self):
        """Two files repeated the agent-creator agent, and a README repeated its own skill (TRDD-YJGRWWLG)."""
        gone = ("skills/agent-development/references/agent-creation-system-prompt.md", "skills/agent-development/examples/agent-creation-prompt.md", "skills/plugin-structure/README.md", "skills/plugin-structure/examples/minimal-plugin.md",
                "skills/hook-development/references/migration.md", "skills/hook-development/scripts/README.md", "skills/command-development/README.md", "skills/command-development/examples/plugin-commands.md",
                *(f"skills/command-development/references/{name}.md" for name in ("documentation-patterns", "marketplace-considerations", "testing-strategies")))
        self.assertEqual([name for name in gone if (ROOT / name).exists()], [])
        for path in ROOT.glob("skills/**/*.md"):
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"agent-creation-(system-)?prompt|documentation-patterns\.md|marketplace-considerations|testing-strategies\.md|plugin-commands\.md|minimal-plugin\.md", path)

    def test_every_link_of_a_guide_leads_to_a_file(self):
        """A guide that names a missing file costs a failed read, and its reader looks no further (TRDD-YJGRWWLG)."""
        seen = 0
        for path in ROOT.glob("skills/**/*.md"):
            for target in re.findall(r"\]\((?!https?:|#)([^)#\s]+)", re.sub(r"(?ms)^[ \t]*(```+).*?^[ \t]*\1[ \t]*$", "", path.read_text(encoding="utf-8"))):
                seen += 1
                self.assertTrue((path.parent / target).exists(), f"{path}: {target}")
        self.assertGreaterEqual(seen, 25)

    def test_a_sample_of_what_the_removed_files_alone_said_stands_in_the_guides(self):
        for name, facts in (("command-development/SKILL.md", (r"No shell reads the body", r"command -v", r"permission check failed", r"no argument, one, too many")),
                            ("command-development/references/plugin-features-reference.md", (r"Injected commands all run", r"CLAUDE_PLUGIN_DATA", r"--plugin-dir", r"fit it to the letter")),
                            ("command-development/references/advanced-workflows.md", (r"stays as literal text", r"only after its step has succeeded")),
                            ("hook-development/SKILL.md", (r"misses `rm -fr`", r"--create-sample", r"neither can spare the other"))):
            for fact in facts:
                with self.subTest(name, fact=fact):
                    self.assertRegex(read("skills/" + name), fact)

    def test_no_example_question_breaks_the_limits_of_the_tool(self):
        """The guide allowed 2 to 4 options and showed questions with five and six (TRDD-YJGRWWLG)."""
        text = read("skills/command-development/references/interactive-commands.md")
        lists = re.findall(r'header "([^"]+)"[^\n]*(?:\noptions:)?\n((?: *- [^\n]+\n)+)', text)
        self.assertEqual(len(lists), 4, lists)
        for header, options in lists:
            self.assertLessEqual(len(header), 12, header)
            self.assertIn(options.count("- "), (2, 3, 4), header)

    def test_the_layout_examples_hold_no_invented_tools_or_general_advice(self):
        layout = "skills/plugin-structure/"
        self.assertNotRegex(read(layout + "examples/advanced-plugin.md"), r"\btools\.\w+\(|## Kubernetes|## Scaling Considerations")
        self.assertNotIn("# Comprehensive Style Guide", read(layout + "examples/standard-plugin.md"))
        self.assertNotIn("## Best Practices", read(layout + "references/component-patterns.md") + read(layout + "references/manifest-reference.md"))


SHELL = r"(?:Bash\(|[`&|;(] *|\b(?:bash|sh|node|python3?|source|test -\w|ls|cat|mkdir -p) )(?:\$\{CLAUDE_PLUGIN_(?:ROOT|DATA)\}|<PLUGIN_(?:ROOT|DATA)>)/"


class ShellExamples(unittest.TestCase):
    """Forged plugins copy these commands."""

    def test_the_path_of_the_plugin_stands_in_quotes(self):
        """Unquoted it breaks where the home folder holds a space, and the guide itself asked for quotes (TRDD-YJGRWWLG)."""
        for text, bad in (("`node ${CLAUDE_PLUGIN_ROOT}/a.js`", True), ("Bash(${CLAUDE_PLUGIN_ROOT}/a.sh:*)", True), ("`<PLUGIN_ROOT>/a.sh`", True), ("test -f ${CLAUDE_PLUGIN_ROOT}/a", True),
                          ('`node "${CLAUDE_PLUGIN_ROOT}/a.js"`', False), ('Bash("${CLAUDE_PLUGIN_ROOT}/a.sh" *)', False), ("@${CLAUDE_PLUGIN_ROOT}/a.md", False), ("`@${CLAUDE_PLUGIN_ROOT}/a.md`", False)):
            self.assertEqual(bool(re.search(SHELL, text)), bad, text)
        for path in [*ROOT.glob("skills/**/*.md"), *ROOT.glob("commands/*.md"), *ROOT.glob("agents/*.md")]:
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                self.assertIsNone(re.search(SHELL, line), f"{path}:{n}: {line}")

    def test_no_injected_script_hides_its_failure(self):
        """With `|| true` a script that fails without a message looks like a success (TRDD-YJGRWWLG)."""
        for path in ROOT.glob("skills/**/*.md"):
            for run in re.findall(r"(?:!|BANG)`([^`\n]+)`", path.read_text(encoding="utf-8")):
                self.assertNotRegex(run, r"\.(sh|js|py)\"? *\|\| *(true|:)", path)

    @unittest.skipUnless(os.name != "nt" and all(map(shutil.which, ("bash", "jq", "git"))), "needs no Windows, bash, jq and git")
    def test_the_stop_hook_of_the_standard_example_sees_every_changed_file(self):
        """It looked at staged files only and then reported that the validation had passed (TRDD-YJGRWWLG)."""
        script = re.search(r"(?ms)^### hooks/scripts/validate-commit\.sh\n.*?^```bash\n(.*?)^```", read("skills/plugin-structure/examples/standard-plugin.md"))[1]
        with tempfile.TemporaryDirectory() as folder:
            home, tools = Path(folder) / "project", Path(folder) / "tools"
            home.mkdir()
            tools.mkdir()
            (tools / "hook.sh").write_text(script)
            (tools / "npx").write_text('#!/bin/sh\necho "finding in $3"\nexit 1\n')
            (tools / "npx").chmod(0o755)

            def git(*args):
                subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@example.org", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args], cwd=home, check=True, capture_output=True)

            def stop(active=False, at=home):
                return subprocess.run(["bash", str(tools / "hook.sh")], cwd=at, input=json.dumps({"stop_hook_active": active}), capture_output=True, text=True, timeout=120, env={**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"})
            git("init", "-q")
            (home / "my file.js").write_text("a\n")
            git("add", "my file.js")
            self.assertIn("finding in my file.js", stop().stderr, "a repository without a commit")
            git("commit", "-q", "-m", "x")
            self.assertEqual(stop().returncode, 0)
            (home / "my file.js").write_text("b\n")
            (home / "new.ts").write_text("c\n")
            (home / "caf\u00e9.js").write_text("d\n")
            (home / "sub").mkdir()
            for at in (home, home / "sub"):
                r = stop(at=at)
                self.assertEqual((r.returncode, *(f"finding in {name}" in r.stderr for name in ("my file.js", "new.ts", "caf"))), (2, True, True, True), r)
            self.assertEqual(stop(active=True).returncode, 0, "or Claude could never stop")


class EveryFileIsNamed(unittest.TestCase):
    def test_each_kept_file_is_named_and_each_skill_keeps_the_size_rule(self):
        """A file that its SKILL.md does not name is hardly ever read (TRDD-2EQBB34Q)."""
        for skill in SKILLS:
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            body = frontmatter(text)[1]
            self.assertLess(len(text.splitlines()), validate.MAX_LINES, skill)
            for path in [p for sub in ("references", "examples", "scripts", "assets") for p in skill.glob(f"{sub}/*")]:
                self.assertIn(path.name, body, skill)


class FitsACompaction(unittest.TestCase):
    def test_no_skill_is_longer_than_what_claude_keeps(self):
        """After a compaction only the first 5,000 tokens of a skill are left. By estimate two guides were longer (TRDD-YJGRWWLG)."""
        for path in ROOT.glob("skills/*/SKILL.md"):
            self.assertLess(len(frontmatter(path.read_text(encoding="utf-8"))[1]) / 3.1, 5000, path)  # an estimate: another validator gave 5,151 tokens to a body of 16,244 characters


class Notice(unittest.TestCase):
    def test_the_file_list_of_the_notice_fits_these_guides(self):
        """The licence asks to say which files were changed, and two sentences said less than was done (TRDD-SBF85U0K)."""
        notice = read("third_party/plugin-dev/NOTICE")
        self.assertNotIn("otherwise unchanged", notice)
        listed, kind = {}, None
        for line in notice.partition("\nFILES")[2].splitlines():
            if m := re.match(r"  (Removed|Added|Unchanged|Modified):", line):
                kind = m[1]
            elif line.startswith("    "):
                head, sep, rest = line.strip().partition(": ")
                listed.setdefault(kind, set()).update([f"{head}/{n}" for n in rest.split(", ")] if sep else head.split(", "))
        mine = {p.relative_to(ROOT).as_posix() for p in [*AGENTS, *(p for skill in SKILLS for p in skill.rglob("*"))] if p.is_file() and not p.name.startswith(".")}
        kept = set().union(*(listed.get(k, set()) for k in ("Added", "Unchanged", "Modified")))
        prefixes = tuple(p.relative_to(ROOT).as_posix() for p in (*AGENTS, *SKILLS))
        self.assertEqual({n for n in kept if n.startswith(prefixes)}, mine)
        self.assertEqual([n for n in listed["Removed"] if (ROOT / n).exists()], [])


if __name__ == "__main__":
    unittest.main()
