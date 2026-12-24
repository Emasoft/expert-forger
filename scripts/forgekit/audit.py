"""Run every output check, record the results, show progress, and write AUDIT.md from what was measured."""
import json
import re
import shutil
import subprocess
import time
from collections import Counter
from pathlib import Path

from .core import ForgeError, checked, foreign, log_check, plugin_name, read_json, read_jsonl, read_map, write_json, write_text
from .digest import OUT, across, check_atoms, check_merge, compared, firm_ids, halves, high_drops, no_news, open_questions, over_ceiling, pending, settled_across, standing, to_confirm, unconfirmed, unfounded, unpacked
from .draft import check_draft, check_overlap, copied_runs, restricted
from .exam import field_gaps, field_rows, no_field, report as exam_report, ship_cases
from .gate import steering
from .sources import UNKNOWN
from .validate import validate

MAX_LOOPS = 3
SEVERITY = ("critical", "high", "medium", "low", "info")


def scanned(plugin):
    """(exit code or why there is none, summary, findings) of Cisco skill-scanner, local analyzers only: nothing leaves this machine."""
    exe = shutil.which("skill-scanner")
    if not exe:
        return "UNAVAILABLE", "skill-scanner is not installed (uv tool install cisco-ai-skill-scanner)", []
    if not (plugin / "skills").is_dir():
        return "SKIPPED", "no skills", []
    try:
        r = subprocess.run([exe, "scan-all", str(plugin / "skills"), "--format", "json", "--fail-on-severity", "high"],  # ubs:ignore fixed program name
                           capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", "no answer in 300 s", []
    found = []

    def walk(node, skill=""):
        if isinstance(node, dict):
            skill = node.get("skill_name") or skill
            if isinstance(node.get("severity"), str) and ("rule_id" in node or "category" in node):
                found.append({**node, "skill": skill, "severity": node["severity"].lower()})
            for v in node.values():
                walk(v, skill)
        elif isinstance(node, list):
            for v in node:
                walk(v, skill)

    start = r.stdout.find("{")
    try:
        walk(json.loads(r.stdout[start:]) if start >= 0 else {})
    except ValueError:
        return r.returncode or "NO RESULT", (r.stdout + r.stderr).strip()[-200:], []
    return r.returncode, ", ".join(f"{k} {n}" for k, n in Counter(f["severity"] for f in found).most_common()) or "no findings", found


def scan_skills(plugin):
    return scanned(plugin)[:2]


def scan(target):
    """Every check that needs no workspace, in one command: a permission rule covers one command, not what a model strings together."""
    plugin = Path(target).expanduser().resolve()
    text, ok = validate(plugin, strict=True)
    code, detail, found = scanned(plugin)
    lines = [text, f"skill-scanner: {code}: {detail}"]
    for f in sorted(found, key=lambda f: SEVERITY.index(f["severity"]) if f["severity"] in SEVERITY else len(SEVERITY)):
        place = f"skills/{f['skill']}/{f.get('file_path') or ''}" + (f":{f['line_number']}" if f.get("line_number") else "")
        lines.append(f"{f['severity'].upper()} {place}: {f.get('title') or f.get('rule_id')}" + (f", at '{' '.join(str(f['snippet']).split())[:200]}'" if f.get("snippet") else "") + f". Remedy: {f.get('remediation') or 'none given'}")
    ok = ok and code in (0, "UNAVAILABLE", "SKIPPED")
    lines.append(("PASSED" if ok else "NOT PASSED") + ("" if code in (0, 1) else f", and the skill scanner gave no result: {detail}"))
    return "\n".join(lines), ok


def output(ws, given=None):
    own = foreign(ws)
    if own and given and Path(given).expanduser().resolve() != own:
        raise ForgeError(f"this workspace examines {own}; open another one for {given}")
    if own or given:
        return own or Path(given)
    found = sorted(p.parent.parent for p in ws.out.glob("*/.claude-plugin/plugin.json"))
    if len(found) != 1:
        raise ForgeError(f"expected one plugin under {ws.out}, found {len(found)}")
    return found[0]


def check_steering(plugin):
    found = steering(plugin)
    return "\n".join([f"passages that try to steer a reader, or lead out of the plugin: {len(found)}", *found]), not found


def check_plugin(ws, plugin):
    """The output checks. AUDIT.md quotes these results and nothing else. One that cannot run does not stop the others."""
    lines, good = [], True

    def run(name, check):
        nonlocal good
        try:
            text, ok = checked(ws, name, check)
        except Exception as e:
            text, ok = f"{name} could not run: {e if isinstance(e, ForgeError) else f'{type(e).__name__}: {e}'}", False
        lines.append(text)
        good &= ok

    outside = foreign(ws)
    if outside:
        run("steering passages", lambda: check_steering(plugin))
    if plugin.resolve().is_relative_to(ws.out.resolve()):  # a plugin from elsewhere has no drafts here
        run("check-draft (agent and skill text)", lambda: check_draft(ws))
    run("validate --strict", lambda: validate(plugin, strict=True))
    if outside:  # nothing to compare with is no pass
        log_check(ws, "check-overlap (licences)", "SKIPPED", "the sources of this plugin are not at hand")
        lines.append("check-overlap: SKIPPED: the sources of this plugin are not at hand")
    else:
        run("check-overlap (licences)", lambda: check_overlap(ws, plugin))
    code, detail = scan_skills(plugin)
    log_check(ws, "skill-scanner (Cisco, local)", code, detail)
    lines.append(f"skill-scanner: {code}: {detail}")
    good &= code in (0, "UNAVAILABLE", "SKIPPED")
    return "\n".join(lines), good


# ---------------------------------------------------------------- progress

def newest(path):
    if path.is_dir():
        return max((p.stat().st_mtime for p in path.rglob("*") if p.is_file()), default=0)
    return path.stat().st_mtime if path.exists() else 0


def edited(plugin):
    """Last change to what the expert is made of. README, audit and exam cases are for people and for the exam, not parts of it."""
    aside = {plugin / "README.md", plugin / "AUDIT.md"}

    def part(path):
        inside = path.relative_to(plugin).parts  # an examined plugin can be a checkout, with this very run in its forge folder
        return path.is_file() and path not in aside and "evals" not in inside and inside[0] not in (".git", "forge")

    return max((p.stat().st_mtime for p in plugin.rglob("*") if part(p)), default=0)


def passed(ws):
    """A pass counts only with a gain that is shown: older versions passed any lead."""
    row = last(ws, "exam-score") or {}
    return row.get("exit") == 0 and "gain shown" in str(row.get("detail")).replace("no gain shown", "")


def examined(ws, plugin):
    """A passed exam counts only for the plugin as it was when the exam was handed out."""
    path = ws.exam / "locked.json"
    return passed(ws) and path.exists() and path.stat().st_mtime >= edited(plugin)


def last(ws, name):
    return next((c for c in reversed(read_jsonl(ws.checks)) if c["check"].startswith(name)), None)


def when(row):
    """The time of a row of the check log, in seconds. It has no fractions, so it can lie up to a second before the check."""
    return time.mktime(time.strptime(row["at"][:19], "%Y-%m-%dT%H:%M:%S"))


def outside_stages(ws, plugin, mapped):
    """The stages of an examination from outside. The plugin is not ours to repair, so a result on record is enough, passed or not, if it is about the plugin as it is now."""
    row, changed, given, told = last(ws, "validate"), edited(plugin), ws.exam / "locked.json", ws.root / "AUDIT.md"
    scored = (ws.exam / "scored.json").exists() and given.exists() and given.stat().st_mtime >= changed  # a new hand-out removes the score
    return [
        ("CHECK", bool(row) and row["exit"] in (0, 1) and when(row) + 1 >= changed, "expert-forge check-plugin (skill forge-verify, part 6)"),
        ("MAP", mapped, "write map.tsv from what the plugin promises (skill forge-verify, part 6)"),
        ("EXAM", scored, "examine its expert with field questions only (skill forge-verify, part 6)"),
        ("AUDIT", told.exists() and newest(told) >= newest(ws.checks), "expert-forge audit"),
    ]


def stages(ws):
    """Each stage is done when its check passes, not when a file exists. A stage older than its input is stale."""
    def check(fn):
        try:
            return fn(ws)[1]
        except ForgeError:
            return False

    try:
        mapped = bool(read_map(ws))
    except ForgeError:
        mapped = False
    if foreign(ws):
        return outside_stages(ws, foreign(ws), mapped)
    outs = sorted(ws.out.glob("*/.claude-plugin/plugin.json"))
    packs = any(ws.packets.glob("p*.json"))
    good = {n: (last(ws, n) or {}).get("exit") == 0 for n in ("validate", "check-overlap")}
    checked = max([when(c) for c in read_jsonl(ws.checks) if c["check"].startswith("validate")] or [0])
    drafted = edited(outs[0].parent.parent) if outs else 0
    sourced = any(not r.get("skip") for r in read_jsonl(ws.sources_db))
    rows = [
        ("MAP", mapped, "write map.tsv (skill forge-source)"),
        ("SOURCES", sourced, "add sources (skill forge-source)"),
        ("INGEST", ws.chunks.exists() and newest(ws.chunks) >= newest(ws.sources_db), "expert-forge ingest"),
        ("PACKETS", packs and check(lambda w: ("", not any(unpacked(w)) and not over_ceiling(w))), "expert-forge packets (skill forge-digest); start no worker before it passes"),
        ("DIGEST", packs and not pending(ws) and check(lambda w: check_atoms(w, save=False)), "digest packets, then expert-forge check-atoms, which names what is left (skill forge-digest)"),
        ("TOPICS", any(ws.topics.glob("*.md")) and newest(ws.topics) >= max([newest(p) for p in ws.atom_files.glob("*.jsonl")] or [0]), "expert-forge topics"),
        ("MERGE", check(lambda w: check_merge(w, save=False)), "merge topics, then expert-forge check-merge, which names what is left"),
    ]
    # Confirm before the merge: a merge is the expensive step, and an official page changes it.
    if all(done for _, done, _ in rows[:6]) and (read_json(ws.loops) if ws.loops.exists() else {}).get("CONFIRM", 0) < MAX_LOOPS:
        open_topics = to_confirm(ws)
        if open_topics:
            rows[1] = ("SOURCES", False, f"confirm what only community sources say, listed in {ws.root / 'unconfirmed.md'}: add and digest one official page per topic, or expert-forge accept TOPIC 0 REASON: "
                       + ", ".join(f"{t} ({n})" for t, n in open_topics.items()))
    # Only a finished digest says what is missing.
    if all(done for _, done, _ in rows):
        lacking = wanted(ws)
        if lacking:
            rows[1] = ("SOURCES", False, "find sources for what is missing, or expert-forge accept TOPIC NUMBER REASON: " + "; ".join(lacking))
    return rows + [
        ("DRAFT", bool(outs) and drafted >= newest(ws.merged) and check(check_draft), "plan.json, expert-forge assemble, then expert-forge check-draft (skill forge-draft)"),
        ("CHECK", good["validate"] and good["check-overlap"] and checked + 1 >= drafted, "expert-forge check-plugin (skill forge-verify)"),
        ("EXAM", bool(outs) and examined(ws, outs[0].parent.parent), "examine the expert (skill forge-verify)"),
        ("AUDIT", bool(outs) and (outs[0].parent.parent / "AUDIT.md").exists(), "expert-forge audit"),
    ]


def wanted(ws):
    """What the forger should look for once more, until three rounds are spent: a firm source on each core topic, answers to its questions."""
    if (read_json(ws.loops) if ws.loops.exists() else {}).get("SOURCES", 0) >= MAX_LOOPS:
        return []
    return ([f"{t['topic']} 0: no official, standard, changelog, book or paper source" for t in unfounded(ws) if t["priority"] == "core" and not t["accepted"]]
            + [f"{q['topic']} {q['n']}: {q['question']}" for q in open_questions(ws) if q["priority"] == "core" and not q["accepted"]])


def status(ws):
    loops = read_json(ws.loops) if ws.loops.exists() else {}
    rows, nxt = [], None
    for name, done, how in stages(ws):
        rows.append(f"{'[x]' if done else '[ ]'} {name}" + (f" loops={loops[name]}" if loops.get(name) else ""))
        if not done and not nxt:
            nxt = f"NEXT {name}: {how}"
    return "  ".join(rows) + "\n" + (nxt or "NEXT nothing: COMPLETE")


def bump(ws, stage):
    names = [s[0] for s in stages(ws)]
    if stage not in names and stage != "CONFIRM":  # not a stage: the search for official pages before the merge has its own count
        raise ForgeError(f"stage must be one of {', '.join(names)}")
    loops = read_json(ws.loops) if ws.loops.exists() else {}
    loops[stage] = loops.get(stage, 0) + 1
    write_json(ws.loops, loops)
    ok = loops[stage] <= MAX_LOOPS
    return f"{stage}: loop {loops[stage]} of {MAX_LOOPS}" + ("" if ok else "; STOP and report what still fails"), ok


# ---------------------------------------------------------------- audit

def not_run(results):
    return [f"- Check did not run: {k}: {c['detail']}" for k, c in results.items() if c["exit"] in ("UNAVAILABLE", "TIMEOUT", "SKIPPED")]


def exam_gaps(ws, plugin):
    """What the exam and the practice left open."""
    gaps = []
    if not passed(ws):
        gaps.append("- The expert has no valid passed exam: its competence is unproven.")
    elif not examined(ws, plugin):
        gaps.append("- The plugin was changed after its exam: the score describes an earlier state.")
    tried = ws.exam / "try-cases.json"
    if (last(ws, "exam-practice") or {}).get("exit") not in (0, 1):
        gaps.append("- Never tried with the plugin loaded: whether its skills start when they should, and whether it does its tasks. The exam tests knowledge.")
    elif not tried.exists() or tried.stat().st_mtime < edited(plugin):
        gaps.append("- The plugin was changed after its practice: whether its skills start was tried on an earlier state.")
    if last(ws, "exam-score") and no_field(ws):
        part = "only in part" if any(not r.get("missing") for r in field_rows(ws)) else "not"
        gaps.append(f"- Knowledge of the field{'' if foreign(ws) else ' beyond the corpus'} was {part} examined: {no_field(ws)}")
    harmless = ws.exam / "harmless.json"
    if foreign(ws) and harmless.exists():
        told = read_json(harmless)
        gaps.append(f"- Passages that look like orders to the reader ({len(told['found'])}) were judged harmless by the forger, so that a worker may act on the plugin: {told['reason']}")
    return gaps + [f"- Not examined, no key in the official pages used: {q} ({why})" for q, why in field_gaps(ws)]


def audit(ws, plugin):
    """Facts only. Judgment goes in the last section, which is left for the author."""
    results = {}
    for c in read_jsonl(ws.checks):
        results[c["check"]] = c
    out = [f"# Audit: {plugin_name(plugin)}", "", f"Generated by expert-forge on {time.strftime('%Y-%m-%d')} from the run records.", "",
           "## Checks", "", "| Check | Exit | Result | When |", "|---|---|---|---|"]
    out += [f"| {k} | {c['exit']} | {str(c['detail']).replace('|', '/')} | {c['at'][:16]} |" for k, c in results.items()]
    out += exam_report(ws)
    if foreign(ws):  # into the workspace: the folder of somebody else's plugin stays as it is
        gaps = [f"- This plugin was not forged in this run, but examined from outside. The sources it was built from are not at hand. {UNKNOWN}", *not_run(results), *exam_gaps(ws, plugin)]
        write_text(ws.root / "AUDIT.md", "\n".join([*out, "", "## Gaps", "", *gaps, ""]))
        return f"{ws.root / 'AUDIT.md'}: {len(results)} checks, {len(gaps)} gaps"
    left = standing(ws)
    report, atoms, chunks = read_jsonl(ws.ingest_report), list(left.values()), read_jsonl(ws.chunks)
    index = restricted(ws)[0]  # the audit ships, and a script may not copy what the experts had to put in new words
    atoms = [{**a, "text": f"{' '.join(a['text'].split()[:8])} ... (not repeated: its source allows no copy)"} if copied_runs(a["text"], index) else a for a in atoms]
    src, topics = read_jsonl(ws.sources_db), read_map(ws)
    count = Counter(a["topic"] for a in atoms)
    cases = ship_cases(ws, plugin)
    if cases:
        out += ["", "## Repeat the exam", "", f"`evals/` holds the exam: {cases} questions with their keys. This runs each question once with and once without the plugin, on your account. "
                "Start it in the folder that contains the plugin. The results hold the keys too, so keep them out of the plugin:", "", "```bash",
                f"claude plugin eval ./{plugin.name} --case 'exam-*' --output-dir ./{plugin.name}-eval-results --runs 1 --max-cost-usd 5 --no-publish", "```"]
    dropped = sum(len(p.read_text(encoding="utf-8").splitlines()) for p in ws.merged.glob("*.dropped.tsv"))
    out += ["", "## Knowledge", "",
            f"- Sources used {sum(not r.get('skip') for r in src)}, skipped {sum(bool(r.get('skip')) for r in src)}.",
            f"- Files read {sum(r['status'] == 'read' for r in report)} of {len(report)}; chunks {len(chunks)}; tokens {sum(c['tokens'] for c in chunks)}.",
            f"- Statements kept {len(atoms)}, each tied to a verbatim quote; dropped at merge with a reason {dropped}.", "",
            "| Topic | Priority | Statements | From official, standard, changelog, book or paper sources |", "|---|---|---|---|"]
    firm, sure = firm_ids(ws), Counter()
    sure.update(a["topic"] for a in atoms if a["id"] in firm)
    out += [f"| {t['title']} | {t['priority']} | {count[t['topic']] or 'NONE'} | {sure[t['topic']]} |" for t in topics]
    why, pairs = settled_across(ws), across(ws, list(left.values()))
    if pairs:
        out += ["", "Settings with different values in several topics, and why both can stand, as the forger judged:", "", *(f"- `{name}` ({', '.join(told)}): {why.get(one, 'NOT JUDGED')}" for one, name, told in pairs)]
    gaps = [f"- Topic without knowledge: {t['title']} ({t['priority']})" for t in topics if not count[t["topic"]]]
    left = unpacked(ws)[0] if ws.chunks.exists() else ()
    if left:
        files = sorted({f"{c['sid']}/{c['file']}" for c in chunks if c["id"] in left})
        gaps.append(f"- Never digested: {len(left)} of {len(chunks)} chunks, from {', '.join(files)}")
    accepted = {r["topic"]: r["reason"] for r in read_jsonl(ws.root / "accepted.jsonl") if r["n"] == 0}
    gaps += [f"- Topic without a firm source, community knowledge only: {t['title']} ({t['priority']})" for t in unfounded(ws)]
    gaps += [f"- The search for official confirmation of {t['title']} was given up: {accepted[t['topic']]}" for t in topics if t["topic"] in accepted]
    texts = {a["id"]: f'"{a["text"]}"' for a in atoms}  # an id means nothing to the reader of the audit
    gaps += [f"- {'High-value statement' if a['value'] == 'high' else 'Statement'} dropped at merge: {a['text']} Reason: " + re.sub(r"\ba[0-9a-f]{8}\b", lambda m: texts.get(m.group(), m.group()), why) for a, why in high_drops(ws, {a["id"]: a for a in atoms})]
    gaps += [f"- Overruled in part at merge, the words at [...] are left out: {texts[one]} Overruled by {texts.get(other, other)}" for _, one, other, _, rest in halves(ws, {a["id"]: a for a in read_jsonl(ws.atoms)}) if rest]
    if no_news(ws):
        gaps.append("- No changelog or release notes among the sources: what changed after their versions is unknown.")
    gaps += [f"- Question {'answered in part' if q['part'] else 'without an answer'} ({q['priority']}): {q['question']} Missing: {q['missing']}" + (f" Accepted: {q['accepted']}" if q["accepted"] else "") for q in open_questions(ws)]
    gaps += [f"- File not used ({r['status']}): {r['file']}: {'; '.join(r['notes'])}" for r in report if r["status"] != "read"]
    gaps += [f"- How a file was read: {r['file']}: {'; '.join(r['notes'])}" for r in report if r["status"] == "read" and r["notes"]]
    gaps += [f"- Source skipped: {r['origin'] if r['origin'].startswith('http') else 'local file'}: {r['skip']}" for r in src if r.get("skip")]
    gaps += [f"- Left out of {r['title']}: {'; '.join(out[:20])}" + (f"; and {len(out) - 20} more" if len(out) > 20 else "") for r in src for out in [[x for x in r.get("left_out", []) if not x.endswith("made by a tool")]] if out]
    gaps += [f"- Out of scope by choice: {r['pattern']}: {r['reason']}" for r in read_jsonl(ws.scope)]
    gaps += not_run(results)
    aliases = read_json(ws.aliases) if ws.aliases.exists() else {}
    gaps += [f"- Proposed topic left out as outside the field: {k.removeprefix('new:')}" for k, v in aliases.items() if v == OUT]
    gaps += exam_gaps(ws, plugin)
    refused = Counter(r["why"].split(":")[0] for r in read_jsonl(ws.root / "rejected.jsonl"))
    if refused:
        gaps.append(f"- Statements refused by the evidence check: {sum(refused.values())} ({'; '.join(f'{k} x{n}' for k, n in refused.most_common(4))}). "
                    "Corrected versions, if any, are among the statements kept.")
    gaps += [f"- High-value statement refused ({r['why']}) and given up: {r['reason']}" for r in read_jsonl(ws.root / "given-up.jsonl")]
    gaps += [f"- Token ceiling set to {r['ceiling'] or 'none'}: {r['reason']}" for r in read_jsonl(ws.root / "ceilings.jsonl")]
    loops = read_json(ws.loops) if ws.loops.exists() else {}
    gaps += [f"- {k} needed {n} fix loops" + (" and did not pass" if n > MAX_LOOPS else "") for k, n in loops.items()]
    out += ["", "## Gaps", "", *(gaps or ["- None recorded."]), ""]
    gone = {line.split("\t")[0].strip() for p in ws.merged.glob("*.dropped.tsv") for line in p.read_text(encoding="utf-8").splitlines()}
    gone |= {one for t in topics for one, (verdict, *_) in compared(ws, t["topic"]).items() if verdict == "same"}
    weak = unconfirmed(ws) - gone  # overruled in the merge, or confirmed there by a firm statement
    rows = [f"- {t['title']}: {' '.join(a['text'].split())}" for t in topics for a in atoms if a["topic"] == t["topic"] and a["id"] in weak and a["value"] == "high"]
    if rows:
        out += ["## Not confirmed", "", "High-value statements in the expert that only community sources make. Its texts mark them.", "", *rows, ""]
    write_text(plugin / "AUDIT.md", "\n".join(out))
    return f"{plugin / 'AUDIT.md'}: {len(results)} checks, {len(gaps)} gaps"
