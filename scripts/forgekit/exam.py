"""Examine the forged expert: questions with evidence, answers graded by rule and judge, gain over no plugin."""
import json
import shutil
from collections import defaultdict
from pathlib import Path

from .core import (NAME, ForgeError, norm, numbers, read_json, read_jsonl, read_map, short_hash, write_json, write_text)
from .sources import RANK

PASS_ALL = 0.85   # share of questions the expert must pass
PASS_TOPIC = 0.6  # floor for each core topic


def load(ws):
    qs = read_jsonl(ws.need(ws.exam / "questions.jsonl", "start the forge-examiner agent first"))
    if not qs:
        raise ForgeError("questions.jsonl is empty")
    return qs


def check(ws):
    """Questions must be answerable from the corpus, point at evidence, and cover every core topic."""
    atoms = {a["id"]: a for a in read_jsonl(ws.atoms)}
    topics = {t["topic"]: t["priority"] for t in read_map(ws)}
    kinds = {r["sid"]: RANK.get(r.get("kind"), 0) for r in read_jsonl(ws.sources_db)}
    chunks = {c["id"]: c["sid"] for c in read_jsonl(ws.chunks)}

    def rank(atom):
        return kinds.get(chunks.get(atom["chunk"]), 0)

    problems, seen, count = [], set(), defaultdict(int)
    for q in load(ws):
        name = q.get("id", "?")
        if not NAME.match(str(name)) or name in seen:
            problems.append(f"{name}: id missing, repeated or not kebab-case")
        seen.add(name)
        if q.get("topic") not in topics:
            problems.append(f"{name}: unknown topic {q.get('topic')}")
        count[q.get("topic")] += 1
        if not q.get("question") or not q.get("must"):
            problems.append(f"{name}: question and must are required")
        lost = [e for e in q.get("evidence", []) if e not in atoms]
        if lost or not q.get("evidence"):
            problems.append(f"{name}: evidence {'unknown: ' + ' '.join(lost) if lost else 'missing'}")
        soft = numbers(" ".join(q.get("must", []))) & set().union(*(numbers(atoms[e]["text"]) for e in q.get("evidence", []) if e in atoms), set())
        firm = set().union(*(numbers(atoms[e]["text"]) for e in q.get("evidence", []) if e in atoms and rank(atoms[e]) >= RANK["book"]), set())
        bare = numbers(" ".join(q.get("must", []))) - soft - numbers(q.get("question", ""))
        if bare:
            problems.append(f"{name}: the key demands {', '.join(sorted(bare))}, which no cited statement contains; cite one or drop the number")
        if soft - firm:
            problems.append(f"{name}: the key demands {', '.join(sorted(soft - firm))}, which only community sources give; ask for the principle")
        for m in q.get("must", []):
            if len(norm(m)) > 12 and norm(m) in norm(q.get("question", "")):
                problems.append(f"{name}: the question gives away the answer '{m[:60]}'")
    for t, p in topics.items():
        need = 2 if p == "core" else 1 if p == "common" else 0
        if count[t] < need and any(a["topic"] == t for a in atoms.values()):
            problems.append(f"topic {t} ({p}) has {count[t]} questions, needs {need}")
    return "\n".join([f"questions {len(seen)}; problems {len(problems)}", *problems[:40]]), not problems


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
    """Read aggregate-result.json. Case names carry the question id; both arms are used when present."""
    found = {}

    def number(v):
        return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None

    def walk(node):
        if isinstance(node, dict):
            name = node.get("name") or node.get("case") or node.get("caseName")
            if isinstance(name, str) and name.startswith("exam-"):
                arms = {}
                for k, v in node.items():
                    low = k.lower()
                    score = number(v) if number(v) is not None else number((v or {}).get("score", (v or {}).get("mean"))) if isinstance(v, dict) else None
                    if score is not None and "without" in low:
                        arms["baseline"] = score
                    elif score is not None and ("with" in low or low in ("score", "mean", "meanscore")):
                        arms.setdefault("expert", score)
                if "expert" in arms:
                    found[name[5:]] = arms
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(read_json(path))
    if not found:
        raise ForgeError(f"{path}: no exam cases found in this result file")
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


def score(ws, result, expert="a"):
    grades = from_eval(result) if result else from_grades(ws, expert)
    qs = {q["id"]: q for q in load(ws)}
    # Every file between the hand-out and the grades must be newer than the hand-out, or old answers would pass.
    for answered in [Path(result)] if result else [ws.exam / "grades.jsonl", *sorted(ws.exam.glob("answers-*.md"))]:
        check_lock(ws, qs, answered)
    missing = sorted(q for q in qs if "expert" not in grades.get(q, {}))
    core = {t["topic"] for t in read_map(ws) if t["priority"] == "core"}
    topic, base, both = defaultdict(list), [], []
    for qid, q in qs.items():
        g = grades.get(qid, {})
        topic[q["topic"]].append(g.get("expert", 0.0))
        # A model without the plugin has no field to stay in, so scope questions say nothing about the gain.
        if "baseline" in g and "expert" in g and not out_of_field(q):
            base.append(g["baseline"])
            both.append(g["expert"])
    total = sum(map(sum, topic.values())) / len(qs)
    weak = {t: sum(v) / len(v) for t, v in topic.items() if sum(v) / len(v) < (PASS_TOPIC if t in core else 0.5)}
    lines = [f"expert {total:.0%} of {len(qs)} questions (needs {PASS_ALL:.0%})"]
    if base:
        gain = sum(both) / len(both) - sum(base) / len(base)
        lines.append(f"baseline without the plugin {sum(base) / len(base):.0%}; gain {gain:+.0%} on {len(base)} questions")
        if gain <= 0:
            lines.append("NO GAIN: on these questions the model does as well without this plugin")
    else:
        gain = None
        lines.append("baseline not measured, so the gain is unknown")
    if missing:
        lines.append(f"not graded, counted as failed: {' '.join(missing)}")
    lines += [f"weak topic {t}: {v:.0%}" for t, v in sorted(weak.items(), key=lambda x: x[1])]
    failed = [q for q in qs if grades.get(q, {}).get("expert", 0) < 1]
    if failed:
        lines.append("failed questions: " + " ".join(failed))
    return "\n".join(lines), total >= PASS_ALL and not weak and not missing and (gain is None or gain > 0)


def sheet(ws):
    """The questions alone, for an examinee that must not see the answer key."""
    lock(ws)
    write_text(ws.exam / "sheet.md", "".join(f"## {q['id']}\n" + " ".join(q["question"].split()) + "\n\n" for q in load(ws)))
    return f"{ws.exam / 'sheet.md'}: {len(load(ws))} questions without answers"
