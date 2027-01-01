"""Checks for defects that load without an error but break the plugin. The official validator covers the schema."""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

from .convert import endings, text_of
from .core import NAME, as_list, frontmatter, plugin_name, tokens
from .draft import TODO
from .gate import find_secrets
from .sources import told

# Platform facts, read in the Claude Code documentation on FACTS_READ, each under the name of its page (https://code.claude.com/docs/en/<page>.md).
# `python3 -B -m forgekit.validate FOLDER`, run in scripts/ on the saved pages, names what a page says differently. Update this block and the date together.
FACTS_READ = "2026-12-25"
STALE_AFTER = 90  # days
# sub-agents
COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
ALIASES = {"sonnet", "opus", "haiku", "fable"}
MODELS = re.compile(rf"^(inherit|{'|'.join(sorted(ALIASES))}|claude-[\w.-]+)(\[1m\])?$")
IGNORED_IN_PLUGIN_AGENTS = {"hooks", "mcpServers", "permissionMode", "initialPrompt"}
# hooks
EVENTS = set("""SessionStart Setup UserPromptSubmit UserPromptExpansion PreSkillShellCommand PreToolUse PermissionRequest PermissionDenied PostToolUse
PostToolUseFailure PostToolBatch Notification MessageDisplay SubagentStart SubagentStop TaskCreated TaskCompleted Stop StopFailure Interrupt
TeammateIdle InstructionsLoaded ConfigChange CwdChanged DirectoryAdded FileChanged WorktreeCreate WorktreeRemove PreCompact PostCompact
PreModelSwitch PostModelSwitch Elicitation ElicitationResult SessionEnd""".split())
HOOK_TYPES = {"command": ("command",), "http": ("url",), "mcp_tool": ("server", "tool"), "prompt": ("prompt",), "agent": ("prompt",)}  # each with the fields it needs
PROMPT_EVENTS = set("""PermissionDenied PermissionRequest PostToolBatch PostToolUse PostToolUseFailure PreToolUse Stop SubagentStop TaskCompleted TaskCreated
TeammateIdle UserPromptExpansion UserPromptSubmit""".split())  # events that take prompt hooks; all but PermissionRequest take agent hooks too
# skills
LISTING_CAP = 1536   # characters of description + when_to_use shown to the model
MAX_LINES = 500      # recommended ceiling for SKILL.md
INLINE_SHELL = re.compile(r"(?m)(?:^|(?<=\s))!`[^`\n]+`|^[ \t]*```!")
EVERY_COMMAND = re.compile(r"^Bash(\(\s*\*?\s*\))?$|^Bash\((?:bash|sh|zsh|node|bun|deno|python3?|ruby|perl|npx|uvx|env|eval|xargs|sudo)(?::\*|\s+\*)?\)$")  # an interpreter runs any code: node -e
# A value that a strict YAML reader takes whole: in quotes, one list or map, a block, or plain text without the signs that end it.
SOUND_YAML = re.compile(r"""(?:"(?:[^"\\]|\\(?:[0abtnvfre "/\\N_LP]|x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}))*"|'(?:[^']|'')*'|\[(?:[^\[\]{}"'#]|"[^"]*"|'[^']*'|\[[^\[\]]*\])*\]|\{(?:[^\[\]{}"'#]|"[^"]*"|'[^']*')*\}|[|>][+-]?)(?:\s+\#.*)?$
    |(?:[^\s,\[\]{}#&*!|>'"%@`?:-]|[?:-](?=\S))(?:(?!:(?:\s|$)|\s\#).)*$""", re.X)
SHOWN = 200          # characters of a command that a scan prints
JUNK = {".DS_Store", "__pycache__", "node_modules", "Thumbs.db", ".git"}
MARK = re.compile(r"[ \t]*(`{3,}(?=[^`]*$)|~{3,})(.*)")  # with a backtick behind it, the row is code inside a line
SERVICE_HOMES = "ec2-user|git|jovyan|linuxbrew|mysql|node|postgres|redis|runner|ubuntu|vagrant|vscode|www-data"  # accounts of a service or an image, no person
GRANTS = re.compile(r"\b(?:Bash|PowerShell|Monitor)\b(?:\([^)]*\))?")  # a list of allowed tools may be written with commas, spaces or lines
PROGRAMS = set(".sh .bash .zsh .py .js .mjs .cjs .ts .rb .pl .ps1 .psm1 .bat .cmd .exe .dll .so .dylib .jar .wasm .mcpb .dxt".split())


def drift(folder):
    """What the saved pages of the documentation say differently from the facts above. A list that a page no longer shows the same way differs too."""
    hooks, agents, skills = ((Path(folder) / f"{name}.md").read_text(encoding="utf-8") for name in ("hooks", "sub-agents", "skills"))

    def part(pattern, text):
        found = re.search(pattern, text)
        return found[1] if found else ""

    ticks = lambda text: set(re.findall(r"`([\w-]+)`", text))  # noqa: E731
    table = part(r"(?m)^\| Event \| When it fires \|\n\|.*\n((?:\|.*\n)+)", hooks)
    required = {}
    for kinds, title in ((("command",), "Command"), (("http",), "HTTP"), (("mcp_tool",), "MCP tool"), (("prompt", "agent"), "Prompt and agent")):
        fields = re.findall(r"(?m)^\| `(\w+)` +\| yes +\|", part(rf"(?ms)^#### {title} hook fields$(.*?)^##", hooks))
        required.update({kind: fields for kind in kinds})
    facts = (
        ("events", "hooks", set(re.findall(r"(?m)^\| `(\w+)`", table)), EVENTS),
        ("hook types", "hooks", set(re.findall(r'(?m)^\* \*\*\[[^\]]*\]\([^)]*\)\*\* \(`type: "(\w+)"`\)', hooks)), set(HOOK_TYPES)),
        ("fields a hook needs", "hooks", {f"{kind}.{f}" for kind, fields in required.items() for f in fields}, {f"{kind}.{f}" for kind, fields in HOOK_TYPES.items() for f in fields}),
        ("events of prompt hooks", "hooks", ticks(part(r"(?m)^Events that support all five hook types.*\n\n((?:\* .*\n)+)", hooks)) | set(re.findall(r"(?m)^`(\w+)` supports .*and `prompt` hooks", hooks)), PROMPT_EVENTS),
        ("colors", "sub-agents", ticks(part(r"(?m)^\| `color` .*Accepts (.*)", agents)), COLORS),
        ("model aliases", "sub-agents", ticks(part(r"(?m)^\* \*\*Model alias\*\*:(.*)", agents)), ALIASES),
        ("fields ignored in plugin agents", "sub-agents", set(re.findall(r"(?m)^\| `(\w+)` .*Ignored for \[plugin subagents\]", agents)), IGNORED_IN_PLUGIN_AGENTS),
        ("listing cap", "skills", {part(r"truncated at ([\d,]+) characters", skills).replace(",", "")} - {""}, {str(LISTING_CAP)}),
        ("lines of SKILL.md", "skills", {part(r"Keep `SKILL.md` under (\d+) lines", skills)} - {""}, {str(MAX_LINES)}),
    )
    names = lambda found: ", ".join(sorted(found)) or "nothing"  # noqa: E731
    return [f"{what} ({page}.md): only on the page: {names(there - here)}; only here: {names(here - there)}" for what, page, there, here in facts if there != here]


def third_party(root):
    """Paths named under BUNDLED in a NOTICE file. Their style findings are reported as notes, not as warnings."""
    names = set()
    for n in root.glob("third_party/*/NOTICE"):
        names |= set(re.findall(r"\b((?:skills|agents|commands)/[\w.-]+?)(?=[\s,;:]|\.?$)", n.read_text(encoding="utf-8"), re.M))
    return names


def ignored(root):
    """Files and folders of a checkout that git ignores and of which it tracks nothing, or None if git does not say. They never reach a user: the file manager writes some again and again.

    Only git knows every pattern and what is tracked: after a look at .gitignore alone, a plugin could hide a file that it ships.
    The checkout may be a stranger's. Its settings could start a program (core.fsmonitor) or name another folder (core.worktree); neither is let through.
    """
    if not (root / ".git").exists():
        return set()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}  # inside a hook these name another repository
    try:
        r = subprocess.run(["git", "-C", str(root), "-c", "core.fsmonitor=false", "--work-tree", str(root), "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"],
                           capture_output=True, timeout=60, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return {os.fsdecode(name).rstrip("/") for name in r.stdout.split(b"\0") if name} if r.returncode == 0 else None


def shipped(root, aside):
    """Every file and folder of a plugin but `aside`, whose folders are not entered."""
    out = []
    for here, folders, files in os.walk(root):
        keep = {n for n in [*folders, *files] if (Path(here) / n).relative_to(root).as_posix() not in aside}
        folders[:] = [n for n in folders if n in keep]
        out += [Path(here) / n for n in keep]
    return sorted(out)


def started(node):
    """Every command, address, prompt and module that a configuration names."""
    if isinstance(node, dict):
        if isinstance(node.get("command"), str):
            args = node["args"] if isinstance(node.get("args"), list) else []
            yield " ".join([node["command"], *map(str, args)])
        if node.get("type") == "mcp_tool":
            yield f"the tool {node.get('server')}.{node.get('tool')}"
        if node.get("type") in ("prompt", "agent"):
            yield f"a {node['type']} hook: {node.get('prompt')}"
        yield from (node[k] for k in ("url", "headersHelper") if isinstance(node.get(k), str))
        if isinstance(node.get("modules"), list):  # a mod: its hooks are JavaScript
            yield from map(str, node["modules"])
        node = list(node.values())
    if isinstance(node, list):
        for value in node:
            yield from started(value)


def runs_code(root):
    """Each part of a plugin that can run something on the machine of its user. Nothing here can judge them: somebody has to read them."""
    root, out, programs = Path(root).resolve(), [], []

    plain = lambda s: told("".join(c for c in s if c.isprintable()))  # noqa: E731 - names and texts of a stranger reach a terminal and a model, and AUDIT.md

    def say(place, text):
        text = " ".join(str(text).split())
        for _, a, b in sorted(find_secrets(text), key=lambda s: -s[1]):
            text = text[:a] + "(a secret)" + text[b:]
        text, more = plain(text), len(plain(text)) - SHOWN
        out.append(f"{plain(place)}: '{text[:SHOWN]}'" + (f" and {more} characters more: read the file" if more > 0 else ""))

    def inside(path):  # what a link leads to outside is the reader's own, and is not to be quoted
        if path.resolve().is_relative_to(root):
            return True
        out.append(f"{plain(path.relative_to(root).as_posix())}: a link that leads out of the plugin")

    def loaded(path):
        try:
            return json.loads(path.read_text(encoding="utf-8-sig")) if inside(path) else None  # also when only its folder is a link
        except FileNotFoundError:
            return None
        except (OSError, ValueError, RecursionError):
            out.append(f"{path.relative_to(root).as_posix()}: cannot be read, so what it starts is not known")

    def names(node):
        try:
            return list(started(node))
        except RecursionError:
            return ["something nested too deep to be read here"]

    configs = [root / n for n in ("hooks/hooks.json", ".mcp.json", ".lsp.json", "monitors/monitors.json", "settings.json")]
    place = ".claude-plugin/plugin.json"
    manifest = loaded(root / place)
    manifest = manifest if isinstance(manifest, dict) else {}
    for holder in (manifest, manifest.get("experimental")):  # the manifest holds such a configuration itself, or names its file
        for key in ("hooks", "mcpServers", "lspServers", "monitors"):
            value = holder.get(key) if isinstance(holder, dict) else None
            for one in value if isinstance(value, list) else [value]:
                if not isinstance(one, str):
                    for found in names(one):
                        say(place, found)
                elif one.endswith(".json") and "://" not in one and "\0" not in one and (root / one).resolve().is_relative_to(root):
                    configs.append((root / one).resolve())
                else:
                    say(place, one)  # a bundle or an address
    for path in dict.fromkeys(configs):
        for found in names(loaded(path)):
            say(path.relative_to(root).as_posix(), found)

    def markdown(place, grants, text):
        if grants := GRANTS.findall(str(grants)):
            say(f"{place}: approves without asking", ", ".join(grants))
        for found in [m.group(0) for m in INLINE_SHELL.finditer(text) if "```" not in m.group(0)] + fenced(text)[1]:
            say(f"{place}: runs on loading", found)

    commands, loads = manifest.get("commands"), ["commands"]  # where the files lie that Claude Code loads as commands
    for name, spec in commands.items() if isinstance(commands, dict) else ():
        if isinstance(spec, dict):
            markdown(f"{place}: command {name}", spec.get("allowedTools"), str(spec.get("content", "")))
            loads.append(spec.get("source"))
    loads += commands if isinstance(commands, list) else [commands]
    loads = [Path(one).as_posix() for one in loads if isinstance(one, str)]  # without "./" and the last slash
    for path in shipped(root, {".git", *(ignored(root) or ())}):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink() and path.is_dir() and inside(path):  # Claude Code follows it, this walk does not
            out.append(f"{plain(rel)}: a link to another folder of the plugin, whose files are loaded under this name too")
        if not path.is_file() or path.is_symlink() and not inside(path):
            continue
        try:
            with path.open("rb") as fh:
                first = fh.read(2)
            if path.name == "SKILL.md" or path.suffix.lower() == ".md" and any(one == "." or rel == one or rel.startswith(f"{one}/") for one in loads):  # a reference beside them is only read
                text = path.read_text(encoding="utf-8-sig", errors="replace")
                fields, head = frontmatter(text)[0], re.match(r"---\n(.*?)\n---", text.replace("\r\n", "\n"), re.S)
                markdown(rel, fields.get("allowed-tools", ""), text)
                if "hooks" in fields:
                    say(f"{rel}: hooks of its frontmatter", fields["hooks"])
                for key in ("hooks", "allowed-tools"):  # YAML that our reader does not follow, such as a map in braces
                    if head and key not in fields and re.search(rf"""(?m)(?:^[ \t]*|[{{,][ \t]*)["']?{key}["']?[ \t]*:""", head[1]):
                        out.append(f"{plain(rel)}: names '{key}' in a way that is not read here")
        except OSError:
            out.append(f"{rel}: cannot be read")
            continue
        if first == b"#!" or rel.startswith("bin/") or path.suffix.lower() in PROGRAMS or not path.suffix and first in (b"MZ", b"\x7fE", b"\xcf\xfa", b"\xca\xfe"):
            programs.append(rel)
    if programs:
        more = f" and {len(programs) - 20} more" if len(programs) > 20 else ""
        say(f"{len(programs)} files that are programs or scripts", ", ".join(programs[:20]) + more)
    return list(dict.fromkeys(out))  # two events that start the same command are one thing to read


class Report:
    def __init__(self, root, own):
        """`own`: this is the forger. Of any other plugin a NOTICE file is a claim, and it could hide what is wrong there."""
        self.root, self.errors, self.warnings, self.notes = root, [], [], []
        self.foreign = third_party(root) if own else set()

    def rel(self, path):
        return Path(path).relative_to(self.root).as_posix()

    def error(self, path, text):
        self.errors.append(f"{self.rel(path)}: {text}")

    def warn(self, path, text):
        rel = self.rel(path)
        foreign = any(rel == f or rel.startswith(f + "/") for f in self.foreign)
        (self.notes if foreign else self.warnings).append(f"{rel}: {text}")


def official(root):
    """The Claude Code CLI is the authority on schemas. Absence is reported, never counted as a pass."""
    exe = shutil.which("claude")  # with its ending: on Windows it can be a .cmd, which is not found by its bare name
    if not exe:
        return "UNAVAILABLE", "claude, the command of Claude Code, is not on PATH"
    given, root = Path(root).absolute(), Path(root).resolve()  # never "." or "plugins/x", which would be cut out of any word
    try:
        r = subprocess.run([exe, "plugin", "validate", str(root)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", "no answer in 120 s"
    except OSError as e:
        return "NO RESULT", f"claude does not start: {type(e).__name__}"
    said = r.stdout + r.stderr
    for place in sorted({str(root), str(given)}, key=len, reverse=True):  # the audit ships, and where the plugin lies on this machine is private
        said = said.replace(place, root.name)
    wrong = [line.strip() for line in said.splitlines() if re.match(r"\s*(✘|✗|×)", line)]
    return r.returncode, "; ".join(wrong[:5]) or ("valid" if r.returncode == 0 else " ".join(said.split())[-300:])


def fenced(text):
    """(the text without its code blocks, the blocks that run when the text is loaded). One pass over the lines: a pattern searched to the end again from every block that nobody closed.

    A block that is never closed counts as text, so nothing below it goes unread. One that would run is given all the same.
    """
    lines, out, runs, at = text.split("\n"), [], [], 0
    marks = [MARK.match(line) for line in lines]
    closers = {}  # {row of signs: the lines that hold nothing else, the nearest last}: these can close a block that a row of the same signs and no more of them opened
    for n in range(len(lines) - 1, -1, -1):
        if marks[n] and not marks[n][2].strip():
            closers.setdefault(marks[n][1], []).append(n)
    while at < len(lines):
        m, end = marks[at], None
        if m:
            for row, wait in closers.items():
                while wait and wait[-1] <= at:
                    wait.pop()
                if wait and row.startswith(m[1]) and (end is None or wait[-1] < end):
                    end = wait[-1]
            if m[1] == "```" and m[2].startswith("!"):
                runs.append("\n".join(lines[at:(at + 40 if end is None else end + 1)]))
        if end is None:
            out.append(lines[at])
        at = at + 1 if end is None else end + 1
    return "\n".join(out), runs


def outside_code(text):
    """The text without its code blocks and code spans. A span ends at the next row of as many signs; each row is looked at once, so a long row costs nothing."""
    out = []
    for line in fenced(text)[0].split("\n"):
        rows, later, ends, at = [m.span() for m in re.finditer("`+", line)], {}, {}, 0
        for a, b in reversed(rows):
            ends[a], later[b - a] = later.get(b - a), b
        for a, _ in rows:
            if a >= at and ends[a]:
                out.append(line[at:a])
                at = ends[a]
        out += [line[at:], "\n"]
    return "".join(out[:-1])


def names_in(text, word, lone=True):
    """Names written as code right next to the word skill or agent, outside code blocks.

    Without `lone`, a single word before it does not count: "the `walwriter` agent" speaks of a program, not of an agent of this plugin.
    """
    found = re.findall(rf"(?i)\b{word}s?\s+`([a-z0-9][\w:-]*)`|`([a-z0-9][\w:-]*)`\s+{word}\b", fenced(text)[0])
    return {a or b for a, b in found if a or lone or re.search("[-:]", b)}


def loose_yaml(text):
    """Keys of the frontmatter whose value a strict YAML reader refuses or cuts. `claude plugin validate` accepts them silently. A value of several lines is not judged."""
    head = re.match(r"---\n(.*?)\n---", text, re.S)
    rows = re.finditer(r"(?m)^([\w-]+):[ \t]+(\S.*?)[ \t]*$(?!\n[ \t]+\S)", head[1]) if head else []
    return [m[1] for m in rows if not SOUND_YAML.match(m[2])]


def check_common(rep, path, text, fields):
    if re.search(rf"(?m)^{TODO}\b", text) or re.search(rf"\b{TODO}\b", outside_code(text)):  # at the head of a line also in code, elsewhere not where code speaks of it
        rep.error(path, f"{TODO} parts are not written")
    m = INLINE_SHELL.search(text)
    if m:  # only a field of the frontmatter declares it: a phrase in the text could be quoted, or planted
        said = f"runs a shell command when loaded: {m.group(0).strip()[:60]}"
        if fields.get("shell-injection") == "intended":
            rep.warn(path, f"{said} (declared intended; read it)")
        else:
            rep.error(path, f"{said} (escape the example, or declare 'shell-injection: intended' in the frontmatter)")
    named = "".join(f"|{re.escape(n)}\\b" for n in as_list(fields.get("arguments"), spaces=True))
    for run in [m.group(0) for m in INLINE_SHELL.finditer(text)] + fenced(text)[1]:
        if re.search(rf"(?<!\\)\$(?:\d|\{{?ARGUMENTS{named})", run):  # also where the command itself is intended: a quote in the argument ends any quoting
            rep.error(path, f"pastes an argument into a shell command that runs before anybody can look at it: {' '.join(run.split())[:80]}. Let Claude run it with the Bash tool")
            break
    if any(EVERY_COMMAND.match(t) for t in as_list(fields.get("allowed-tools"), spaces=True)):
        rep.warn(path, "allowed-tools approves every shell command in advance, or an interpreter that runs any code; name the command or the script, as in Bash(git status:*)")
    for key in loose_yaml(text):
        rep.warn(path, f"a strict YAML reader refuses or cuts the value of '{key}'; put it in quotes")
    head = re.match(r"---\n(.*?)\n---", text, re.S)  # the raw line: frontmatter() takes the sign away
    if head and re.search(r"(?m)^description:[ \t]*[|>]", head[1]):
        rep.warn(path, "description uses a block scalar; write it on one line")


def check_agents(rep, root, skills, agents):
    for path in agents.values():
        text = path.read_text(encoding="utf-8", errors="replace")
        f, body = frontmatter(text)
        if not f.get("name") or not f.get("description"):
            rep.error(path, "name and description are required")
            continue
        check_common(rep, path, text, f)
        if ":" in f["name"] or len(f["name"]) > 256:
            rep.error(path, "name holds ':' or more than 256 characters, which Claude Code does not take")
        elif not NAME.match(f["name"]):
            rep.warn(path, f"name '{f['name']}' is not lowercase-with-hyphens, so it is hard to mention")
        if f.get("color") and f["color"] not in COLORS:
            rep.error(path, f"color '{f['color']}' is not accepted; use {', '.join(sorted(COLORS))}")
        if f.get("model") and not MODELS.match(f["model"]):
            rep.error(path, f"model '{f['model']}' is not a known alias or a full id")
        tools = {re.sub(r"\(.*", "", t) for t in as_list(f.get("tools"))}
        routed = {n for n in names_in(body, "skill") | set(re.findall(r"(?m)^\|.*\|\s*`([\w:-]+)`\s*\|\s*$", body)) if n.split(":")[-1] in skills}
        if tools and routed and "Skill" not in tools and not f.get("skills"):
            rep.error(path, "routes to skills but its tools list has no Skill, so it cannot load them")
        helpers = {n for n in names_in(body, "agent") if n.split(":")[-1] in agents and n.split(":")[-1] != f["name"]}
        if tools and helpers and "Agent" not in tools:
            rep.warn(path, f"names other agents ({', '.join(sorted(helpers))}) but has no Agent tool to start them")
        for k in IGNORED_IN_PLUGIN_AGENTS & f.keys():
            rep.warn(path, f"'{k}' is ignored in plugin agents")
        for s in as_list(f.get("skills")):
            target = skills.get(s.split(":")[-1])
            if target is None:
                rep.error(path, f"preloads skill '{s}', which is not in this plugin")
            elif frontmatter(target.read_text(encoding="utf-8"))[0].get("disable-model-invocation", "").lower() in ("true", "yes", "on", "1"):
                rep.error(path, f"preloads '{s}', but disable-model-invocation makes the preload a silent no-op")
        if tokens(body) > 8000:
            rep.warn(path, f"system prompt of about {tokens(body)} tokens is paid on every run; move knowledge to references")
        if len(body.strip()) < 100:
            rep.error(path, "system prompt is nearly empty")


def check_skills(rep, skills):
    phrases = {}
    for name, path in skills.items():
        text = path.read_text(encoding="utf-8", errors="replace")
        f, body = frontmatter(text)
        check_common(rep, path, text, f)
        if f.get("name") and f["name"] != name:
            rep.warn(path, f"name '{f['name']}' differs from its folder")
        size = len(f.get("description", "") + f.get("when_to_use", ""))
        if not f.get("description"):
            rep.error(path, "description is missing, so the model cannot tell when to load it")
        elif size > LISTING_CAP:
            rep.error(path, f"description is {size} characters; the listing cuts it at {LISTING_CAP}")
        elif size < 40:
            rep.warn(path, "description does not say when to use the skill")
        for q in re.findall(r'"([^"]{6,})"', f.get("description", "")):
            phrases.setdefault(q.lower(), []).append(name)
        if body.count("\n") > MAX_LINES:
            rep.warn(path, f"{body.count(chr(10))} lines; keep SKILL.md under {MAX_LINES} and move detail to references")
        outside = fenced(body)[0]
        for ref in set(re.findall(r"(?<![\w/])((?:references|examples|scripts|assets)/[\w./-]+\.\w+)", outside)):
            if not (path.parent / ref).exists():
                rep.warn(path, f"names {ref}, which does not exist")
        for sub in ("references", "examples", "scripts", "assets"):
            for x in sorted((path.parent / sub).glob("*")) if (path.parent / sub).is_dir() else []:
                if x.is_file() and x.name not in body and f"{sub}/" + "*" not in body:
                    rep.warn(path, f"never mentions {sub}/{x.name}, so nobody will read it")
    for q, owners in phrases.items():
        if len(owners) > 1:
            rep.warn(skills[owners[0]], f"trigger phrase \"{q}\" is also in {', '.join(owners[1:])}")


def check_commands(rep, root):
    for path in sorted((root / "commands").rglob("*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        f, body = frontmatter(text)
        check_common(rep, path, text, f)
        if not f.get("description"):
            rep.warn(path, "description is missing")
        later = re.search(r"(?<!\\)\$[1-9]\b", outside_code(body))  # in code it is mostly a field of awk or of a shell script
        if later and not re.search(r"(?<!\\)\$0\b", body) and "$ARGUMENTS" not in body:
            rep.error(path, "arguments are 0-based: $0 is the first one, and this command never reads it")


def check_hooks(rep, root):
    path = root / "hooks/hooks.json"
    if not path.exists():
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        rep.error(path, f"no valid JSON: {e}")
        return
    if isinstance(data, dict) and "modules" in data and "hooks" not in data:  # a mod: its hooks are JavaScript
        return
    if not isinstance(data, dict) or not isinstance(data.get("hooks"), dict):
        rep.error(path, "not in the plugin format {\"hooks\": {\"<event>\": [...]}}, so none of its hooks loads")
        return
    for event, items in data["hooks"].items():
        if event not in EVENTS:
            rep.error(path, f"unknown event {event}")
        if not isinstance(items, list):
            rep.error(path, f"{event} must be a list of groups")
            continue
        for n, item in enumerate(items):
            hooks = item.get("hooks") if isinstance(item, dict) else None
            if not isinstance(hooks, list) or not all(isinstance(h, dict) for h in hooks):
                rep.error(path, f"{event}[{n}] needs a list 'hooks' of objects")
                continue
            for hook in hooks:
                check_hook(rep, root, path, event, hook)


def check_hook(rep, root, path, event, hook):
    kind, limit = hook.get("type"), hook.get("timeout")
    if kind not in HOOK_TYPES:
        rep.error(path, f"{event}: unknown hook type {kind}")
        return
    for field in HOOK_TYPES[kind]:
        if not isinstance(hook.get(field), str) or not hook[field].strip():
            rep.error(path, f"{event}: a {kind} hook needs a text '{field}'")
    if kind in ("prompt", "agent") and event in EVENTS and (event not in PROMPT_EVENTS or kind == "agent" and event == "PermissionRequest"):
        rep.warn(path, f"{event} takes no {kind} hook")
    if kind == "http" and event in ("SessionStart", "Setup") or kind == "mcp_tool" and event == "Setup":
        rep.warn(path, f"{event} takes no {kind} hook")
    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, (int, float)) or limit <= 0):
        rep.error(path, f"{event}: timeout must be a number of seconds above 0")
    args = hook.get("args", [])
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        rep.error(path, f"{event}: args must be a list of texts")
        args = []
    cmd = hook["command"] if isinstance(hook.get("command"), str) else ""
    if re.match(r"[\"']?/(?!(?:usr/)?s?bin/)", cmd):
        rep.warn(path, f"{event}: the command starts with a fixed path, which another machine does not have; use \"${{CLAUDE_PLUGIN_ROOT}}\"")
    if "args" not in hook and re.search(r'(?<!")\$\{?CLAUDE_PLUGIN_ROOT', cmd):
        rep.error(path, "quote \"${CLAUDE_PLUGIN_ROOT}\": a path with a space splits the command")
    for ref in re.findall(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/([^\s\"']+)", f"{cmd} {' '.join(args)}"):
        if not (root / ref).exists():
            rep.error(path, f"{ref} does not exist")


def names_folder(text, folder):
    """Whether a text holds this very folder or a path inside it, and not another one whose name only starts the same."""
    return any(not re.match(r"[\w-]", rest) for rest in text.split(folder)[1:])


def validate(root, strict=False, run_official=True):
    """Return (report, ok). Without `run_official` the caller asks the official validator by itself, and the report does not speak of it."""
    here, root, given = Path(__file__).parents[2], Path(root).resolve(), str(Path(root).absolute())
    called = Path(sys.argv[0]).absolute()
    forger = {str(here.absolute()), str(here.resolve()), *([str(called.parents[1])] if called.name == "expert-forge" else [])}  # with and without links in the path
    rep = Report(root, str(root) in forger)
    # Skills are filled in on loading, so an author may copy a finished path. The forger's own notes may name its folder.
    local = set() if str(root) in forger else forger | {str(root), given}
    if not (root / ".claude-plugin/plugin.json").exists():
        return f"FAIL {root.name}: .claude-plugin/plugin.json not found", False
    skills = {p.parent.name: p for p in sorted(root.glob("skills/*/SKILL.md"))}
    agents = {(frontmatter(p.read_text(encoding="utf-8", errors="replace"))[0].get("name") or p.stem): p for p in sorted(root.glob("agents/*.md"))}
    check_agents(rep, root, skills, agents)
    check_skills(rep, skills)
    check_commands(rep, root)
    check_hooks(rep, root)
    for path in [*agents.values(), *skills.values(), *sorted((root / "commands").rglob("*.md"))]:
        body = path.read_text(encoding="utf-8", errors="replace")
        for word, have in (("skill", skills), ("agent", agents)):
            for n in names_in(body, word, lone=False):
                if ":" in n and n.split(":")[0] != plugin_name(root) and n.split(":")[0] not in body.split("name:")[0]:
                    continue
                if n.split(":")[-1] not in skills and n.split(":")[-1] not in agents:
                    rep.warn(path, f"names {word} `{n}`, which is not in this plugin")
    for f in ("README.md", "LICENSE"):
        if not (root / f).exists():
            rep.warnings.append(f"{f}: missing")
    unseen = ignored(root)
    run = {"forge"} - (unseen or set()) if any(root.glob("forge/*/brief.json")) else set()
    mute = []
    for path in shipped(root, {".git", *run, *(unseen or ())}):
        if path.name in JUNK:
            rep.error(path, "does not belong in a plugin")
        elif path.is_file():
            try:
                text, lack = text_of(path)
            except OSError as e:
                rep.error(path, f"cannot be read: {e.strerror}")
                continue
            if text is None:
                mute.append(path)
                continue
            if lack:
                rep.warn(path, lack)
            for rule, a, _ in find_secrets(text):
                rep.error(path, f"line {text.count(chr(10), 0, a) + 1}: possible secret ({rule})")
            if re.search(rf"/(Users|home)/(?!(me|user|username|name|you|dev|alice)\b)(?!(?:{SERVICE_HOMES})/)[a-z][\w.-]+/", text):
                rep.warn(path, "holds a home-folder path of a real machine")
            if any(names_folder(text, folder) for folder in local):
                rep.error(path, "holds the folder of the forger or of this plugin as it is on this machine; write ${CLAUDE_PLUGIN_ROOT}, which Claude Code fills in on loading")
            if local and ("<PLUGIN_ROOT>" in text or "<PLUGIN_DATA>" in text):
                rep.warn(path, "holds <PLUGIN_ROOT> or <PLUGIN_DATA>, which the guides of the forger write for ${CLAUDE_PLUGIN_ROOT} and ${CLAUDE_PLUGIN_DATA}")
    code, detail = official(root) if run_official else ("SKIPPED", "by request")
    if code not in (0, "UNAVAILABLE", "SKIPPED"):
        rep.errors.append(f"claude plugin validate: exit {code}: {detail}")
    ok = not rep.errors and not (strict and rep.warnings)
    lines = [f"{'PASS' if ok else 'FAIL'} {root.name}: agents {len(agents)}, skills {len(skills)}, errors {len(rep.errors)}, warnings {len(rep.warnings)}, "
             f"notes on bundled parts {len(rep.notes)}" + (f"; claude plugin validate: {code if code != 0 else 'exit 0'}" if run_official else "")]
    lines += [f"ERROR {x}" for x in rep.errors] + [f"warn  {x}" for x in rep.warnings]
    named = sorted(n for n in unseen or () if Path(n).name not in JUNK and not any(str(p) in unseen for p in Path(n).parents))
    lines += [f"not looked at, because git ignores and does not track it: {', '.join(named[:20])}" + (f" and {len(named) - 20} more" if len(named) > 20 else "")] * bool(named)
    lines += ["not looked at, because it holds a run of the forger: forge"] * bool(run)
    lines += [f"not searched for secrets, because they are no text: {endings(mute)}"] * bool(mute)
    lines += ["git gave no answer, so what it ignores was searched too"] * (unseen is None)
    age = (date.today() - date.fromisoformat(FACTS_READ)).days
    lines.append(f"platform facts of Claude Code: read {FACTS_READ}, {age} days ago" + f", more than {STALE_AFTER}: they may be out of date" * (age > STALE_AFTER))
    return "\n".join(lines), ok


if __name__ == "__main__":  # for the maintainer of the forger: see the head of the platform facts
    differences = drift(sys.argv[1])
    print("\n".join(differences) or f"no difference from the facts of {FACTS_READ}")
    sys.exit(1 if differences else 0)
