"""A second opinion on statements that nobody would read again, from a classifier behind `llm-ext`. Optional, and off until the user agrees.

Which statements of middle and low value go to a second reader is decided by the signs of a changed meaning (`doubts`). In a trial with 60 altered or
wrong statements among 334 right ones they caught 36, and a classifier that compares each statement with its section caught 23 more, for one cent
(TRDD-YNAHMXVD). It only sends statements to a reader: it stands in for none, because it missed the one real mistake of that trial. A missing answer
is no yes, and such a statement goes on as it does without a classifier. No key and no name of a model is kept here.
"""
import json
import shutil
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

from .core import ForgeError, append_jsonl, read_json, read_jsonl, write_json

LEAST = 0.9  # support below this is a doubt; fixed on one set of statements and confirmed on another
TOGETHER = 20  # statements of one section in one question: the answers were the same as one by one, in a quarter of the calls
AT_ONCE, PATIENCE, BUDGET = 6, 300, "0.05"  # calls side by side, seconds and dollars for one call


def choose(ws, profile, reason, without):
    """Switch the classifier on, with who agreed to it, or off."""
    brief = read_json(ws.brief)
    if profile == "off":
        write_json(ws.brief, {k: v for k, v in brief.items() if k != "classifier"})
        return "no classifier: the signs of the script alone decide what is read again"
    if not reason or not reason.strip():
        raise ForgeError("say who agreed that statements and their sections go to the service behind this profile; the audit repeats it")
    if not shutil.which("llm-ext"):
        raise ForgeError("the classifier is reached through llm-ext, and that is not installed")
    unknown = set(without) - {s["sid"] for s in read_jsonl(ws.sources_db)}
    if unknown:
        raise ForgeError(f"no such source: {' '.join(sorted(unknown))}")
    write_json(ws.brief, {**brief, "classifier": {"profile": profile, "reason": reason.strip(), "without": sorted(without)}})
    return (f"check-atoms now sends the statements of middle and low value without a doubt, each with its section, to the service behind the llm-ext profile {profile}. "
            f"A local profile keeps them on this machine. Never sent: {', '.join(sorted(without)) or 'nothing is excluded (--without SID)'}")


def ask(profile, section, rows):
    """{statement: support from 0 to 1}, or why there is no answer."""
    given = json.dumps({"claims": [{"id": a["id"], "text": a["text"]} for a in rows], "evidence": [{"id": "section", "text": section}]}, ensure_ascii=False)
    try:
        r = subprocess.run(["llm-ext", "classify", "verify", "--profile", profile, "--json", "--max_budget", BUDGET], input=given, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=PATIENCE, check=False)
    except subprocess.TimeoutExpired:
        return f"no answer in {PATIENCE} seconds"
    except OSError as e:
        return f"llm-ext: {e.strerror or e}"
    try:
        found = json.loads(r.stdout[r.stdout.index("{"):r.stdout.rindex("}") + 1])["decision"]["results"]
        out = {row["id"]: row["probabilities"]["supports"] for row in found}
        if out.keys() != {a["id"] for a in rows} or not all(isinstance(p, (int, float)) and not isinstance(p, bool) and 0 <= p <= 1 for p in out.values()):
            return "an answer of another shape"
        return out
    except (ValueError, KeyError, TypeError, AttributeError):
        return ((r.stderr or r.stdout).strip().split("\n")[-1] or f"llm-ext ended with {r.returncode}")[:160]


def opinions(ws, rows, chunks, save):
    """({statement: support}, lines for the user, whether all were asked). Each statement is asked about once; one without an answer again at the next check."""
    setting = read_json(ws.brief).get("classifier")
    if not setting:
        return {}, [], True
    profile, path, out, todo = setting["profile"], ws.root / "classified.jsonl", {}, defaultdict(list)
    known = {r["id"]: r["supports"] for r in read_jsonl(path) if r["profile"] == profile}
    for a in rows:
        if chunks[a["chunk"]]["sid"] in setting["without"]:
            continue
        if known.get(a["id"]) is not None:
            out[a["id"]] = known[a["id"]]
        elif save or a["id"] not in known:
            todo[a["chunk"]].append(a)
    waiting = sum(map(len, todo.values()))
    if not waiting:
        return out, [], True
    if not save:
        return out, [f"{waiting} statements wait for the classifier; run expert-forge check-atoms"], False
    parts = [(cid, mine[i:i + TOGETHER]) for cid, mine in todo.items() for i in range(0, len(mine), TOGETHER)]

    def answer(part):
        return ask(profile, chunks[part[0]]["text"], part[1])

    said = [answer(parts[0])]  # one alone: if the service is not there, the others need not wait for it too
    if isinstance(said[0], dict):
        with ThreadPoolExecutor(AT_ONCE) as pool:
            said += pool.map(answer, parts[1:])
    none = 0
    for (_, mine), got in zip(parts, [*said, *[said[0]] * (len(parts) - len(said))]):
        for a in mine:
            supports = got.get(a["id"]) if isinstance(got, dict) else None
            none += supports is None
            append_jsonl(path, {"id": a["id"], "profile": profile, "supports": supports})
            if supports is not None:
                out[a["id"]] = supports
    why = next((s for s in said if isinstance(s, str)), "")
    return out, [f"classifier ({profile}): {waiting - none} statements compared with their sections, {sum(p < LEAST for p in out.values())} with little support"
                 + (f"; no answer for {none} ({why}): they go on as without a classifier" if none else "")], True
