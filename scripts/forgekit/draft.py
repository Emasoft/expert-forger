"""Assemble the plugin from merged topics, keep hand edits, and enforce source licences on the output."""
import re
import time
from collections import defaultdict

from .core import (NAME, ForgeError, short_hash, norm, read_json, read_jsonl, read_map, tokens, write_json, write_text)
from .digest import CITE

TODO = "TODO-FORGE"
MIN_COPY = 20  # words in a row that count as copying from a summarize-only source

AGENT = """---
name: {name}
description: {description}
tools: {tools}
model: {model}
color: blue
---

{todo} Open with "You are ..." and one paragraph: the field, the version covered, the audience.

## How you work
{todo} The steps this expert follows on a request, in order: what to establish first, how to choose between options, what to check before answering. Take them from the merged topics, not from general knowledge.

## Rules that always hold
{todo} At most 12 rules whose violation causes real damage, one line each, with the reason.

## Skills
Load the skill before you answer in its area. Its references hold the exact values; never quote a number, a name or a limit from memory when a reference covers it.

| When the request is about | Skill |
|---|---|
{routes}
{inline}
## Limits
- Knowledge date: {date}. Default version: {version}. For anything newer, say so and check the official source.
- Outside this field, or when no skill covers the question, say that it is outside your knowledge. Do not guess.
- When sources disagreed, the reference says so. Give both positions and the reason for the preferred one.
"""

SKILL = """---
name: {name}
description: {description}
---

# {title}

{todo} The procedure or decision path for this task, in imperative form: what to look at first, which branch to take, what to verify. Keep it under 200 lines. Facts and tables stay in the references.

## References
Read only the file that the question needs.

| File | Read it for |
|---|---|
{refs}
"""

README = """# {name}

Expert agent on {subject}.

- Agent: `{name}`
- Skills: {skills}
- Knowledge date: {date}. Default version: {version}.
- Sources: see `SOURCES.md`.

## Use

```bash
claude --plugin-dir ./{name}
```

Then ask in the field, or name the agent: `@agent-{name}:{name}`.

## Test

```bash
claude plugin eval ./{name} --max-cost-usd 5
```
"""


def one_line(text):
    """Descriptions go into YAML on one line; quote them when a character would change their meaning."""
    text = " ".join(text.split())
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"' if re.search(r': |#|^[\[{&*!|>%@`"\']', text) else text


def load_plan(ws):
    plan = read_json(ws.need(ws.plan, "write the plan first (skill forge-draft)"))
    topics = {t["topic"]: t for t in read_map(ws)}
    problems, placed = [], defaultdict(list)
    if not NAME.match(plan.get("name", "")):
        problems.append("name is missing or not kebab-case")
    for k in ("description", "version_covered"):
        if not str(plan.get(k, "")).strip():
            problems.append(f"{k} is missing")
    tools = plan.get("tools", "Skill, Read, Grep, Glob")
    names = {t.strip() for t in tools.split(",")}
    if plan.get("skills") and "Skill" not in names:
        problems.append("tools must contain Skill, or the agent cannot load its own skills")
    for s in plan.get("skills", []):
        if not NAME.match(s.get("name", "")):
            problems.append(f"skill name '{s.get('name')}' is not kebab-case")
        if not s.get("description") or not s.get("topics"):
            problems.append(f"skill {s.get('name')}: description and topics are required")
        for t in s.get("topics", []):
            placed[t].append(s.get("name"))
    for t in plan.get("agent_topics", []):
        placed[t].append("agent")
    merged = {p.stem for p in ws.merged.glob("*.md")}
    for t in placed:
        if t not in topics:
            problems.append(f"topic {t} is not in the map")
        elif t not in merged:
            problems.append(f"topic {t} is not merged")
    for t in sorted(merged & topics.keys() - placed.keys()):
        problems.append(f"merged topic {t} is in no skill: its knowledge would be lost")
    if problems:
        raise ForgeError(f"{ws.plan}:\n- " + "\n- ".join(problems))
    plan["tools"] = tools
    return plan, topics


def digest_of(path):
    return short_hash(path.read_text(encoding="utf-8"), 16)


def assemble(ws, force):
    plan, topics = load_plan(ws)
    brief, out = read_json(ws.brief), ws.out / plan["name"]
    log_file = ws.root / "assembled.json"
    before = read_json(log_file) if log_file.exists() else {}
    now, kept = {}, []

    def put(rel, text, generated=False):
        """Write a file unless a person or a worker changed it since the last run."""
        path = out / rel
        mark = short_hash(text, 16)
        if path.exists() and not force:
            current = short_hash(path.read_text(encoding="utf-8"), 16)
            if current != before.get(rel) and current != mark:
                kept.append(rel)
                now[rel] = before.get(rel, "")
                return
        if not path.exists() or digest_of(path) != mark:  # identical text keeps its age, so a passed exam stays valid
            write_text(path, text)
        now[rel] = mark

    # The day the corpus was read, not today: it is what the expert knows, and a rerun must not change the file.
    date = time.strftime("%Y-%m-%d", time.localtime(ws.chunks.stat().st_mtime))
    author = {"name": plan["author"]} if plan.get("author") else None
    manifest = {"name": plan["name"], "version": plan.get("version", "0.1.0"), "description": plan["description"]}
    if author:
        manifest["author"] = author
    manifest.update(license=plan.get("license", "MIT"), keywords=plan.get("keywords", []))
    put(".claude-plugin/plugin.json", json_text(manifest))
    trace = ["file\ttopic\tatoms"]
    for s in plan.get("skills", []):
        refs = []
        for t in s["topics"]:
            text = (ws.merged / f"{t}.md").read_text(encoding="utf-8")
            trace.append(f"skills/{s['name']}/references/{t}.md\t{t}\t{' '.join(sorted({i.strip() for m in CITE.findall(text) for i in m.split(',')}))}")
            put(f"skills/{s['name']}/references/{t}.md", strip_marks(text))
            refs.append(f"| `references/{t}.md` | {topics[t]['title']} |")
        put(f"skills/{s['name']}/SKILL.md", SKILL.format(name=s["name"], description=one_line(s["description"]), todo=TODO,
                                                         title=s.get("title") or s["name"].replace("-", " ").capitalize(), refs="\n".join(refs)))
    inline = "".join("\n" + strip_marks((ws.merged / f"{t}.md").read_text(encoding="utf-8")) for t in plan.get("agent_topics", []))
    routes = "\n".join(f"| {'; '.join(topics[t]['title'] for t in s['topics'])} | `{plan['name']}:{s['name']}` |" for s in plan.get("skills", []))
    put(f"agents/{plan['name']}.md", AGENT.format(name=plan["name"], description=one_line(plan["description"]), tools=plan["tools"], todo=TODO,
                                                  model=plan.get("model", "inherit"), routes=routes or "| everything | none: all knowledge is below |",
                                                  inline=inline, date=date, version=plan["version_covered"]))
    put("README.md", README.format(name=plan["name"], subject=brief["subject"], date=date, version=plan["version_covered"],
                                   skills=", ".join(f"`{s['name']}`" for s in plan.get("skills", [])) or "none"))
    put("SOURCES.md", sources_table(ws))
    write_text(ws.root / "provenance.tsv", "\n".join(trace) + "\n")
    write_json(log_file, now)
    lines = [f"assembled {out}: {len(plan.get('skills', []))} skills, {sum(len(s['topics']) for s in plan.get('skills', []))} references"]
    if kept:
        lines.append("kept your edits in: " + ", ".join(kept) + " (use --force to overwrite)")
    left = [str(p.relative_to(out)) for p in out.rglob("*.md") if re.search(rf"(?m)^{TODO}\b", p.read_text(encoding="utf-8"))]
    if left:
        lines.append(f"write the {TODO} parts in: " + ", ".join(sorted(left)))
    if not (out / "LICENSE").exists():
        lines.append("add a LICENSE file that fits SOURCES.md")
    return "\n".join(lines)


def json_text(value):
    import json
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def strip_marks(text):
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t]*" + CITE.pattern, "", text)).strip() + "\n"


def sources_table(ws):
    """Only sources whose knowledge is in the output are listed, with what their licence allowed."""
    used = {a["chunk"] for a in read_jsonl(ws.atoms)}
    sids = {c["sid"] for c in read_jsonl(ws.chunks) if c["id"] in used}
    rows = ["# Sources", "", "| Title | Kind | Version | Date | Licence | Use | Origin |", "|---|---|---|---|---|---|---|"]
    for r in read_jsonl(ws.sources_db):
        if r["sid"] in sids:
            # A local path says where this machine keeps the file; it means nothing to a reader and is private.
            origin = r["origin"] if r["origin"].startswith("http") else "local copy"
            if r.get("commit") and r["commit"][:8] not in origin:
                origin += f" at {r['commit'][:12]}"
            use = "quoted with attribution" if r["reuse"] == "verbatim" else "facts in new words"
            rows.append(f"| {' | '.join(str(x or '-').replace('|', '/') for x in (r['title'], r['kind'], r['version'], r['date'], r['license'], use, origin))} |")
    return "\n".join(rows) + "\n"


def check_overlap(ws, plugin):
    """Find text copied from sources whose licence allows only a summary."""
    index = {}
    chunks = [c for c in read_jsonl(ws.chunks) if c["reuse"] == "summarize"]
    n = 8
    for c in chunks:
        w = norm(c["text"]).split()
        for i in range(len(w) - n + 1):
            index.setdefault(hash(tuple(w[i:i + n])), c["id"])
    found = []
    for f in sorted(p for p in plugin.rglob("*") if p.suffix in (".md", ".json", ".py", ".sh", ".txt") and p.name not in ("LICENSE", "SOURCES.md")):
        w, run, start_id = norm(f.read_text(encoding="utf-8", errors="replace")).split(), 0, None
        for i in range(len(w) - n + 2):
            hit = index.get(hash(tuple(w[i:i + n]))) if i <= len(w) - n else None
            if hit:
                run, start_id = run + 1, start_id or hit
                continue
            if run and run + n - 1 >= MIN_COPY:
                found.append(f"{f.relative_to(plugin)}: {run + n - 1} words copied from {start_id}: '{' '.join(w[i - run:i - run + 10])}...'")
            run, start_id = 0, None
    return "\n".join([f"copied passages: {len(found)} (checked against {len(chunks)} summarize-only chunks)", *found[:30]]), not found
