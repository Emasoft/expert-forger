"""Workspace layout, JSONL files, text normalisation, token estimates and the check log."""
import functools
import hashlib
import json
import os
import re
import tempfile
import unicodedata
import zlib
from pathlib import Path


class ForgeError(Exception):
    """A problem the caller must fix. The CLI prints it and exits 2."""


NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NUMBER = re.compile(r"\d+(?:[.,:]\d+)*")


class Workspace:
    """One forge run. Every artifact has one fixed place, so a run can be resumed from its files."""

    def __init__(self, root):
        self.root = Path(root)
        self.brief = self.root / "brief.json"
        self.map = self.root / "map.tsv"
        self.aliases = self.root / "aliases.json"
        self.sources = self.root / "sources"
        self.sources_db = self.root / "sources.jsonl"
        self.chunks = self.root / "chunks.jsonl"
        self.left_runs = self.root / "left-runs.jsonl"
        self.ingest_report = self.root / "ingest-report.jsonl"
        self.gate_report = self.root / "gate-report.jsonl"
        self.scope = self.root / "scope.jsonl"
        self.packets = self.root / "packets"
        self.atom_files = self.root / "atoms"
        self.atoms = self.root / "atoms.jsonl"
        self.topics = self.root / "topics"
        self.merged = self.root / "merged"
        self.plan = self.root / "plan.json"
        self.exam = self.root / "exam"
        self.out = self.root / "out"
        self.checks = self.root / "checks.jsonl"
        self.loops = self.root / "loops.json"

    def need(self, path, hint):
        if not path.exists():
            raise ForgeError(f"{path} not found; {hint}")
        return path

    def rel(self, path):
        try:
            return Path(path).relative_to(self.root).as_posix()
        except ValueError:
            return str(path)


def find_workspace(given):
    """Explicit path, then EXPERT_FORGE_WS, then the only workspace under ./forge."""
    if given:
        return Workspace(given)
    env = os.environ.get("EXPERT_FORGE_WS")
    if env:
        return Workspace(env)
    found = sorted(p.parent for p in Path("forge").glob("*/brief.json")) if Path("forge").is_dir() else []
    if len(found) == 1:
        return Workspace(found[0])
    if not found:
        raise ForgeError("no workspace under ./forge; start with /expert-forger:forge <subject>, or: expert-forge init <name> --subject '...'")
    raise ForgeError("several workspaces, pass -w: " + ", ".join(p.as_posix() for p in found))


def write_text(path, text):
    """Write through a temporary file, so an interrupted run never leaves half an artifact."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:  # the same bytes on Windows: files are compared by their hash
        fh.write(text)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def read_json(path):
    try:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ForgeError(f"{path}: {e}") from e
    if not isinstance(value, dict):
        raise ForgeError(f"{path} must hold an object")
    return value


def foreign(ws):
    """The finished plugin that this workspace only examines (`init --examine`), or None in a run that forges one."""
    given = read_json(ws.brief).get("examines") if ws.brief.exists() else None
    if given and not Path(given).is_dir():
        raise ForgeError(f"{given} is gone; examine the plugin where it is now, in a new workspace")
    return Path(given) if given else None


def output(ws, given=None):
    """The plugin of this run, or the one that is named."""
    own = foreign(ws)
    if own and given and Path(given).expanduser().resolve() != own:
        raise ForgeError(f"this workspace examines {own}; open another one for {given}")
    if own or given:
        return own or Path(given)
    found = sorted(p.parent.parent for p in ws.out.glob("*/.claude-plugin/plugin.json"))
    if len(found) != 1:
        raise ForgeError(f"expected one plugin under {ws.out}, found {len(found)}")
    return found[0]


def plugin_name(plugin):
    """The name in the manifest: an installed plugin lies in a folder named after its version."""
    try:
        name = json.loads((plugin / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["name"]
    except (OSError, ValueError, KeyError, TypeError):
        return plugin.name
    return name if isinstance(name, str) and NAME.match(name) else plugin.name


def write_json(path, value):
    write_text(path, json.dumps(value, indent=1, ensure_ascii=False) + "\n")


def read_jsonl(path):
    rows = []
    path = Path(path)
    if not path.exists():
        return rows
    for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError as e:
                raise ForgeError(f"{path}:{n}: invalid JSON ({e})") from e
            if not isinstance(rows[-1], dict):
                raise ForgeError(f"{path}:{n}: not an object")
    return rows


def named(path, *fields):
    """The rows of a file that a model wrote. What names a thing must be a text where it is given: a list there would end in a traceback later."""
    rows = read_jsonl(path)
    for n, row in enumerate(rows, 1):
        for k in fields:
            if row.get(k) is not None and not isinstance(row[k], str):
                raise ForgeError(f"{Path(path).name}: '{k}' of entry {n} must be a text")
    return rows


def write_jsonl(path, rows):
    write_text(path, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def append_jsonl(path, row):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def short_hash(text, size):
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:size]


# Thai, Lao, Burmese, Khmer, Chinese and Japanese are written without spaces between words. There each character counts for itself.
UNSPACED = "\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u31f0-\u31ff\u3400-\u9fff\uf900-\ufaff\U00020000-\U0003ffff"
WORD = re.compile(rf"(?=\w)[{UNSPACED}]|[^\W{UNSPACED}]+")
SPACED = re.compile(r"\w+")  # the same for all other text, and twice as fast
ALONE = re.compile(f"[{UNSPACED}]")
SHARE = 0.625  # of a word: 1.6 Chinese characters say about what an English word says


def norm(text):
    """Lower case, compatibility forms, one space between words: equality that ignores layout and punctuation."""
    text = unicodedata.normalize("NFKC", text).lower()
    return " ".join((WORD if ALONE.search(text) else SPACED).findall(text))


def terms(text):
    """The words of a text in order; of text without spaces, each two characters that stand together."""
    out, before, words = [], "", norm(text).split()
    if not ALONE.search(text):
        return words
    for w in words:
        if not ALONE.match(w):
            out.append(w)
        elif ALONE.match(before):
            out.append(before + w)
        before = w
    return out


def weight(words):
    """How many words these are, when characters of text without spaces count for less than one."""
    return sum(SHARE if ALONE.match(w) else 1 for w in words)


def length(text):
    """How many words a text has, also one without spaces."""
    return max(len(text.split()), weight(norm(text).split()))


def unspaced(text):
    """Whether a text is mainly written without spaces between words."""
    words = norm(text).split()
    return weight(words) < len(words) * (1 + SHARE) / 2


def opening(text, count):
    """The first words of a text."""
    said = 0
    for m in WORD.finditer(text):
        said += weight([m.group()])
        if said >= count:
            return text[:m.end()]
    return text


RUN = 8  # words that the copy check compares at once


def runs(text):
    """A number for each RUN words in a row. The same text gives the same numbers in every process, so they can be kept in a file."""
    w = norm(text).split()
    return [zlib.crc32(" ".join(w[i:i + RUN]).encode()) for i in range(len(w) - RUN + 1)]


def tokens(text):
    """Rough token count. Non-ASCII scripts take far more tokens per character than English."""
    wide = sum(1 for c in text if ord(c) > 0x2FF)
    return (len(text) - wide) // 4 + int(wide / 1.5) + (1 if text else 0)


def numbers(text):
    """Numbers above ten, wherever they stand. `measures` also reads small ones and units."""
    out = set()
    for n in NUMBER.findall(western(text)):
        if n.isdigit() and int(n) <= 10:
            continue
        out.add(n.replace(",", ""))
    return out


UNITS = {word: unit for unit, words in {
    "KB": "kb kib kilobyte kilobytes", "MB": "mb mib megabyte megabytes", "GB": "gb gib gigabyte gigabytes", "TB": "tb tib terabyte terabytes",
    "bytes": "byte bytes", "ms": "ms msec millisecond milliseconds", "us": "us µs μs microsecond microseconds", "s": "s sec secs second seconds",
    "min": "min mins minute minutes", "h": "h hr hrs hour hours", "days": "day days", "weeks": "week weeks", "months": "month months",
    "years": "year years", "%": "% percent"}.items() for word in words.split()}
COUNTS = {word: str(n) for n, word in enumerate("zero one two three four five six seven eight nine ten".split())}
UNIT = "|".join(sorted(map(re.escape, UNITS), key=len, reverse=True))
MEASURE = re.compile(rf"(?<![\w.])(?:(\d+(?:[.,:]\d+)*)(?:[ \u00a0-]?({UNIT})(?!\w))?|({'|'.join(COUNTS)})\b(?:[ -]({UNIT})(?!\w))?)", re.I)
# A digit that names a place in the text, not a quantity: "2. ", "(2)", "2nd", "step 2". Also a month: 5月 is May, and 5个月 are five months.
PLACE = re.compile(rf"(?m)^\s*\d+[.)]\s|\(\d\)|(?<!\d)\d\d?月|\b\d(?:st|nd|rd|th)\b|\b(?:step|phase|option|case|part|section|chapter|figure) \d(?![\w.]|[ -]?(?:{UNIT})(?!\w))", re.I)


def measures(text):
    """Yield (number, unit or None, whether it was written as a word)."""
    for digits, unit, word, after in MEASURE.findall(western(text)):
        yield digits.replace(",", "") or COUNTS[word.lower()], UNITS.get((unit or after).lower()), bool(word)


DIGITS = {c: n for n, group in enumerate(("零〇", "一", "二两兩", "三", "四", "五", "六", "七", "八", "九")) for c in group}
TENS = {"十": 10, "百": 100, "千": 1000, "万": 10 ** 4, "萬": 10 ** 4, "亿": 10 ** 8, "億": 10 ** 8}
AFTER = {word: unit for unit, words in {"years": "周年 週年 年", "months": "个月 個月 箇月 ヶ月 か月 カ月 月", "weeks": "星期 週間 周 週", "days": "日間 天 日", "h": "小时 小時 時間 钟头", "min": "分钟 分鐘 分間 分",
                                        "s": "秒钟 秒", "ms": "毫秒"}.items() for word in words.split()}
SPELLED = re.compile(rf"(\d+(?:\.\d+)?)?([{''.join([*DIGITS, *TENS])}]+)({'|'.join(sorted(AFTER, key=len, reverse=True))})?")


WIDE = str.maketrans("０１２３４５６７８９％．", "0123456789%.")
COUNTED = re.compile(rf"(?<=\d)[ \u00a0]?({'|'.join(sorted(AFTER.keys() - {'月'}, key=len, reverse=True))})")

def western(text):
    """The digits of a Chinese or Japanese text as `measures` reads them: 保留５天 becomes 保留 5 days."""
    return COUNTED.sub(lambda m: f" {AFTER[m[1]]} ", re.sub(r"(?<=[\u3040-\u30ff\u3400-\u9fff])(?=\d)", " ", text.translate(WIDE)))

def spelled(text):
    """(number, unit or None) for numbers in Chinese characters, such as 两千万 and 两个月; large ones also in thousands, millions and billions, as an English text gives them."""
    for digits, signs, unit in SPELLED.findall(text):
        total, part, one, row = 0, 0, float(digits) if digits else None, False
        for c in signs:
            if c in DIGITS:
                one, row = (one * 10 if row else 0) + DIGITS[c], True  # 二〇二四 is a row of digits
                continue
            row = False
            if TENS[c] < 10 ** 4:
                part += (1 if one is None else one) * TENS[c]
            elif part or one is not None or not total:
                total += (part + (one or 0) or 1) * TENS[c]
                part = 0
            else:  # 三万亿
                total *= TENS[c]
            one = None
        value = total + part + (one or 0)
        for scale in (1, 10 ** 3, 10 ** 6, 10 ** 9):
            if scale == 1 or value >= scale:
                yield f"{round(value / scale, 6):f}".rstrip("0").rstrip(".") or "0", AFTER.get(unit)


def unproven(text, proof, counts=True, words=False, versions=""):
    """Numbers of `text` that `proof` does not hold, or holds only with other units.

    A number that stands without a unit somewhere in `proof` passes with any unit: a table names the unit in its head.
    `counts=False` lets small numbers without a unit pass, for text that says how to work ("offer 3 options").
    `words=True` also takes "two" to "ten" without a unit for numbers. In prose they often count what the writer lists.
    `versions` names the versions that the text is about. "17" may then stand in it, "17 ms" may not.
    """
    known = known_numbers(proof, versions)
    text = PLACE.sub(" ", text)
    lost = {n: n for n in numbers(text) if n not in known}
    for n, unit, word in measures(text):
        if unit is None and (word and (not words or n in ("0", "1")) or not counts and n.isdigit() and int(n) <= 10):
            continue
        if n not in known or unit and not known[n] & {unit, None}:
            lost[n] = f"{n} {unit}" if unit else n
    return sorted(lost.values())


@functools.lru_cache(maxsize=256)  # one section stands behind several statements; nobody changes the result
def known_numbers(proof, versions):
    """{number: units it has in a proof} for `unproven`."""
    known = {}
    for n, unit, _ in measures(re.sub(rf"(?i)\ban? (?=(?:{UNIT})\b)", "1 ", proof)):
        known.setdefault(n, set()).add(unit)
    for n in numbers(proof):  # also those inside a name, such as sha256
        known.setdefault(n, {None})
    for n, unit in spelled(proof):
        known.setdefault(n, set()).add(unit)
    for n in numbers(versions) | {n for n, _, _ in measures(versions)}:
        known.setdefault(n, set()).add("version")
    return known


STOP = set("the a an of to in is are be and or for on with by it as at from that this these those can may must should "
           "will not no do does if when then than into its their your you use used using".split())


# Small words of other languages, only to tell sentences from names and values. Words that are common in code too, such as "do" and "es", are left out.
SMALL = STOP | set("der die das und ist ein eine einer nicht mit für von zu den dem im auf sich werden wird weil nur er sie als auch nach bei aus wenn oder zum zur le les des et est un une pas pour dans que qui sur "
                   "avec par au aux du il elle sont cette plus el los las una por para con del como más pero sus muy il lo gli di che è non per sono della nel più uno os um uma não com em mais foi het een van niet met te dat "
                   "och att det som inte är på av til ikke og på jest nie się na że oraz jak dla".split())


BREAK = "⏎ marks a line break in a statement."


def unbroken(text):
    """A statement as one line of a list or a sheet. A line break in it would start a line of its own there, such as a second block or a heading."""
    return " ⏎ ".join(str(text).splitlines())


def unframed(text):
    """A text that keeps its lines in a packet or on a sheet. One that looks like the head or a part of our own blocks gets a space in front: it would end this block or open another."""
    return re.sub(r"(^|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029])(?=(?:===|---)[ \t])", r"\1 ", text)  # a model may take any of these for the end of a line


# On every sheet for a second reader: far from its instructions a reader took the form of another review.
ANSWER = BREAK + " Write one line for each block: {\"block\":\"<id>\",\"verdict\":\"ok\"} or {\"block\":\"<id>\",\"verdict\":\"wrong\",\"reason\":\"...\"}"


def review_verdicts(path):
    """({block: verdict}, lines that do not count) from the file of a second reader. "atom" stands for "block" and "drop" for "wrong"."""
    said, odd = {}, []
    for raw in Path(path).read_text(encoding="utf-8", errors="replace").split("\n") if Path(path).exists() else []:
        raw = raw.strip()
        if not raw or raw.startswith("```"):
            continue
        try:
            row = json.loads(raw)
        except ValueError:
            row = None
        row = row if isinstance(row, dict) else {}
        block, verdict = row.get("block") or row.get("atom"), {"ok": "ok", "wrong": "wrong", "drop": "wrong"}.get(str(row.get("verdict")).lower())
        if isinstance(block, str) and verdict:
            said[block] = {k: str(row.get(k) or "").encode("utf-8", "replace").decode("utf-8") for k in ("reason", "text")}  # JSON can hold half a character, a file cannot
            said[block]["verdict"] = verdict
        else:
            odd.append(raw)
    return said, odd


def reviews(path):
    """What all second readers of one kind said: those who wrote into `path`, and those with a file of their own in the folder of the same name.

    They shared one file at first, and each was asked to keep the lines of the others. In a trial one did not, and seven verdicts were gone (TRDD-5V5GPHSI).
    """
    said, odd = review_verdicts(path)
    for f in sorted(Path(path).with_suffix("").glob("*.jsonl")):
        more, strange = review_verdicts(f)
        said.update({block: v for block, v in more.items() if said.get(block, {}).get("verdict") != "wrong"})  # of two readers of the same words the one who objects counts
        odd += strange
    return said, odd


def ask_review(kind, sheet, path, blocks, odd):
    """The start line for the next second reader, with a file that no other reader has."""
    own = Path(path).with_suffix("") / f"{short_hash(' '.join(sorted(blocks)), 8)}.jsonl"
    there = "write it anew, no line in it counts" if own.exists() else "does not exist yet"
    return f"start forge-verifier with three lines: \"{kind} review\", \"Read: {Path(sheet).as_posix()}\", \"Write ({there}): {own.as_posix()}\"{odd_lines(path, odd)}"


def odd_lines(path, odd):
    """One sentence for the check that waits for these answers, or nothing."""
    return f"; {len(odd)} lines of {Path(path).name} do not count, the first: {odd[0][:160]}" if odd else ""


def content_words(text):
    return {w for w in terms(text) if ALONE.match(w) or len(w) > 2 and w not in STOP}


def longest_run(words, reference):
    """Length of the longest run of words that also appears, in order, in the reference text."""
    ref, counts = f" {reference} ", [weight([w]) for w in words]
    best = long = lo = 0
    for hi in range(1, len(words) + 1):
        long += counts[hi - 1]
        while lo < hi and f" {' '.join(words[lo:hi])} " not in ref:
            long -= counts[lo]
            lo += 1
        best = max(best, long)
    return int(best)


def frontmatter(text):
    """Return (fields, body). A small reader for the flat YAML that skills and agents use."""
    if not text.startswith("---"):
        return {}, text
    lines = text.split("\n")
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "---"), None)
    if end is None:
        return {}, text
    fields, key = {}, None
    for line in lines[1:end]:
        m = re.match(r"""(["']?)([A-Za-z_][\w-]*)\1[ \t]*:\s*(.*)$""", line)  # YAML takes a key in quotes and a space before the colon too
        if m:
            key = m.group(2)
            fields[key] = m.group(3).strip()
        elif key and line.strip():
            sep = "\n" if line.lstrip().startswith("- ") else " "
            fields[key] = (fields[key] + sep + line.strip()).strip()
    for k, v in fields.items():
        v = re.sub(r"^[|>][+-]?\s*", "", v)
        if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        fields[k] = v
    return fields, "\n".join(lines[end + 1:])


GROUP = r"\((?:[^()]|\([^()]*\))*\)"  # matched as a whole: a look ahead from each comma took time by the square of the length
ENTRY, ENTRY_WORD = re.compile(rf"(?:{GROUP}|[^,])+"), re.compile(rf"(?:{GROUP}|[^,\s])+")


def as_list(value, spaces=False):
    """A frontmatter list written as `a, b`, `[a, b]` or `- a` lines. Some fields of a skill are split at spaces too: `Read Bash(git status:*)` names two tools."""
    if not value:
        return []
    parts = [p for line in re.split(r"\n\s*-\s*", value.strip().strip("[]").lstrip("- ")) for p in (ENTRY_WORD if spaces else ENTRY).findall(line)]
    return [p.strip().lstrip("- ").strip("\"'") for p in parts if p.strip()]


TOPIC_FIELDS = ["topic", "priority", "title", "questions"]
PRIORITIES = ("core", "common", "rare")


def read_map(ws):
    ws.need(ws.map, "write the knowledge map first (skill forge-source)")
    rows, seen = [], set()
    for n, line in enumerate(ws.map.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#") or line.startswith("topic\t"):
            continue
        cells = line.split("\t")
        if len(cells) < 4:
            raise ForgeError(f"{ws.map}:{n}: need 4 tab-separated columns: {', '.join(TOPIC_FIELDS)}")
        row = dict(zip(TOPIC_FIELDS, (c.strip() for c in cells)))
        if not NAME.match(row["topic"]):
            raise ForgeError(f"{ws.map}:{n}: topic '{row['topic']}' is not kebab-case")
        if row["priority"] not in PRIORITIES:
            raise ForgeError(f"{ws.map}:{n}: priority '{row['priority']}' is not one of {', '.join(PRIORITIES)}")
        if row["topic"] in seen:
            raise ForgeError(f"{ws.map}:{n}: topic '{row['topic']}' appears twice")
        seen.add(row["topic"])
        rows.append(row)
    if not rows:
        raise ForgeError(f"{ws.map} has no topics")
    return rows

