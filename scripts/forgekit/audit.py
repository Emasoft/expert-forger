"""Run every output check, record the results, show progress, and write AUDIT.md from what was measured."""
import json
import re
import shutil
import subprocess
import time
from collections import Counter
from pathlib import Path

from .convert import endings
from .core import (  # noqa: F401 - cli asks here for `output`
    ForgeError,
    foreign,
    opening,
    output,
    plugin_name,
    read_json,
    read_jsonl,
    read_map,
    write_json,
    write_text,
)
from .digest import (
    OUT,
    across,
    check_atoms,
    check_merge,
    compared,
    firm_ids,
    halves,
    high_drops,
    no_news,
    open_questions,
    over_ceiling,
    pending,
    settled_across,
    standing,
    to_confirm,
    unconfirmed,
    unfounded,
    unpacked,
)
from .draft import (
    beside_the_run,
    check_draft,
    check_overlap,
    copied_runs,
    public,
    restricted,
)
from .exam import field_gaps, field_rows, no_field, ship_cases
from .exam import report as exam_report
from .gate import steering
from .licence import recognise
from .sources import UNKNOWN, told
from .state import HANDED_OUT, checked, is_made, log_check, results, stamp
from .validate import official, runs_code, validate

MAX_LOOPS = 3
SEVERITY = ("critical", "high", "medium", "low", "info")
OUTPUT_CHECKS = ("validate", "official-validator", "check-overlap", "skill-scanner")
NO_FAULT = (0, "UNAVAILABLE", "SKIPPED")  # it passed, or the tool is missing: then the audit names it as a gap
EXPECTED = ("check-atoms", "check-merge", "check-draft", *OUTPUT_CHECKS, "exam-check")  # an audit without one of these says so
FROM_OUTSIDE = ("steering", *OUTPUT_CHECKS, "exam-check")


def scanned(plugin):
    """(exit code or why there is none, summary, findings) of Cisco skill-scanner, local analyzers only: nothing leaves this machine."""
    exe = shutil.which("skill-scanner")
    if not exe:
        return "UNAVAILABLE", "skill-scanner is not installed (uv tool install cisco-ai-skill-scanner)", []
    if not (plugin / "skills").is_dir():
        return "SKIPPED", "no skills", []
    try:
        r = subprocess.run([exe, "scan-all", str(plugin / "skills"), "--format", "json", "--fail-on-severity", "high"],  # ubs:ignore fixed program name
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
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
    text, ok = validate(plugin, strict=True, run_official=False)
    said, why = official(plugin)
    code, detail, found = scanned(plugin)
    lines = [text, f"claude plugin validate: {said}: {why}", f"skill-scanner: {code}: {detail}"]
    for f in sorted(found, key=lambda f: SEVERITY.index(f["severity"]) if f["severity"] in SEVERITY else len(SEVERITY)):
        place = f"skills/{f['skill']}/{f.get('file_path') or ''}" + (f":{f['line_number']}" if f.get("line_number") else "")
        lines.append(f"{f['severity'].upper()} {place}: {f.get('title') or f.get('rule_id')}" + (f", at '{' '.join(str(f['snippet']).split())[:200]}'" if f.get("snippet") else "") + f". Remedy: {f.get('remediation') or 'none given'}")
    runs = runs_code(plugin)
    lines += [f"can run: {x}" for x in runs]
    ok = ok and not runs and said in NO_FAULT and code in NO_FAULT
    silent = [f"{len(runs)} part{'s' * (len(runs) != 1)} can run code, which no check here judges: read each"] * bool(runs)
    silent += [f"the official validator gave no result: {why}"] * (not isinstance(said, int)) + [f"the skill scanner gave no result: {detail}"] * (code not in (0, 1))
    lines.append(", and ".join(["PASSED" if ok else "NOT PASSED", *silent]))
    return "\n".join(lines), ok


def check_steering(plugin):
    found = steering(plugin)
    return "\n".join([f"passages that try to steer a reader, or lead out of the plugin: {len(found)}", *found]), not found


def check_plugin(ws, plugin):
    """The output checks. AUDIT.md quotes these results and nothing else. One that cannot run does not stop the others."""
    lines, good = [], True

    def run(name, check):
        nonlocal good
        try:
            text, ok = checked(ws, name, check, plugin=plugin)
        except Exception as e:
            text, ok = f"{name} could not run: {e if isinstance(e, ForgeError) else f'{type(e).__name__}: {e}'}", False
        lines.append(text)
        good &= ok

    outside = foreign(ws)
    if outside:
        run("steering passages", lambda: check_steering(plugin))
    if plugin.resolve().is_relative_to(ws.out.resolve()):  # a plugin from elsewhere has no drafts here
        run("check-draft (agent and skill text)", lambda: check_draft(ws))
    run("validate --strict", lambda: validate(plugin, strict=True, run_official=False))
    said, why = official(plugin)  # in a row of its own: inside that of `validate` nobody saw that it was missing
    log_check(ws, "official-validator (claude plugin validate)", said, why, plugin)
    lines.append(f"claude plugin validate: {said}: {why}")
    good &= said in NO_FAULT
    if outside:  # nothing to compare with is no pass
        log_check(ws, "check-overlap (licences)", "SKIPPED", "the sources of this plugin are not at hand", plugin)
        lines.append("check-overlap: SKIPPED: the sources of this plugin are not at hand")
    else:
        run("check-overlap (licences)", lambda: check_overlap(ws, plugin))
    code, detail = scan_skills(plugin)
    log_check(ws, "skill-scanner (Cisco, local)", code, detail, plugin)
    lines.append(f"skill-scanner: {code}: {detail}")
    good &= code in NO_FAULT
    lines += [f"can run: {part} (no check here judges it: read it)" for part in runs_code(plugin)]
    return "\n".join(lines), good


# ---------------------------------------------------------------- progress

def shows_gain(row):
    """A pass counts only with a gain that is shown: older versions passed any lead."""
    return bool(row) and row["exit"] == 0 and "gain shown" in str(row.get("detail")).replace("no gain shown", "")


def passed(ws):
    return shows_gain(last(ws, "exam-score"))


def examined(ws, plugin):
    """A passed exam counts only for the plugin as it was when the exam was handed out."""
    row = results(ws, plugin).get("exam-score")
    return shows_gain(row) and not row.get("stale")


def last(ws, name):
    return next((c for c in reversed(read_jsonl(ws.checks)) if c["check"].startswith(name)), None)


def overdue(now, expected):
    """Checks that never ran, or whose last result is not about the files as they are now."""
    return [kind for kind in expected if now.get(kind, {"stale": True}).get("stale")]


def again(now, expected):
    """The way to an audit in which every result counts."""
    steps = dict.fromkeys(kind if kind in ("check-atoms", "check-merge", "exam-check") else "check-plugin" for kind in overdue(now, expected))
    return ", then ".join(f"expert-forge {step}" for step in (*steps, "audit"))


def outside_stages(ws, plugin, mapped):
    """The stages of an examination from outside. The plugin is not ours to repair, so a result on record is enough, passed or not, if it is about the plugin as it is now."""
    now = results(ws, plugin)
    row = now.get("validate", {"stale": True})
    return [
        ("CHECK", not row.get("stale") and row["exit"] in (0, 1), "expert-forge check-plugin (skill forge-verify, part 6)"),
        ("MAP", mapped, "write map.tsv from what the plugin promises (skill forge-verify, part 6)"),
        ("EXAM", (ws.exam / "scored.json").exists() and is_made(ws, "EXAM", plugin), "examine its expert with field questions only (skill forge-verify, part 6)"),  # a new hand-out removes the score
        ("AUDIT", (ws.root / "AUDIT.md").exists() and is_made(ws, "AUDIT", plugin) and not overdue(now, FROM_OUTSIDE), again(now, FROM_OUTSIDE)),
    ]


def stages(ws):
    """Each stage is done when its check passes, not when a file exists. A stage that was made from other files than those of now is open again."""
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
    plugin = outs[0].parent.parent if outs else None
    now = results(ws, plugin)
    sourced = any(not r.get("skip") for r in read_jsonl(ws.sources_db))
    rows = [
        ("MAP", mapped, "write map.tsv (skill forge-source)"),
        ("SOURCES", sourced, "add sources (skill forge-source)"),
        ("INGEST", ws.chunks.exists() and is_made(ws, "INGEST"), "expert-forge ingest"),
        ("PACKETS", packs and check(lambda w: ("", not any(unpacked(w)) and not over_ceiling(w))), "expert-forge packets (skill forge-digest); start no worker before it passes"),
        ("DIGEST", packs and not pending(ws) and check(lambda w: check_atoms(w, save=False)), "digest packets, then expert-forge check-atoms, which names what is left (skill forge-digest)"),
        ("TOPICS", any(ws.topics.glob("*.md")) and is_made(ws, "TOPICS"), "expert-forge topics"),
        ("MERGE", check(lambda w: check_merge(w, save=False)), "merge topics, then expert-forge check-merge, which names what is left"),
    ]
    # Confirm before the merge: a merge is the expensive step, and an official page changes it.
    if all(done for _, done, _ in rows[:6]):
        open_topics = to_confirm(ws)
        if open_topics:  # counted rounds alone prove no search, so each topic that is left needs a reason, which the audit prints
            spent = (read_json(ws.loops) if ws.loops.exists() else {}).get("CONFIRM", 0) >= MAX_LOOPS
            rows[1] = ("SOURCES", False, (f"{MAX_LOOPS} rounds are spent: say for each topic where you searched and what is missing, expert-forge accept TOPIC 0 REASON: " if spent else
                                          f"confirm what only community sources say, listed in {ws.root / 'unconfirmed.md'}: add and digest one official page per topic, or expert-forge accept TOPIC 0 REASON: ")
                       + ", ".join(f"{t} ({n})" for t, n in open_topics.items()))
    # Only a finished digest says what is missing.
    if all(done for _, done, _ in rows):
        lacking = wanted(ws)
        if lacking:
            rows[1] = ("SOURCES", False, ("find sources for what is missing, or expert-forge accept TOPIC NUMBER REASON: " if not search_spent(ws) else
                                          f"{MAX_LOOPS} rounds are spent: say for each topic where you searched, expert-forge accept TOPIC 0 REASON: ") + "; ".join(lacking))
    return rows + [
        ("DRAFT", bool(outs) and check(check_draft), "plan.json, expert-forge assemble, then expert-forge check-draft (skill forge-draft)"),
        ("CHECK", bool(outs) and all(holds(now.get(name)) for name in OUTPUT_CHECKS), "expert-forge check-plugin (skill forge-verify)"),
        ("EXAM", bool(outs) and examined(ws, plugin), "examine the expert (skill forge-verify)"),
        ("AUDIT", bool(outs) and (plugin / "AUDIT.md").exists() and is_made(ws, "AUDIT", plugin) and not overdue(now, EXPECTED), again(now, EXPECTED)),
    ]


def holds(row):
    """Whether a check passed, or could not run for a reason that the audit names, on the plugin as it is now."""
    return bool(row) and not row.get("stale") and row["exit"] in NO_FAULT


def search_spent(ws):
    return (read_json(ws.loops) if ws.loops.exists() else {}).get("SOURCES", 0) >= MAX_LOOPS


def wanted(ws):
    """What the forger should look for once more: a firm source on each core topic, answers to its questions.

    After three rounds the questions rest, because the audit prints each with what is missing. A core topic without a firm source needs a reason even then.
    """
    return ([f"{t['topic']} 0: no official, standard, changelog, book or paper source" for t in unfounded(ws) if t["priority"] == "core" and not t["accepted"]]
            + [f"{q['topic']} {q['n']}: {q['question']}" for q in open_questions(ws) if q["priority"] == "core" and not q["accepted"] and not search_spent(ws)])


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

def unchecked(now, expected):
    """What no check has seen, or not as it is now."""
    return ([f"- Check never ran: {kind}." for kind in expected if kind not in now]
            + [f"- Check is out of date: {row['check']}: {row['stale']}." for kind, row in now.items() if row.get("stale") and kind not in HANDED_OUT]  # the exam and the practice have gaps of their own
            + [f"- Check did not run: {row['check']}: {row['detail']}" for row in now.values() if not row.get("stale") and row["exit"] in ("UNAVAILABLE", "TIMEOUT", "SKIPPED")])


def exam_gaps(ws, plugin):
    """What the exam and the practice left open."""
    now = results(ws, plugin)
    gaps, tried = [], now.get("exam-practice", {})
    if not passed(ws):
        gaps.append("- The expert has no valid passed exam: its competence is unproven.")
    elif not examined(ws, plugin):
        gaps.append(f"- The score of the exam does not count: {now['exam-score'].get('stale') or 'it shows no gain'}. The plugin or the questions may have changed after it.")
    if tried.get("exit") not in (0, 1):
        gaps.append("- Never tried with the plugin loaded: whether its skills start when they should, and whether it does its tasks. The exam tests knowledge.")
    elif tried.get("stale"):
        gaps.append(f"- The result of the practice does not count: {tried['stale']}. The plugin or the cases may have changed after it.")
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
    now = results(ws, plugin)
    out = [f"# Audit: {plugin_name(plugin)}", "", f"Generated by expert-forge on {time.strftime('%Y-%m-%d')} from the run records.", "",
           "## Checks", "", "| Check | Exit | Result | When |", "|---|---|---|---|"]
    out += [f"| {c['check']} | {'STALE' if c.get('stale') else c['exit']} | {c['stale'].capitalize() + '. It said: ' if c.get('stale') else ''}{str(c['detail']).replace('|', '/')} | {c['at'][:16]} |" for c in now.values()]
    out += exam_report(ws)
    if foreign(ws):  # into the workspace: the folder of somebody else's plugin stays as it is
        gaps = [f"- This plugin was not forged in this run, but examined from outside. The sources it was built from are not at hand. {UNKNOWN}", *unchecked(now, FROM_OUTSIDE), *exam_gaps(ws, plugin)]
        write_text(ws.root / "AUDIT.md", "\n".join([*out, "", "## Gaps", "", *gaps, ""]))
        stamp(ws, "AUDIT", plugin)
        return f"{ws.root / 'AUDIT.md'}: {len(now)} checks, {len(gaps)} gaps"
    left = standing(ws)
    report, atoms, chunks = read_jsonl(ws.ingest_report), list(left.values()), read_jsonl(ws.chunks)
    index = restricted(ws)[0]  # the audit ships, and a script may not copy what the experts had to put in new words
    atoms = [{**a, "text": f"{opening(a['text'], 8)} ... (not repeated: its source allows no copy)"} if copied_runs(a["text"], index) else a for a in atoms]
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
    origin, titles = {c["id"]: c["sid"] for c in chunks}, {r["sid"]: r.get("title") or r["sid"] for r in src}
    most = Counter(origin.get(a["chunk"]) for a in atoms).most_common(3)
    if most:
        out += ["", "Most statements come from: " + ", ".join(f"{told(titles.get(sid, 'a source that is gone'))} {n / len(atoms):.0%}" for sid, n in most) + "."]
    why, pairs = settled_across(ws), across(ws, list(left.values()))
    if pairs:
        out += ["", "Settings with different values in several topics, and why both can stand, as the forger judged:", "", *(f"- `{name}` ({', '.join(told)}): {why.get(one, 'NOT JUDGED')}" for one, name, told in pairs)]
    gaps = [f"- Topic without knowledge: {t['title']} ({t['priority']})" for t in topics if not count[t["topic"]]]
    left = unpacked(ws)[0] if ws.chunks.exists() else ()
    if left:
        files = sorted({f"{c['sid']}/{told(c['file'])}" for c in chunks if c["id"] in left})
        gaps.append(f"- Never digested: {len(left)} of {len(chunks)} chunks, from {', '.join(files)}")
    accepted = {r["topic"]: r["reason"] for r in read_jsonl(ws.root / "accepted.jsonl") if r["n"] == 0}
    gaps += [f"- Topic without a firm source, community knowledge only: {t['title']} ({t['priority']})" for t in unfounded(ws)]
    gaps += [f"- The search for official confirmation of {t['title']} was given up: {accepted[t['topic']]}" for t in topics if t["topic"] in accepted]
    verdicts = Counter(v for t in topics for v, *_ in compared(ws, t["topic"]).values())
    if verdicts:
        gaps.append("- Community statements that the merge compared with firm ones: " + ", ".join(f"{n} {v}" for v, n in sorted(verdicts.items())))
    unsettled = to_confirm(ws)
    gaps += [f"- No official page confirms {unsettled[t['topic']]} high-value statements on {t['title']}, and nobody has said why." for t in topics if t["topic"] in unsettled]
    texts = {a["id"]: f'"{a["text"]}"' for a in atoms}  # an id means nothing to the reader of the audit
    gaps += [f"- {'High-value statement' if a['value'] == 'high' else 'Statement'} dropped at merge: {a['text']} Reason: " + re.sub(r"\ba[0-9a-f]{8}\b", lambda m: texts.get(m.group(), m.group()), why) for a, why in high_drops(ws, {a["id"]: a for a in atoms})]
    gaps += [f"- Overruled in part at merge, the words at [...] are left out: {texts[one]} Overruled by {texts.get(other, other)}" for _, one, other, _, rest in halves(ws, {a["id"]: a for a in read_jsonl(ws.atoms)}) if rest]
    if no_news(ws):
        gaps.append("- No changelog or release notes among the sources: what changed after their versions is unknown.")
    gaps += [f"- Question {'answered in part' if q['part'] else 'without an answer'} ({q['priority']}): {q['question']} Missing: {q['missing']}" + (f" Accepted: {q['accepted']}" if q["accepted"] else "") for q in open_questions(ws)]
    pictures = [Path(r["file"]) for r in report if r["status"] == "picture"]
    if pictures:
        gaps.append(f"- Pictures, which nobody read: {len(pictures)} ({endings(pictures)})")
    gaps += [f"- File not used ({r['status']}): {told(r['file'])}: {told('; '.join(r['notes']))}" for r in report if r["status"] not in ("read", "picture")]
    gaps += [f"- How a file was read: {told(r['file'])}: {told('; '.join(r['notes']))}" for r in report if r["status"] == "read" and r["notes"]]
    gaps += [f"- Source skipped: {public(r['origin']) if r['origin'].startswith('http') else 'local file'}: {r['skip']}" for r in src if r.get("skip")]
    gaps += [f"- Left out of {r['title']}: {'; '.join(out[:20])}" + (f"; and {len(out) - 20} more" if len(out) > 20 else "") for r in src for out in [[x for x in r.get("left_out", []) if not x.endswith("made by a tool")]] if out]
    gaps += [f"- Taken for the user's own work, so its words may stand in the plugin as they are: {told(r['title'])}. Nobody checked that." for r in src if not r.get("skip") and recognise(r.get("license")) == "own"]
    gaps += [f"- Out of scope by choice: {r['pattern']}: {r['reason']}" for r in read_jsonl(ws.scope)]
    gaps += unchecked(now, EXPECTED)
    gaps += [f"- Can run code on the machine of its user, and no check judges that: {part}" for part in runs_code(plugin)]
    try:
        edited, added = beside_the_run(ws, plugin)
    except (ForgeError, OSError) as e:
        gaps.append(f"- Nobody can say which files of the plugin come from the run: {type(e).__name__}. The plan or a draft is missing or wrong.")
    else:
        gaps += [f"- Edited by hand after it was generated: {rel}. No check compares it with the statements." for rel in edited]
        gaps += [f"- Not generated by the run, so no statement stands behind it: {rel}" for rel in added]
    aliases = read_json(ws.aliases) if ws.aliases.exists() else {}
    gaps += [f"- Proposed topic left out as outside the field: {k.removeprefix('new:')}" for k, v in aliases.items() if v == OUT]
    gaps += exam_gaps(ws, plugin)
    refused = Counter(r["why"].split(":")[0] for r in read_jsonl(ws.root / "rejected.jsonl"))
    if refused:
        gaps.append(f"- Statements refused by the evidence check: {sum(refused.values())} ({'; '.join(f'{k} x{n}' for k, n in refused.most_common(4))}). "
                    "Corrected versions, if any, are among the statements kept.")
    gaps += [f"- High-value statement refused ({r['why']}) and given up: {r['reason']}" for r in read_jsonl(ws.root / "given-up.jsonl")]
    gaps += [f"- Token ceiling set to {r['ceiling'] or 'none'}: {r['reason']}" for r in read_jsonl(ws.root / "ceilings.jsonl")]
    setting, seen = read_json(ws.brief).get("classifier"), [sum(p is not None for p in {r["id"]: r["supports"] for r in read_jsonl(ws.root / name)}.values()) for name in ("classified.jsonl", "merge-classified.jsonl")]
    if setting:
        gaps.append(f"- A classifier (llm-ext profile {setting['profile']}) compared {seen[0]} statements of middle and low value with their sections and {seen[1]} merged passages with their statements, to find those that a second reader must see. Who agreed: {setting['reason']}")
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
    stamp(ws, "AUDIT", plugin)
    return f"{plugin / 'AUDIT.md'}: {len(now)} checks, {len(gaps)} gaps"
