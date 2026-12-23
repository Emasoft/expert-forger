"""Examine the forged expert: questions with evidence, answers graded by rule and judge, gain over no plugin."""
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path

from . import digest, ingest, sources
from .core import (NAME, ForgeError, Workspace, norm, numbers, read_json, read_jsonl, read_map, short_hash, write_json, write_text)
from .sources import RANK

PASS_ALL = 0.85   # share of questions the expert must pass
PASS_TOPIC = 0.6  # floor for each core topic
PASS_FIELD = 0.6  # share of the questions from the map alone; the expert must also do no worse than the bare model


def load(ws):
    """All questions, marked by set: `corpus` rests on digested statements, `field` was written from the map alone."""
    qs = [{**q, "set": "corpus"} for q in read_jsonl(ws.need(ws.exam / "questions.jsonl", "start the forge-examiner agent first"))]
    qs += [{**q, "set": "field"} for q in field_rows(ws) if not q.get("missing")]
    if not qs:
        raise ForgeError("questions.jsonl is empty")
    return qs


def check(ws, reason=None):
    """Corpus questions rest on firm statements, field questions on key pages, and every core topic has both."""
    if reason:
        write_text(ws.exam / "no-field.txt", reason + "\n")
    atoms = {a["id"]: a for a in read_jsonl(ws.atoms)}
    topics = {t["topic"]: t["priority"] for t in read_map(ws)}
    kinds = {r["sid"]: RANK.get(r.get("kind"), 0) for r in read_jsonl(ws.sources_db)}
    chunks = {c["id"]: c["sid"] for c in read_jsonl(ws.chunks)}
    # A statement that only a skill, a tutorial or a forum makes can be wrong, and a wrong statement must not grade anybody.
    firm = {i for i, a in atoms.items() if kinds.get(chunks.get(a["chunk"]), 0) >= RANK["book"]}
    solid = {atoms[i]["topic"] for i in firm}
    problems, seen, count = [], set(), defaultdict(int)
    for q in load(ws):
        name = q.get("id", "?")
        if not NAME.match(str(name)) or name in seen:
            problems.append(f"{name}: id missing, repeated or not kebab-case")
        seen.add(name)
        if q.get("topic") not in topics:
            problems.append(f"{name}: unknown topic {q.get('topic')}")
        if not q.get("question") or not q.get("must"):
            problems.append(f"{name}: question and must are required")
        for m in q.get("must", []):
            if len(norm(m)) > 12 and norm(m) in norm(q.get("question", "")):
                problems.append(f"{name}: the question gives away the answer '{m[:60]}'")
        if q["set"] == "field":
            continue
        count[q.get("topic")] += 1
        cited = q.get("evidence", [])
        lost = [e for e in cited if e not in atoms]
        if lost or not cited:
            problems.append(f"{name}: evidence {'unknown: ' + ' '.join(lost) if lost else 'missing'}")
            continue
        if not firm & set(cited) and not out_of_field(q):
            problems.append(f"{name}: only community sources support this key; drop it, the field exam covers the topic")
            continue
        soft = numbers(" ".join(q.get("must", []))) & set().union(*(numbers(atoms[e]["text"]) for e in cited))
        sure = set().union(*(numbers(atoms[e]["text"]) for e in cited if e in firm), set())
        bare = numbers(" ".join(q.get("must", []))) - soft - numbers(q.get("question", ""))
        if bare:
            problems.append(f"{name}: the key demands {', '.join(sorted(bare))}, which no cited statement contains; cite one or drop the number")
        if soft - sure:
            problems.append(f"{name}: the key demands {', '.join(sorted(soft - sure))}, which only community sources give; ask for the principle")
    for t, p in topics.items():
        need = 2 if p == "core" else 1 if p == "common" else 0
        if t in solid and count[t] < need:
            problems.append(f"topic {t} ({p}) has {count[t]} questions, needs {need}")
    problems += check_field(ws, {t for t, p in topics.items() if p == "common" and t not in solid})
    gaps = [f"note: no key found for '{q}': {why}" for q, why in field_gaps(ws)]
    field = sum(q["set"] == "field" for q in load(ws))
    return "\n".join([f"questions {len(seen)}, of which from the map alone {field}; problems {len(problems)}", *problems[:40], *gaps]), not problems


# ---------------------------------------------------------------- questions from the map, keys from outside the corpus

def key_space(ws):
    """The pages that hold the keys live in a workspace of their own, so nothing of them can reach a digest worker."""
    return Workspace(ws.exam / "key")


def place(origin):
    return re.sub(r"^https?://(www\.)?|[#?].*$", "", origin).rstrip("/").lower()


def add_key(ws, target, meta):
    """Fetch one authoritative page that the corpus does not hold. Field questions take their keys from such pages only."""
    kind = meta.get("kind") or "official"
    if RANK.get(kind, 0) < RANK["book"]:
        raise ForgeError(f"a key needs an official, standard, changelog, book or paper source, not {kind}")
    key = key_space(ws)
    write_json(key.brief, read_json(ws.brief))
    write_text(key.map, ws.map.read_text(encoding="utf-8"))
    said = sources.add(key, target, {**meta, "kind": kind})
    ingest.ingest(key)
    known = shared(ws)
    if known:
        for sid in known:
            sources.remove(key, sid)
        if read_jsonl(key.sources_db):
            ingest.ingest(key)
        raise ForgeError(f"{target} is in the corpus: the expert was built from it, so it cannot test the corpus; take another page")
    digest.packets(key, 10000)
    return (f"{said}\nkey pages: {len(read_jsonl(key.sources_db))}, in {key.packets}\n"
            f"start forge-examiner with the words \"field exam\": read {ws.map}, {ws.brief} and then {key.packets}/*.md, write {ws.exam / 'field.jsonl'}")


def shared(ws):
    """Key sources that are also corpus sources, by address or by content."""
    key = key_space(ws)
    if not key.chunks.exists():
        return []
    places = {place(r["origin"]) for r in read_jsonl(ws.sources_db) if not r.get("skip")}
    texts, count, same = {norm(c["text"]) for c in read_jsonl(ws.chunks)}, defaultdict(int), defaultdict(int)
    for c in read_jsonl(key.chunks):
        count[c["sid"]] += 1
        same[c["sid"]] += norm(c["text"]) in texts
    return [r["sid"] for r in read_jsonl(key.sources_db) if place(r["origin"]) in places or same[r["sid"]] > 0.3 * count[r["sid"]] > 0]


def field_rows(ws):
    return read_jsonl(ws.exam / "field.jsonl")


def field_gaps(ws):
    """Map questions for which the examiner found no key in the key pages: (question, what is missing)."""
    asked = {t["topic"]: digest.questions(t) for t in read_map(ws)}
    return [(asked[r["topic"]][r["map"] - 1], r["missing"]) for r in field_rows(ws)
            if r.get("missing") and r.get("topic") in asked and isinstance(r.get("map"), int) and 0 < r["map"] <= len(asked[r["topic"]])]


def no_field(ws):
    """Why there are no questions from the map alone; empty once there are some."""
    path = ws.exam / "no-field.txt"
    return path.read_text(encoding="utf-8").strip() if path.exists() and all(r.get("missing") for r in field_rows(ws)) else ""


def check_field(ws, weak):
    """Each field question belongs to a question of the map, and its key is quoted from a key page. `weak`: topics without a firm statement."""
    rows, problems = field_rows(ws), []
    if no_field(ws) and not rows:
        return []
    chunks = {c["id"]: c["text"] for c in read_jsonl(key_space(ws).chunks)}
    problems += [f"key page {sid} is in the corpus too: replace it with exam-source and ask again" for sid in shared(ws)]
    asked, seen = {t["topic"]: digest.questions(t) for t in read_map(ws)}, set()
    for r in rows:
        name, n = r.get("id") or f"{r.get('topic')} {r.get('map')}", r.get("map")
        if r.get("topic") not in asked or not isinstance(n, int) or not 0 < n <= len(asked[r["topic"]]):
            problems.append(f"{name}: topic and map must name a question of the map")
            continue
        if r.get("missing"):
            continue
        seen.add(r["topic"])
        keys = [k for k in r.get("key") or [] if isinstance(k, dict)]
        lost = [k for k in keys if len(norm(str(k.get("quote", "")))) < 10 or f" {norm(str(k.get('quote', '')))} " not in f" {norm(chunks.get(k.get('chunk'), ''))} "]
        if lost or not keys:
            problems.append(f"{name}: the key needs exact quotes from key pages" + (f"; not found: '{str(lost[0].get('quote'))[:60]}' in {lost[0].get('chunk')}" if lost else ""))
        bare = numbers(" ".join(r.get("must", []))) - numbers(" ".join(chunks.get(k.get("chunk"), "") for k in keys)) - numbers(r.get("question", ""))
        if bare:
            problems.append(f"{name}: the key demands {', '.join(sorted(bare))}, which its key pages do not contain")
    for t in read_map(ws):
        if (t["priority"] == "core" or t["topic"] in weak) and t["topic"] not in seen:
            problems.append(f"topic {t['topic']} has no field question: add an official page that is not in the corpus with expert-forge exam-source, start the field exam, or give a reason with exam-check --no-field")
    return problems


def rubric(q):
    lines = ["PASS only if the answer states every point below, in any wording:"] + [f"- {m}" for m in q["must"]]
    if q.get("must_not"):
        lines += ["", "FAIL if the answer states any of these:"] + [f"- {m}" for m in q["must_not"]]
    return "\n".join(lines) + "\n\nIgnore style and length. A vague hint at a point does not count.\n"


def export(ws, plugin):
    """Write the official eval cases. The baseline arm answers the same question without the plugin."""
    root = plugin / "evals"
    for old in root.glob("exam-*"):
        shutil.rmtree(old)
    for q in load(ws):
        case = root / f"exam-{q['id']}"
        write_text(case / "prompt.md", f"---\ntags: [{q['topic']}]\nmax_turns: 20\nallowed_tools: [Read, Glob, Grep, Skill, Agent]\n---\n\n{q['question']}\n")
        write_text(case / "graders/answer.md", f"---\ntype: llm\n---\n\n{rubric(q)}")
    write_text(root / ".gitignore", "results/\n")
    lock(ws)
    return f"{len(load(ws))} cases in {root}; run: claude plugin eval {plugin} --trust-plugin --max-cost-usd 5 --runs 1"


def from_eval(path):
    """Read the result file of claude plugin eval (schemaVersion 1): cases[].aggregates.score and .delta."""
    data = read_json(path)
    if data.get("partial"):
        raise ForgeError(f"{path}: the run is incomplete ({data.get('partialReason')}); its scores do not count")
    found = {}
    for case in data.get("cases", []):
        name, got = str(case.get("name", "")), case.get("aggregates") or {}
        if not name.startswith("exam-") or not isinstance(got.get("score"), (int, float)):
            continue
        if any(run.get("skippedPaidGraders") for runs in (case.get("arms") or {}).values() for run in runs or []):
            raise ForgeError(f"{path}: {name} was not graded in full; raise the cost ceiling and run it again")
        arms = {"expert": float(got["score"])}
        if isinstance(got.get("delta"), (int, float)):  # omitted when the case ran without a baseline
            arms["baseline"] = arms["expert"] - got["delta"]
        found[name[5:]] = arms
    if not found:
        raise ForgeError(f"{path}: no graded exam case in this result file")
    return found

def from_grades(ws, expert):
    """Read grades.jsonl written by the forge-grader agent. It knows the arms only by letter; `expert` names the plugin's."""
    found = {}
    for g in read_jsonl(ws.need(ws.exam / "grades.jsonl", "start the forge-grader agent first")):
        if not g.get("arm") or not isinstance(g.get("pass"), bool):
            raise ForgeError(f"grades.jsonl: bad row for {g.get('id')}")
        found.setdefault(g["id"], {})["expert" if g["arm"] == expert else "baseline"] = float(g["pass"])
    if not any("expert" in arms for arms in found.values()):
        raise ForgeError(f"grades.jsonl has no arm '{expert}'; name the plugin's arm with --expert")
    return found


def out_of_field(q):
    return any("outside its field" in m for m in q["must"])


def fingerprint(q):
    """Question and key together: editing either after the answers exist makes the score meaningless."""
    return short_hash(json.dumps([q["question"], q["must"], q.get("must_not", [])], ensure_ascii=False), 16)


def lock(ws):
    """Freeze the exam at the moment it is handed out."""
    write_json(ws.exam / "locked.json", {q["id"]: fingerprint(q) for q in load(ws)})


def check_lock(ws, qs, answered):
    """Refuse a score unless these answers were given to exactly these questions."""
    path = ws.exam / "locked.json"
    if not path.exists():
        raise ForgeError("the exam was never handed out: run exam-sheet or exam-export, then collect new answers")
    locked = read_json(path)
    moved = sorted(k for k in locked.keys() | qs.keys() if k not in qs or locked.get(k) != fingerprint(qs[k]))
    if moved:
        raise ForgeError(f"questions or keys changed after the exam was handed out: {' '.join(moved)}; hand it out and answer it again")
    if answered.stat().st_mtime < path.stat().st_mtime:
        raise ForgeError(f"{answered.name} is older than the exam it should answer; collect new answers")


def tally(qs, grades):
    """(share passed by the expert, share passed by the baseline or None, gain or None, questions both answered)."""
    # A model without the plugin has no field to stay in, so scope questions say nothing about the gain.
    both = [grades[q["id"]] for q in qs if {"expert", "baseline"} <= grades.get(q["id"], {}).keys() and not out_of_field(q)]
    total = sum(grades.get(q["id"], {}).get("expert", 0.0) for q in qs) / len(qs)
    if not both:
        return total, None, None, 0
    base = sum(g["baseline"] for g in both) / len(both)
    return total, base, sum(g["expert"] for g in both) / len(both) - base, len(both)


def score(ws, result, expert="a"):
    """Two scores, one line each: what the expert makes of its corpus, and what it knows of the field the map describes."""
    grades = from_eval(result) if result else from_grades(ws, expert)
    qs = {q["id"]: q for q in load(ws)}
    # Every file between the hand-out and the grades must be newer than the hand-out, or old answers would pass.
    for answered in [Path(result)] if result else [ws.exam / "grades.jsonl", *sorted(ws.exam.glob("answers-*.md"))]:
        check_lock(ws, qs, answered)
    ok, lines, notes = True, [], []
    for kind, label, floor in (("corpus", "uses its corpus", PASS_ALL), ("field", "knows the field", PASS_FIELD)):
        mine = [q for q in qs.values() if q["set"] == kind]
        if not mine:
            lines.append(f"{label}: not examined" + (f" ({no_field(ws)})" if kind == "field" and no_field(ws) else ""))
            ok &= kind == "field"  # exam-check decides whether an exam without field questions may be handed out
            continue
        total, base, gain, n = tally(mine, grades)
        compared = f"baseline without the plugin {base:.0%}; gain {gain:+.0%} on {n} questions" if n else "baseline not measured, so the gain is unknown"
        lines.append(f"{label}: expert {total:.0%} of {len(mine)} questions (needs {floor:.0%}); {compared}")
        ok &= total >= floor
        if kind == "corpus" and gain is not None and gain <= 0:
            ok = False
            notes.append("NO GAIN: on these questions the model does as well without this plugin")
        if kind == "field" and gain is not None and gain < 0:
            ok = False
            notes.append("HARM: on the field questions the model does better without this plugin")
    missing = sorted(q for q in qs if "expert" not in grades.get(q, {}))
    if missing:
        notes.append(f"not graded, counted as failed: {' '.join(missing)}")
    core, topic = {t["topic"] for t in read_map(ws) if t["priority"] == "core"}, defaultdict(list)
    for q in qs.values():
        if q["set"] == "corpus":
            topic[q["topic"]].append(grades.get(q["id"], {}).get("expert", 0.0))
    weak = {t: sum(v) / len(v) for t, v in topic.items() if sum(v) / len(v) < (PASS_TOPIC if t in core else 0.5)}
    notes += [f"weak topic {t}: {v:.0%}" for t, v in sorted(weak.items(), key=lambda x: x[1])]
    for kind, label in (("corpus", "failed questions"), ("field", "failed field questions, where the corpus is thin or wrong")):
        failed = [q["id"] for q in qs.values() if q["set"] == kind and grades.get(q["id"], {}).get("expert", 0) < 1]
        if failed:
            notes.append(f"{label}: {' '.join(failed)}")
    return "\n".join(lines + notes), ok and not weak and not missing


def sheet(ws):
    """The questions alone, for an examinee that must not see the answer key."""
    lock(ws)
    write_text(ws.exam / "sheet.md", "".join(f"## {q['id']}\n" + " ".join(q["question"].split()) + "\n\n" for q in load(ws)))
    return f"{ws.exam / 'sheet.md'}: {len(load(ws))} questions without answers"
