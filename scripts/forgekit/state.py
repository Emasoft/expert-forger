"""What each check and each step of a run looked at, by content, and the log of the checks.

A file time says nothing here: a copied workspace is all new, a deleted file leaves no time behind, and a file that was only touched has not changed (TRDD-H3DMLHDZ).
"""
import functools
import hashlib
import json
import os
import re
import time
from pathlib import Path

from .core import (
    ForgeError,
    append_jsonl,
    output,
    read_json,
    read_jsonl,
    short_hash,
    write_json,
)

FOR_PEOPLE = ("README.md", "evals")  # parts of a plugin that its expert never reads
HANDED_OUT = {"exam-score": "EXAM", "exam-practice": "PRACTICE"}  # results about the plugin as it was when the cases were handed out, not when the result came in
CORPUS = ("brief.json", "map.tsv", "sources.jsonl", "chunks.jsonl")
# Every file that a check opens in the workspace. tests/helper.py watches all tests and fails when one is missing here.
# exam-score names the questions only: what their keys rest on is the matter of exam-check, and the answers are what the score was taken from.
INPUTS = {"check-atoms": (*CORPUS, "aliases.json", "packets", "atoms", "atoms.jsonl", "second-reading", "rejected.jsonl", "given-up.jsonl", "scope.jsonl", "classified.jsonl"),
          "check-merge": (*CORPUS, "atoms.jsonl", "merged", "drop-review.jsonl", "drop-review", "merge-review.jsonl", "merge-review", "merge-classified.jsonl", "across.tsv", "accepted.jsonl"),
          "check-draft": (*CORPUS, "atoms.jsonl", "merged", "accepted.jsonl", "plan.json", "assembled.json", "draft", "draft-review.jsonl", "draft-review"),
          "check-overlap": ("sources.jsonl", "chunks.jsonl", "left-runs.jsonl"),
          "exam-check": (*CORPUS, "atoms.jsonl", "merged", "exam/questions.jsonl", "exam/field.jsonl", "exam/no-field.txt", "exam/key-review.jsonl", "exam/key-review", "exam/key"),
          "exam-score": ("exam/questions.jsonl", "exam/field.jsonl"),
          "exam-practice": ("exam/practice.jsonl",)}
OF_PLUGIN = ("validate", "official-validator", "check-draft", "check-overlap", "skill-scanner", "steering")  # these look at the plugin too, without AUDIT.md and the exam cases, which `audit` adds after them
TOLD = (*CORPUS, "AUDIT.md", "ingest-report.jsonl", "left-runs.jsonl", "aliases.json", "packets", "atoms.jsonl", "merged", "across.tsv", "accepted.jsonl", "rejected.jsonl", "given-up.jsonl", "ceilings.jsonl", "classified.jsonl", "merge-classified.jsonl", "scope.jsonl",
        "plan.json", "assembled.json", "draft", "loops.json", "exam/questions.jsonl", "exam/field.jsonl", "exam/no-field.txt", "exam/history.jsonl", "exam/harmless.json", "exam/scored.json", "exam/locked.json")  # what the audit repeats, besides the results


def content(*places, aside=()):
    """One hash for the names and the contents of files and folders. An empty folder is like none. `aside`: names in the top folder to leave out; `evals` anywhere."""
    total = hashlib.sha256()
    for n, place in enumerate(map(Path, places)):
        for p in [place] if place.is_file() else sorted(p for p in place.rglob("*") if p.is_file()):
            inside = p.relative_to(place).parts
            if p.name == ".DS_Store" or inside and inside[0] in aside or "evals" in aside and "evals" in inside:
                continue
            total.update(f"{n}/{'/'.join(inside)}\0".encode("utf-8", "surrogateescape"))
            try:
                total.update(hashlib.sha256(p.read_bytes()).digest())
            except OSError:
                total.update(b"closed")
    return total.hexdigest()[:16]


def plugin_state(plugin, *aside):
    """The plugin as it is now. AUDIT.md tells the results, so they are not about it. An examined plugin can be a checkout, with this very run in its forge folder,
    or an installed one: there Claude Code writes a file into .in_use for each session, and .orphaned_at when a newer version came."""
    return content(plugin, aside=(".git", ".in_use", ".orphaned_at", "forge", "AUDIT.md", *aside))


def looked_at(ws, check, state, handed=False):
    """What a check of this name looks at, in one hash. `state` gives that of the plugin."""
    kind = check.split(" ")[0]
    own = content(*(ws.root / name for name in INPUTS[kind])) if kind in INPUTS else ""
    if kind in HANDED_OUT:
        return f"{made(ws, HANDED_OUT[kind]).get('of') if handed else state(*FOR_PEOPLE)}-{own}"
    return f"{state('evals')}-{own}" if kind in OF_PLUGIN else own


def states_of(ws, plugin):
    """The hash of a plugin, or of the one that this run makes."""
    if not plugin:
        try:
            plugin = output(ws)
        except ForgeError:  # there is none yet
            pass
    return functools.lru_cache(None)(lambda *aside: plugin_state(plugin, *aside) if plugin else "none")


def log_check(ws, name, code, detail, plugin=None):
    """AUDIT.md is generated from this log, so no result can be claimed that was not measured."""
    append_jsonl(ws.checks, {"check": name, "exit": code, "detail": detail, "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "of": looked_at(ws, name, states_of(ws, plugin), handed=True)})
    return code


def checked(ws, name, check, lines=1, plugin=None):
    """Run a check and log its first lines. One that could not run is logged too: an earlier pass must not stay on record."""
    try:
        text, ok = check()
    except Exception as e:
        reason = str(e) if isinstance(e, ForgeError) else f"{type(e).__name__}: {e}"
        for root in (f"{ws.root}{os.sep}", f"{ws.root.as_posix()}/"):
            reason = reason.replace(root, "")
        reason = re.sub(r"(?<![\w.:/\\])(?:[A-Za-z]:)?[/\\]+(?:[^\s:;,'\"/\\]+[/\\]+)+", "", reason)  # the audit ships: where files lie on this machine is private
        log_check(ws, name, 2, f"could not run: {reason}".split("\n")[0], plugin)
        raise
    log_check(ws, name, 0 if ok else 1, "; ".join(text.split("\n")[:lines]), plugin)
    return text, ok


def results(ws, plugin):
    """{check: its last result about the files as they are now}. If there is none, the last one of all; `stale` says why it does not count."""
    rows, state, out = {}, states_of(ws, plugin), {}
    for row in read_jsonl(ws.checks):
        rows.setdefault(row["check"].split(" ")[0], []).append(row)
    for kind, said in rows.items():
        now = looked_at(ws, kind, state)
        why = "not about the files as they are now" if "of" in said[-1] else "an earlier version of the forger did not record what it looked at"
        out[kind] = next((r for r in reversed(said) if r.get("of") == now), {**said[-1], "stale": why})
    return out


# ---------------------------------------------------------------- what a step was made from

def used_sources(ws):
    """The sources in use, without the day on which they came in: adding the same again changes nothing."""
    return short_hash(json.dumps([{k: v for k, v in r.items() if k not in ("added", "given")} for r in read_jsonl(ws.sources_db) if not r.get("skip")], sort_keys=True), 16)


def made_from(ws, step, plugin=None):
    if step == "INGEST":
        return used_sources(ws)
    if step == "TOPICS":
        return f"{content(ws.atoms, ws.map)}-{used_sources(ws)}"
    if step == "AUDIT":  # a check that ran again and said the same is no news
        said = [[r["check"], r["exit"], r["detail"], r.get("stale")] for r in results(ws, plugin).values()]
        return f"{plugin_state(plugin)}-{content(plugin / 'AUDIT.md', *(ws.root / name for name in TOLD))}-{short_hash(json.dumps(said), 16)}"
    return plugin_state(plugin, *FOR_PEOPLE)  # EXAM and PRACTICE: the plugin that was handed out


def made(ws, step):
    path = ws.root / "made.json"
    return (read_json(path) if path.exists() else {}).get(step, {})


def stamp(ws, step, plugin=None, **more):
    """Remember what a step was made from. Its day stays while that stays the same."""
    path, of, before = ws.root / "made.json", made_from(ws, step, plugin), made(ws, step)
    write_json(path, {**(read_json(path) if path.exists() else {}), step: {"of": of, "on": before["on"] if before.get("of") == of else time.strftime("%Y-%m-%d"), **more}})


def is_made(ws, step, plugin=None):
    return made(ws, step).get("of") == made_from(ws, step, plugin)
