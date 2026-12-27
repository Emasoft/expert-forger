"""Give the text of a PDF its code and tables back. pdftotext keeps the words and loses where they stood; pdftohtml knows that."""
import html
import re
import shutil
import subprocess
from collections import Counter
from statistics import median

FIXED = re.compile(r"courier|mono(?!type)|nimbusmon|consolas|menlo|monaco|typewriter|cm\w{0,4}tt|sf[a-z]?tt\d|ectt|txtt|(?<!uni)(?<!bar)(?<!en)code(?!c)|fixed|inconsolata|letter ?gothic|lucida ?console|mplus1m|terminal|fira ?mono|zi4", re.I)
MARK = "\ue000"  # a private sign: a line of it and a number stands for a block
TIMEOUT = 600
TYPEWRITTEN = 0.6  # above this share of fixed-width signs the font says nothing about code
ITEM = re.compile(r"[\u2022\u25e6\u25aa\u25cf\u25cb\u25a0\uf0b7\u2013\u2014*\u00b7o-]|\(?\d{1,3}[.):]|\(?[a-zA-Z][.)]|\[[^\]]{1,12}\]|\d+(\.\d+)+\.?")
CAPTION = re.compile(r"(table|tab\.|figure|fig\.|listing|tabelle|abbildung|abb\.|tabella|figura|tabla|tableau) *[\dA-Z]+(?!\w)", re.I)
RAISED = re.compile(r"[+\u2212-]?\d[\d,.\s\u2013-]*")
RUN = re.compile(r'<page number="(\d+)"[^>]*? width="(\d+)"|<fontspec id="(\d+)" size="-?\d+" family="([^"]*)"|<text top="(-?\d+)" left="(-?\d+)" width="(-?\d+)" height="(-?\d+)" font="(\d+)">(.*?)</text>', re.S)


class Signs(dict):
    """A number for each sign, such that equal sums mean equal signs, except for a rare accident that a count then finds."""
    def __missing__(self, sign):
        self[sign] = value = pow(ord(sign) + 7, 5, 2 ** 61 - 1)
        return value


SIGNS = Signs()


class Run:
    """Text that stands in one piece."""
    __slots__ = ("top", "left", "right", "bottom", "fixed", "text")

    def __init__(self, top, left, right, bottom, fixed, text):
        self.top, self.left, self.right, self.bottom, self.fixed, self.text = top, left, right, bottom, fixed, text

    @property
    def height(self):
        return self.bottom - self.top


def drawn(path):
    """What pdftohtml says of a PDF: each piece of text with its place and font, and the outline. Empty without the tool, or if it cannot read the file."""
    if not shutil.which("pdftohtml"):
        return ""
    return subprocess.run(["pdftohtml", "-xml", "-i", "-q", "-stdout", str(path)], capture_output=True, encoding="utf-8", errors="replace", timeout=TIMEOUT, check=False).stdout


def layout(xml, pages):
    """(pages, blocks, notes). Each listing or table that is found is one line MARK + n in its page, and blocks[n] is the Markdown for it."""
    if "<page" not in xml:
        return pages, [], ["code and tables are plain lines: pdftohtml " + ("could not read the file" if shutil.which("pdftohtml") else "is missing")]
    try:
        return rebuild(xml, pages)
    except Exception as e:  # the plain text is worth more than its layout
        return pages, [], [f"code and tables are plain lines: {type(e).__name__}: {e}"[:200]]


def put_back(page, blocks):
    return re.sub(rf"(?m)^{MARK}(\d+)$", lambda m: f"\n{blocks[int(m[1])]}\n", page)


def rebuild(xml, pages):
    if any(re.search(rf"(?m)^{MARK}\d+$", p) for p in pages):
        return pages, [], ["code and tables are plain lines: the text uses the sign that marks them"]
    sheets = read_runs(xml)
    fixed, every = (sum(len("".join(r.text.split())) for _, runs in sheets.values() for r in runs if r.fixed or not only) for only in (True, False))
    typed = fixed > TYPEWRITTEN * every
    edges = Counter((r.top // 4, re.sub(r"\d+", "#", r.text.strip())) for _, runs in sheets.values() for r in runs if r.fixed)
    out, blocks, count, broken, raised = [], [], Counter(), [], Counter()
    for n, page in enumerate(pages, 1):
        width, runs = sheets.get(n, (0, []))
        if runs and page.strip():
            try:
                page, found = powers(page, runs)
                raised += found
                place, found = arranged(page, width, runs, typed, edges)
                page = place.text(blocks)
                count += found
            except Exception as e:  # one odd page must not cost the book
                broken.append(f"{n} ({type(e).__name__}: {e})"[:80])
        out.append(page)
    done = ", ".join(f"{count[k]} {k}s" for k in ("listing", "table") if count[k])
    notes = [f"{done} rebuilt from the layout" + (f", {count['missed']} left as plain lines" if count["missed"] else "")] if done else []
    if raised:
        notes.append(f"raised numbers, written with ^: {raised['marked']}" + (f"; not found in the text: {raised['missed']}" if raised["missed"] else ""))
    return out, blocks, notes + ([f"code and tables are plain lines on page {', '.join(broken[:5])}" + (f" and {len(broken) - 5} more" if len(broken) > 5 else "")] if broken else [])


def arranged(page, width, runs, typed, edges):
    """(the page with its blocks in place, how many of each kind)"""
    place, middle, count, taken = Placing(page), gutter(runs, width), Counter(), []
    for rows, top, bottom, left, right in tables(runs, middle):
        put = place.put([cell for row in rows for cell in row], markdown_table(rows))
        count["table" if put else "missed"] += 1
        if put:
            taken.append((top, bottom, left, right))
    if not typed:
        free = [r for r in runs if not any(t <= r.top < b and x <= r.left < y for t, b, x, y in taken)]
        for tries in listings(free, middle, edges):
            put = next((k for k in map(place.put_code, tries) if k), 0)
            count["listing" if put else "missed"] += put or 1
    return place, count


def read_runs(xml):
    """{page: (width, runs)}"""
    sheets, fonts, runs = {}, {}, []
    for m in RUN.finditer(xml):
        if m.group(1):
            runs = []
            sheets[int(m.group(1))] = int(m.group(2)), runs
        elif m.group(3):
            fonts[m.group(3)] = bool(FIXED.search(m.group(4).split("+")[-1]))
        else:
            text = html.unescape(re.sub(r"<[^>]*>", "", m.group(10)))
            top, left, width, height = map(int, m.group(5, 6, 7, 8))
            if text.strip() and width > 0 and height > 0:
                runs.append(Run(top, left, left + width, top + height, fonts.get(m.group(9), False), text))
    return sheets


def powers(page, runs):
    """(the page with a ^ before each small raised number, how many): 10 to the power of 6 is not 106. The runs get the sign as well, so a table still holds the words of its lines."""
    def beside(a, b):
        return -3 <= b.left - a.right <= 3 and b.top < a.bottom and a.top < b.bottom

    wanted, said, i = {}, "", 0
    while i < len(runs):
        base, end = runs[i], i + 1
        said = said * (i > 0 and beside(runs[i - 1], base)) + base.text
        while end < len(runs) and base.text[-1:].strip() and beside(runs[end - 1], runs[end]) and runs[end].height < 0.8 * base.height and runs[end].bottom < base.bottom - 0.15 * base.height:
            end += 1  # a minus and its number can be two pieces
        while end > i + 1 and not RAISED.fullmatch("".join(r.text for r in runs[i + 1:end]).strip()):
            end -= 1
        half = end < len(runs) and runs[end].text.lstrip()[:1] in ("/", "\u2044") and beside(runs[end - 1], runs[end])  # one half is no power
        if end > i + 1 and not half:
            wanted.setdefault(("".join(said.split())[-20:], "".join("".join(r.text for r in runs[i + 1:end]).split())), []).append(runs[i + 1])
            said = ""  # where the page has this number is not known yet
            i = end - 1
        i += 1

    def loose(signs):
        return r"\s*".join(map(re.escape, signs))

    def spots(before, rest):
        return [m.span(1) for m in re.finditer(r"(?<!\d)" * before[0].isdigit() + loose(before) + rest, page)]

    edits, alone = [], {}
    for (before, number), those in wanted.items():
        found = spots(before, rf"(\s?){loose(number)}(?!\d)")
        if len(found) == len(those):  # else the same words stand on the page without a raised number, and nothing tells them apart
            edits += [(*gap, "^", those) for gap in found]
        else:
            alone.setdefault(number, []).append((spots(before, r"()(?!\s?\d)"), those))
    for number, groups in alone.items():  # pdftotext can give it a line of its own
        lines = [m.span() for m in re.finditer(rf"(?m)^[ \t]*{re.escape(number)}[ \t]*\n\n?", page)]
        if len(lines) == sum(len(those) for _, those in groups) and all(len(found) == len(those) for found, those in groups):
            edits += [(*line, "", ()) for line in lines] + [(at, at, "^" + number, those) for found, those in groups for at, _ in found]
    marked = {id(r): r for *_, those in edits for r in those}
    for r in marked.values():
        r.text = "^" + r.text.lstrip()
    for start, end, sign, _ in sorted(edits, key=lambda e: e[:2], reverse=True):
        page = page[:start] + sign + page[end:]
    return page, Counter(marked=len(marked), missed=sum(map(len, wanted.values())) - len(marked))


def in_lines(runs):
    """The runs as lines from top to bottom, each from left to right."""
    lines = []
    for r in sorted(runs, key=lambda r: (r.top + r.bottom, r.left)):
        first = lines[-1][0] if lines else None
        if first and min(first.bottom, r.bottom) - max(first.top, r.top) > 0.6 * min(first.height, r.height):
            lines[-1].append(r)
        else:
            lines.append([r])
    for line in lines:
        line.sort(key=lambda r: r.left)
    return lines


def gutter(runs, width):
    """The middle of the empty strip between two columns of text, or None."""
    if len(runs) < 20 or not width:
        return None
    steps = [0] * (width + 2)
    for r in runs:
        steps[min(max(r.left, 0), width)] += 1
        steps[min(max(r.right, 0), width + 1)] -= 1
    over, now = [], 0
    for s in steps:
        now += s
        over.append(now)
    a, b = int(width * 0.35), int(width * 0.65)
    low = min(over[a:b])
    if low > 0.15 * min(max(over[:a]), max(over[b:])) or min(max(over[:a]), max(over[b:])) < 10:
        return None
    best, start = (0, 0), None
    for x in range(a, b + 1):
        if x < b and over[x] <= low + 1:
            start = x if start is None else start
        elif start is not None:
            best, start = max(best, (x - start, start)), None
    return best[1] + best[0] / 2 if best[0] >= 8 else None


def sides(runs, middle):
    """The runs of each column. What crosses the middle belongs to the left one."""
    return [[r for r in runs if r.left < middle], [r for r in runs if r.left >= middle]] if middle else [runs]


# ---------------------------------------------------------------- code

def listings(runs, middle, edges):
    """For each listing the ways to read it, best first: a list of lists of lines."""
    if not any(r.fixed for r in runs):
        return
    whole = set()
    if middle:  # a listing over both columns, with its comments in the right one
        starts = Counter(r.left for r in runs if r.left >= middle)
        edge = starts.most_common(1)[0][0] if starts else 0
        for region in regions(in_lines(runs), edges):
            right = [r.left for line in region for r in line if r.left >= middle]
            if any(r.left < middle < r.right for line in region for r in line) or right and min(right) > edge + 12 and len(right) < len(region):
                whole.update(id(r) for line in region for r in line)
                yield [region]
    for side in sides([r for r in runs if id(r) not in whole], middle):
        for region in regions(in_lines(side), edges):
            bare = [[r for r in line if r.fixed] for line in region]
            yield [region, bare] if bare != region else [region]


def regions(lines, edges):
    """Lines in fixed width that follow each other. A number before the line, in whatever font, belongs to it."""
    def code(line):
        k = next((k for k, r in enumerate(line) if r.fixed), None)
        return k is not None and all(r.fixed for r in line[k:]) and all(r.text.strip().isdigit() for r in line[:k])

    steps = [b[0].top - a[0].top for a, b in zip(lines, lines[1:]) if not a[0].fixed and not b[0].fixed and a[0].left == b[0].left]
    step = 1.15 * median(steps) if steps else 0
    found, i = [], 0
    while i < len(lines):
        if not code(lines[i]):
            i += 1
            continue
        j = i + 1
        while j < len(lines) and code(lines[j]) and lines[j][-1].top - lines[j - 1][-1].bottom <= 3 * lines[i][-1].height and abs(lines[j][-1].height - lines[i][-1].height) <= 2:
            j += 1
        above = i and lines[i][-1].top - lines[i - 1][0].top <= step
        below = j < len(lines) and lines[j][0].top - lines[j - 1][-1].top <= step
        running = j == i + 1 and any(edges[(lines[i][0].top // 4 + d, re.sub(r"\d+", "#", lines[i][0].text.strip()))] >= 3 for d in (-1, 0, 1))
        if not (j - i < 3 and (above or below) or running):  # one or two lines without a space around are words of a paragraph
            found.append(lines[i:j])
        i = j
    return found


def code_lines(region):
    """The text of each line, every sign in the place it had on the page."""
    long = [r for line in region for r in line if r.fixed and len(r.text) > 4] or [r for line in region for r in line if r.fixed]
    pitch = sum(r.right - r.left for r in long) / sum(len(r.text) for r in long)
    first = min(r.left + pitch * (len(r.text) - len(r.text.lstrip())) for line in region for r in line)
    steps = [b[-1].top - a[-1].top for a, b in zip(region, region[1:])]
    step = median(sorted(steps)[:len(steps) // 2 + 1]) if steps else 1
    out = []
    for i, line in enumerate(region):
        if i:
            out += [""] * min(3, round(steps[i - 1] / step) - 1 if step > 0 else 0)
        text, end = "", None
        for r in line:
            said = re.sub(r"\s", " ", r.text)
            at = round((r.left - first) / pitch) + len(said) - len(said.lstrip())
            near = end is not None and r.left - end < 0.4 * pitch and text[-1:] != " " and said[0] != " "
            text = text + said.strip() if near else text.ljust(max(at, len(text) + bool(text))) + said.strip()
            end = r.right
            text += " " * (len(said) - len(said.rstrip()))
        out.append(text.rstrip())
    return out


def fence(lines):
    ticks = "`" * max(3, 1 + max((len(m) for m in re.findall(r"`+", "\n".join(lines))), default=0))
    return "\n".join([ticks, *lines, ticks])


# ---------------------------------------------------------------- placing

class Placing:
    """Puts blocks where whole lines of the page hold exactly the same words. So nothing is lost and nothing stands twice."""

    def __init__(self, page):
        self.lines = page.split("\n")
        self.at = [i for i, line in enumerate(self.lines) if line.strip()]
        self.sums = [0]
        for i in self.at:
            self.sums.append(self.sums[-1] + value(self.lines[i]))
        self.where = {s: k for k, s in enumerate(self.sums)}
        self.used, self.found, self.windows = [False] * len(self.at), [], None

    def window(self, texts):
        want = sum(map(value, texts))
        for a, s in enumerate(self.sums):
            b = self.where.get(s + want)
            if b is not None and b > a and not any(self.used[a:b]) and self.same(texts, a, b):
                return a, b
        return None

    def same(self, texts, a, b):
        return Counter(w for t in texts for w in t.split()) == Counter(w for i in self.at[a:b] for w in self.lines[i].split())

    def put(self, texts, block):
        spot = self.window(texts)
        if spot:
            self.used[spot[0]:spot[1]] = [True] * (spot[1] - spot[0])
            self.found.append((*spot, block))
        return bool(spot)

    def put_code(self, region):
        """How many pieces of the listing were placed: one, or more when other text of the page stands between its lines."""
        lines = code_lines(region)
        if self.put(lines, fence(lines)):
            return 1
        values, done, i = [value(line) for line in lines], 0, 0
        if len(self.at) > 400 or len(lines) > 150:
            return 0
        if self.windows is None:
            self.windows = {b - a for k, a in enumerate(self.sums) for b in self.sums[k + 1:]}
        while i < len(lines):
            total, ends = 0, []
            for j in range(i, len(lines)):
                total += values[j]
                if values[j] and total in self.windows:
                    ends.append(j + 1)
            for j in reversed(ends):
                if values[i] and sum(map(bool, values[i:j])) > 1 and self.put(lines[i:j], fence(shifted(lines[i:j]))):
                    done, i = done + 1, j
                    break
            else:
                i += 1
        return done

    def text(self, blocks):
        lines = [*self.lines]
        for a, b, block in sorted(self.found):
            first, last = self.at[a], self.at[b - 1]
            lines[first:last + 1] = [f"{MARK}{len(blocks)}"] + [None] * (last - first)
            blocks.append(block)
        return "\n".join(line for line in lines if line is not None)


def value(text):
    return sum(map(SIGNS.__getitem__, "".join(text.split())))


def shifted(lines):
    least = min(len(line) - len(line.lstrip()) for line in lines if line.strip())
    return [line[least:] for line in lines]


# ---------------------------------------------------------------- tables

class Cell:
    __slots__ = ("left", "right", "top", "bottom", "text", "fixed")

    def __init__(self, r):
        self.left, self.right, self.top, self.bottom, self.text, self.fixed = r.left, r.right, r.top, r.bottom, r.text, r.fixed


def in_cells(line):
    """Runs with less than a clear gap between them are one cell."""
    cells = []
    for r in line:
        last, high = cells[-1] if cells else None, r.height
        if last and r.left - last.right < 0.7 * high:
            last.text += (" " if r.left - last.right > 0.12 * high else "") + r.text
            last.right, last.fixed = max(last.right, r.right), last.fixed and r.fixed
        else:
            cells.append(Cell(r))
    return cells


def tables(runs, middle):
    """(rows, top, bottom, left, right) of what is a table beyond doubt. A table in place of prose is worse than none."""
    lines = [in_cells(line) for line in in_lines(runs)]
    if not middle:
        for band in bands(lines):
            yield from checked(band)
        return
    wide = []
    for band in bands(lines):  # over both columns: it has cells on both sides, and no prose beside it
        left, right = ([[c for c in line if (c.left < middle) == here] for line in band] for here in (True, False))
        if min(sum(map(bool, left)), sum(map(bool, right))) > 1 and max(map(len, left)) + max(map(len, right)) > 2 and not prose(left) and not prose(right):
            for found in checked(band):
                wide.append(found[1:3])
                yield found
    for side, other in zip(sides(runs, middle), reversed(sides(runs, middle))):
        beside = [in_cells(line) for line in in_lines(other)]
        reach = max((line[-1].right - line[0].left for line in beside), default=0)
        for band in bands([in_cells(line) for line in in_lines(side)]):
            top, bottom = band[0][0].top, band[-1][0].bottom
            near = [line for line in beside if line[0].bottom > top and line[0].top < bottom]
            loose = [line for line in near if len(line) > 1 or line[0].right - line[0].left < 0.6 * reach]
            if 2 * len(loose) <= len(near) and not any(a < bottom and top < b for a, b in wide):  # else it may be half of a wide table
                yield from checked(band)


def prose(lines):
    """Whether one side of the page is running text: one piece on each line, most of them as wide as the widest."""
    wide = [line[0].right - line[0].left for line in lines if line]
    return max(map(len, lines)) == 1 and max(len(line[0].text) for line in lines if line) > 25 and sum(w > 0.8 * max(wide) for w in wide) > 0.5 * len(wide)


def bands(lines):
    """Lines that follow each other and whose cells keep to the same columns."""
    band, columns = [], []
    for line in [*lines, None]:
        if line and CAPTION.match(line[0].text.strip()):
            line = []
        fits = line and band and line[0].top - band[-1][0].top <= 2.5 * (line[0].bottom - line[0].top) and fit(line, columns)
        if fits:
            band.append(line)
            columns = fits
            continue
        if len(band) > 2:
            yield band
        band = [line] if line and len(line) > 1 else []
        columns = [(c.left, c.right) for c in line] if band else []


def fit(line, columns):
    """The columns made wide enough for these cells, or None if a cell reaches over two of them."""
    columns, seen = list(columns), set()
    room = 0.4 * (line[0].bottom - line[0].top)
    for c in line:
        hit = [k for k, (a, b) in enumerate(columns) if c.left < b + room and a < c.right + room]
        if not hit:
            columns.append((c.left, c.right))
            seen.add(len(columns) - 1)
        elif len(hit) > 1 or hit[0] in seen:
            return None
        else:
            seen.add(hit[0])
            columns[hit[0]] = min(columns[hit[0]][0], c.left), max(columns[hit[0]][1], c.right)
    return columns


def checked(band):
    """The table in a band of lines, if there is one."""
    widest = max(b[0].top - a[0].top for a, b in zip(band, band[1:]))
    while len(band) > 1 and len(band[-1]) < 2 and band[-1][0].top - band[-2][0].top > 0.85 * widest:  # a short line below the table, not the rest of a cell
        band = band[:-1]
    if len(band) < 3:
        return
    columns = []
    for line in band:
        columns = fit(line, columns)
    columns.sort()
    grid = [[next((c for c in line if a <= c.left and c.right <= b), None) for a, b in columns] for line in band]
    rows = in_rows(grid)
    while rows and sum(map(bool, rows[-1])) < 2:  # a short line below the table
        rows.pop()
    if len(rows) < 3 or sum(sum(map(bool, row)) > 1 for row in rows) < 3 or sum(all(c.fixed for c in line) for line in band) * 2 > len(band):
        return
    if sum(bool(c) for row in rows for c in row) < 0.7 * len(rows) * len(columns) or 2 * sum(bool(row[0]) for row in rows) < len(rows) or not all(rows[0][1:]):  # a drawing, or a table without the names of its columns
        return
    high, long = band[0][0].bottom - band[0][0].top, 0
    for k in range(len(columns)):
        cells = [cell for row in rows for cell in row[k][:1]]
        if len(cells) < 0.3 * len(rows) or not lined_up(cells, 0.2 * high):
            return
        lengths = [len(line[k].text) for line in grid if line[k]]
        long += median(lengths) > 25
    texts = [[" ".join(" ".join(c.text for c in cells).split()) for cells in row] for row in rows]
    filled = [t for row in texts for t in row if t]
    if long > 1 or any(re.search(r"(\. ?){4,}|(\u2026 ?){2,}|@", t) for t in filled):
        return
    if any(sum(bool(re.fullmatch(r"\d+\.\d+( \d+\.\d+)+", t)) for t in column) * 2 >= len(column) for column in zip(*texts)):  # two columns that stand too close to tell apart
        return
    first = [row[0] for row in texts if row[0]]
    if sum(bool(ITEM.fullmatch(t)) for t in first) * 2 >= len(first) and (len(columns) == 2 or contents(texts)):  # a list, not a table
        return
    if contents(texts) and len(texts) > 4 or sum(bool(re.search(r"\w, \d+([\u2013-]\d+)?$", t)) for t in filled) * 3 > len(filled):  # contents, index
        return
    worded = [bool(re.search(r"[^\W\d_]", t)) for t in filled]
    heads = [t for t in texts[0] if t], first
    if sum(worded) < 0.1 * len(worded) or not any(sum(bool(re.search(r"[^\W\d_]{2}", t)) for t in ts) * 2 > len(ts) for ts in heads):  # the scale of a chart
        return
    yield texts, band[0][0].top - high // 2, max(c.bottom for row in rows for cells in row for c in cells), columns[0][0] - 2, columns[-1][1] + 2


def in_rows(grid):
    """Lines of the band as rows: for each row and column the cells that stand in it, one for each line of a wrapped text."""
    def top(line):
        return min(c.top for c in line if c)

    steps = [top(b) - top(a) for a, b in zip(grid, grid[1:])]
    if min(steps) < 0.8 * max(c.bottom - c.top for c in grid[0] if c):  # a name that stands between two rows, for both: no way to tell rows from lines
        return []
    ordered = sorted(steps)
    jump = max(((b / a, a) for a, b in zip(ordered, ordered[1:]) if a > 0), default=(0, 0))
    close = [line for line, step in zip(grid[1:], steps) if step <= jump[1]] if jump[0] >= 1.2 else []
    # Extra space tells the rows apart, unless it only stands around rules: then most steps are close ones between full rows.
    wrapped = bool(close) and (len(close) < 0.4 * len(steps) or sum(bool(c) for line in close for c in line) <= 0.55 * len(close) * len(grid[0]))
    if not wrapped and sum(abs(step - median(steps)) <= 0.15 * median(steps) for step in steps) < 0.5 * len(steps):  # labels of a drawing
        return []
    rows = [[[c] if c else [] for c in grid[0]]]
    ends = [max((line[k].right for line in grid if line[k]), default=0) for k in range(len(grid[0]))]
    for before, line, step in zip(grid, grid[1:], steps):
        alone = [k for k, c in enumerate(line) if c]
        k = alone[0]
        goes_on = len(alone) == 1 and k and before[k] and len(before[k].text) > 25 and before[k].right > ends[k] - 0.2 * (ends[k] - before[k].left)
        if wrapped and step <= jump[1] or not wrapped and goes_on:
            for cells, c in zip(rows[-1], line):
                cells += [c] if c else []
        else:
            rows.append([[c] if c else [] for c in line])
    return rows


def lined_up(cells, slack):
    """Whether most cells share their left edge, their right edge or their middle."""
    for edge in ([c.left for c in cells], [c.right for c in cells], [(c.left + c.right) / 2 for c in cells]):
        mid = median(edge)
        if sum(abs(x - mid) <= slack for x in edge) >= 0.6 * len(edge):
            return True
    return False


def contents(rows):
    """Whether the last column runs like the page numbers of a table of contents."""
    numbers = [int(row[-1]) for row in rows if row[-1].isdigit()]
    return len(numbers) > 0.7 * len(rows) and numbers == sorted(numbers)


def markdown_table(rows):
    """Without a line that marks the first row as the names of the columns: it can be the first row of numbers."""
    return "\n".join("| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |" for row in rows)
