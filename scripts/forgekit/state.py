"""What each check and each step of a run looked at, by content, and the log of the checks.

A file time says nothing here: a copied workspace is all new, a deleted file leaves no time behind, and a file that was only touched has not changed (TRDD-H3DMLHDZ).
"""
import functools
import hashlib
import json
import re
import time
from pathlib import Path

from .core import ForgeError, append_jsonl, read_json, read_jsonl, short_hash, write_json

FOR_PEOPLE = ("README.md", "evals")  # parts of a plugin that its expert never reads
HANDED_OUT = {"exam-score": "EXAM", "exam-practice": "PRACTICE"}  # results about the plugin as it was when the cases were handed out, not when the result came in
INPUTS = {"check-atoms": ("chunks.jsonl", "map.tsv", "aliases.json", "atoms", "second-reading"),
          "check-merge": ("atoms.jsonl", "map.tsv", "merged", "drop-review.jsonl", "across.tsv", "accepted.jsonl"),
          "check-draft": ("atoms.jsonl", "map.tsv", "merged", "plan.json", "draft", "draft-review.jsonl"),
          "check-overlap": ("sources.jsonl", "chunks.jsonl", "left-runs.jsonl"),
          "exam-check": ("exam/questions.jsonl", "exam/field.jsonl", "exam/key-review.jsonl"),
          "exam-score": ("exam/questions.jsonl", "exam/field.jsonl"),
          "exam-practice": ("exam/practice.jsonl",)}
OF_PLUGIN = ("validate", "check-overlap", "skill-scanner", "steering")
TOLD = ("AUDIT.md", "exam/history.jsonl", "exam/harmless.json", "loops.json", "accepted.jsonl", "given-up.jsonl", "ceilings.jsonl", "scope.jsonl")  # what the audit repeats, besides the corpus and the results


def content(*places, aside=()):
    """One hash for the names and the contents of files and folders. What is missing counts too. `aside`: names in the top folder to leave out; `evals` anywhere."""
    total = hashlib.sha256()
    for n, place in enumerate(map(Path, places)):
        files = sorted(p for p in place.rglob("*") if p.is_file()) if place.is_dir() else [place]
        for p in files:
            inside = p.relative_to(place).parts
            if p.name == ".DS_Store" or inside and inside[0] in aside or "evals" in aside and "evals" in inside:
                continue
            total.update(f"{n}/{'/'.join(inside)}\0".encode("utf-8", "surrogateescape"))
            try:
                total.update(hashlib.sha256(p.read_bytes()).digest())
            except OSError:
                total.update(b"missing or closed")
    return total.hexdigest()[:16]


def plugin_state(plugin, *aside):
    """The plugin as it is now. AUDIT.md tells the results, so they are not about it. An examined plugin can be a checkout, with this very run in its forge folder."""
    return content(plugin, aside=(".git", "forge", "AUDIT.md", *aside))


def looked_at(ws, check, state, handed=False):
    """What a check of this name looks at, in one hash. `state` gives that of the plugin."""
    kind = check.split(" ")[0]
    own = content(*(ws.root / name for name in INPUTS[kind])) if kind in INPUTS else ""
    if kind in HANDED_OUT:
        return f"{made(ws, HANDED_OUT[kind]).get('of') if handed else state(*FOR_PEOPLE)}-{own}"
    return f"{state('evals')}-{own}" if kind in OF_PLUGIN else own


def states_of(plugin):
    return functools.lru_cache(None)(lambda *aside: plugin_state(plugin, *aside) if plugin else "none")


def log_check(ws, name, code, detail, plugin=None):
    """AUDIT.md is generated from this log, so no result can be claimed that was not measured."""
    append_jsonl(ws.checks, {"check": name, "exit": code, "detail": detail, "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "of": looked_at(ws, name, states_of(plugin), handed=True)})
    return code


def checked(ws, name, check, lines=1, plugin=None):
    """Run a check and log its first lines. One that could not run is logged too: an earlier pass must not stay on record."""
    try:
        text, ok = check()
    except Exception as e:
        reason = str(e) if isinstance(e, ForgeError) else f"{type(e).__name__}: {e}"
        reason = re.sub(r"(?<![\w.:/])/(?:[^\s:;,'\"]+/)+", "", reason.replace(f"{ws.root}/", ""))  # the audit ships: where files lie on this machine is private
        log_check(ws, name, 2, f"could not run: {reason}".split("\n")[0], plugin)
        raise
    log_check(ws, name, 0 if ok else 1, "; ".join(text.split("\n")[:lines]), plugin)
    return text, ok


def results(ws, plugin):
    """{check: its last result about the files as they are now}. If there is none, the last one of all; `stale` says why it does not count."""
    rows, state, out = {}, states_of(plugin), {}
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
