"""A second opinion on statements and merged passages that nobody would read again, from a classifier behind `llm-ext`. Optional, and off until the user agrees.

Which statements of middle and low value go to a second reader is decided by the signs of a changed meaning (`doubts`). In a trial with 60 altered or
wrong statements among 334 right ones they caught 36, and a classifier that compares each statement with its section caught 23 more, for one cent
(TRDD-YNAHMXVD). It only sends statements to a reader: it stands in for none, because it missed the one real mistake of that trial. A missing answer
is no yes, and such a statement goes on as it does without a classifier. No key and no name of a model is kept here.

With merged passages it did better: of 60 altered ones the script caught 25, the classifier 24 more, and none of 525 honest ones (TRDD-5V5GPHSI).
"""
import json
import shutil
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

from .core import ForgeError, append_jsonl, read_json, read_jsonl, write_json

LEAST = 0.9  # support below this is a doubt; fixed on one set of statements and confirmed on another
BENT = 0.5  # the same for a merged passage: fixed before the trial, in which the lowest of 525 honest passages had 0.58
TOGETHER = 20  # statements of one section in one question: the answers were the same as one by one, in a quarter of the calls
AT_ONCE, PATIENCE, BUDGET = 6, 300, "0.05"  # calls side by side, seconds and dollars for one call


def choose(ws, profile, reason, without):
    """Switch the classifier on, with who agreed to it, or off."""
    brief = read_json(ws.brief)
    if profile == "off":
        write_json(ws.brief, {k: v for k, v in brief.items() if k != "classifier"})
        return "no classifier: the signs of the script alone decide what is read again"
    if not reason or not reason.strip():
        raise ForgeError("say who agreed that statements, their sections and merged passages go to the service behind this profile; the audit repeats it")
    if not shutil.which("llm-ext"):
        raise ForgeError("the classifier is reached through llm-ext, and that is not installed")
    unknown = set(without) - {s["sid"] for s in read_jsonl(ws.sources_db)}
    if unknown:
        raise ForgeError(f"no such source: {' '.join(sorted(unknown))}")
    write_json(ws.brief, {**brief, "classifier": {"profile": profile, "reason": reason.strip(), "without": sorted(without)}})
    return (f"check-atoms now sends the statements of middle and low value without a doubt, each with its section, and check-merge the merged passages without a doubt, each with its statements, to the service behind the llm-ext profile {profile}. "
            f"A local profile keeps them on this machine. Never sent: {', '.join(sorted(without)) or 'nothing is excluded (--without SID)'}")


def ask(profile, evidence, rows):
    """{id of a text: support from 0 to 1}, or why there is no answer."""
    given = json.dumps({"claims": [{"id": a["id"], "text": a["text"]} for a in rows], "evidence": [{"id": "section", "text": evidence}]}, ensure_ascii=False)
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
    """What the classifier says of statements and their sections, as `compare` gives it."""
    setting, groups = read_json(ws.brief).get("classifier"), defaultdict(list)
    for a in rows if setting else ():
        if chunks[a["chunk"]]["sid"] not in setting["without"]:
            groups[chunks[a["chunk"]]["text"]].append(a)
    return compare(ws.root / "classified.jsonl", setting, groups, save, ("statements", "sections", "check-atoms", LEAST))


def of_passages(ws, units, atoms, save):
    """The same for merged passages and the statements that their marks name. `units`: {id: (passage, ids of statements)}."""
    setting, groups = read_json(ws.brief).get("classifier"), defaultdict(list)
    source = {c["id"]: c["sid"] for c in read_jsonl(ws.chunks)} if setting else {}
    for one, (text, ids) in units.items() if setting else ():
        if not {source.get(atoms[i]["chunk"]) for i in ids} & {None, *setting["without"]}:
            groups["\n".join(atoms[i]["text"] for i in sorted(ids))].append({"id": one, "text": text})
    return compare(ws.root / "merge-classified.jsonl", setting, groups, save, ("merged passages", "statements", "check-merge", BENT))


def compare(path, setting, groups, save, words):
    """({id: support}, lines for the user, whether all were asked) for `groups`, {evidence: texts that rest on it}.

    Each text is asked about once, and its answer kept in `path`; one without an answer is asked about again at the next check.
    """
    if not setting:
        return {}, [], True
    (what, beside, command, least), profile, out, todo = words, setting["profile"], {}, defaultdict(list)
    known = {r["id"]: r["supports"] for r in read_jsonl(path) if r["profile"] == profile}
    for evidence, rows in groups.items():
        for a in rows:
            if known.get(a["id"]) is not None:
                out[a["id"]] = known[a["id"]]
            elif save or a["id"] not in known:
                todo[evidence].append(a)
    waiting = sum(map(len, todo.values()))
    if not waiting:
        return out, [], True
    if not save:
        return out, [f"{waiting} {what} wait for the classifier; run expert-forge {command}"], False
    parts = [(evidence, mine[i:i + TOGETHER]) for evidence, mine in todo.items() for i in range(0, len(mine), TOGETHER)]

    def answer(part):
        return ask(profile, *part)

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
    return out, [f"classifier ({profile}): {waiting - none} {what} compared with their {beside}, {sum(p < least for p in out.values())} with little support"
                 + (f"; no answer for {none} ({why}): they go on as without a classifier" if none else "")], True
