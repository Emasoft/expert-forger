"""What has changed in the sources of a finished run. Everything is fetched into a temporary run, so nothing here is written and no model is asked (TRDD-Y5HUMDX0)."""
import filecmp
import glob
import json
import re
import shutil
import tempfile
from collections import defaultdict
from pathlib import Path

from . import sources
from .convert import convert
from .core import ForgeError, Workspace, norm, read_jsonl


def fetched(there, row, held):
    """The folder with this source as it is now, in the run `there`. Only files that the corpus holds are taken from a repository."""
    meta = {"license": row["license"], "kind": row["kind"]}  # the licence as it was judged, or a doubtful one would end the look
    repo = re.match(r"https://github\.com/([^/]+/[^/]+?)(?:/tree/[0-9a-f]{40}/(.+))?$", row["origin"]) if row.get("commit") else None
    if repo:
        sources.add_github(there, repo[1], repo[2], [glob.escape(f) for f in held], meta)
    else:
        sources.add(there, row["origin"], meta)
    now = read_jsonl(there.sources_db)[-1]
    if now.get("skip"):
        raise ForgeError(now["skip"])
    return there.sources / now["sid"]


def text_of(path):
    return f" {norm(convert(path)[0])} "


def changed(ws):
    """(report, whether every source could be looked at and none has changed)."""
    rows = [r for r in read_jsonl(ws.need(ws.sources_db, "run expert-forge init first")) if not r.get("skip")]
    chunk = {c["id"]: c for c in read_jsonl(ws.chunks)}
    rests = defaultdict(list)
    for a in read_jsonl(ws.atoms):
        if a["chunk"] in chunk:
            rests[chunk[a["chunk"]]["sid"], chunk[a["chunk"]]["file"]].append(a)
    lines, moved, closed, hit = [], 0, 0, set()
    for row in rows:
        name = f"{row['sid']} {sources.told(row['title'])}"
        home = ws.sources / row["sid"]
        held = sorted(p.relative_to(home).as_posix() for p in home.rglob("*") if p.is_file())
        try:
            with tempfile.TemporaryDirectory() as tmp:
                there = Workspace(Path(tmp) / "look")
                there.root.mkdir()
                shutil.copyfile(ws.brief, there.brief)
                new, gone, other, lost = fetched(there, row, held), [], [], []
                for f in held:
                    if not (new / f).is_file():
                        gone.append(f)
                        lost += rests[row["sid"], f]
                    elif not filecmp.cmp(home / f, new / f, shallow=False):
                        old, text = text_of(home / f), text_of(new / f)
                        if old == text:  # a page gets another stylesheet with each release of its site
                            continue
                        other.append(f)
                        # Both are read in the same way here, so what this way cannot find in either, such as a scan in another language, is not called lost.
                        lost += [a for a in rests[row["sid"], f] for quote in [f" {norm(a['quote'])} "] if quote in old and quote not in text]
        except Exception as e:  # one source that cannot be read must not end the look at the others
            closed += 1
            lines.append(f"NOT SEEN {name}: {sources.told(e, 200)}")
            continue
        if not gone and not other:
            continue
        moved += 1
        lines.append(f"CHANGED {name}: {len(other)} files changed, {len(gone)} gone; {len(lost)} of {sum(len(rests[row['sid'], f]) for f in held)} statements have lost their quote")
        lines += [f"  gone: {sources.told(f)}" for f in gone[:5]]
        lines += [f"  {a['id']} ({a['topic']}): {sources.told(a['text'], 160)}" for a in lost[:20]] + [f"  and {len(lost) - 20} more"] * (len(lost) > 20)
        hit |= {a["topic"] for a in lost}
        lines.append(f"  to take it over: expert-forge {again(row)}, then ingest and follow status")
    lines.insert(0, f"sources {len(rows)}: as before {len(rows) - moved - closed}, changed {moved}, not seen {closed}" + (f"; topics concerned: {', '.join(sorted(hit))}" if hit else ""))
    return "\n".join(lines), not moved and not closed


def again(row):
    """The command that reads this source afresh. Its --include patterns are not on record, so the user must give them again."""
    repo = re.match(r"https://github\.com/([^/]+/[^/]+?)(?:/tree/[0-9a-f]{40}/(.+))?$", row["origin"]) if row.get("commit") else None
    if not repo:
        return f"add {json.dumps(sources.told(row['origin']), ensure_ascii=False)}"
    return f"add-github {repo[1]}" + (f" --path {json.dumps(sources.told(repo[2]))}" if repo[2] else "") + (" with the same --include as then" if any("--include" in x for x in row.get("left_out", [])) else "")
