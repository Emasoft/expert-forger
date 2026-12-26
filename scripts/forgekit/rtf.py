"""RTF rewritten so that pandoc cannot misread it: it ignores code pages, so every letter above ASCII is spelled as a \\uN escape."""
import codecs
import re
from functools import lru_cache

TOKEN = re.compile(rb"\\([a-zA-Z]+)(-?\d+)? ?|\\'([0-9a-fA-F]{2})|\\([^a-zA-Z])|([{}])|([\r\n]+)|([\x80-\xff])|([^\\{}\r\n\x80-\xff]+)")
# the byte that may complete a double-byte sign: escaped, or written as it is, even in ASCII
FOLLOWING = re.compile(rb"[\r\n]*(?:\\'([0-9a-fA-F]{2})|\\([\\{}])|([^\\{}\r\n]))")
CHARSETS = {0: 1252, 77: 10000, 128: 932, 129: 949, 130: 1361, 134: 936, 136: 950, 161: 1253, 162: 1254, 163: 1258, 177: 1255, 178: 1256, 186: 1257, 204: 1251, 222: 874, 238: 1250, 255: 437}
NAMED = {42: None, 936: "gbk", 1361: "johab", 10000: "mac_roman", 54936: "gb18030", 65001: "utf-8"}
EAST = {128, 129, 130, 134, 136}  # the charsets of Japanese, Korean and Chinese
MULTIBYTE = {"cp932", "cp949", "cp950", "gbk", "gb18030", "johab", "utf-8"}


@lru_cache(maxsize=64)
def codec(page):
    name = NAMED.get(page, "cp%d" % page)
    try:
        return name and codecs.lookup(name) and name
    except LookupError:
        return None


@lru_cache(maxsize=1 << 14)
def decoded(raw, name):
    for attempt in (name, "gb18030") if name == "gbk" else (name,):
        try:
            text = raw.decode(attempt)
        except UnicodeDecodeError:
            continue
        # controls and the private signs that cp932 gives for unused bytes are not letters
        if not any("\x80" <= c <= "\x9f" or "\uf8f0" <= c <= "\uf8f3" for c in text):
            return text
    return None


def is_utf_8(data):
    """Whether raw letters in the file are UTF-8, whatever code page it names: pandoc reads them right, and some programs write them."""
    try:
        return not data.isascii() and bool(data.decode("utf-8"))
    except UnicodeDecodeError:
        return False


def leads(byte, name):
    if name == "utf-8":
        return 0xC2 <= byte <= 0xF4
    return name in MULTIBYTE and 0x81 <= byte <= 0xFE and not (name == "cp932" and 0xA0 <= byte <= 0xDF)


def sign(data, byte, end, name):
    """The sign that starts with this byte, and where it ends. No sign: None and the end of what stays as it was."""
    text = decoded(bytes([byte]), name)
    if text is not None or not leads(byte, name):
        return text, end
    raw = bytearray([byte])
    while len(raw) < (4 if name == "utf-8" else 2):
        m = FOLLOWING.match(data, end)
        if not m:
            break
        value = int(m.group(1), 16) if m.group(1) else (m.group(2) or m.group(3))[0]
        if value < 0x40:
            break
        raw.append(value)
        end = m.end()
        text = decoded(bytes(raw), name)
        if text is not None:
            return text, end
    # a high second byte stays with its lead, or it would be read as the lead of the next sign; an ASCII one is read on its own
    return None, end if len(raw) > 1 and raw[-1] >= 0x80 else None


@lru_cache(maxsize=1 << 14)
def escaped(text, uc):
    units = text.encode("utf-16-le")
    out = b"".join(b"\\u%d?" % int.from_bytes(units[i:i + 2], "little", signed=True) for i in range(0, len(units), 2))
    # pandoc does not keep \uc as the file says it (\pard sets it back to 1), so our one-sign stand-in states its own count
    return out if uc == 1 else b"\\uc1%s\\uc%d " % (out, uc)


def rewritten(data):
    edits, stack, fonts, cells = [], [], {}, []
    state = {"f": None, "af": None, "run": None, "uc": 1, "table": False, "field": False, "pard": False}
    page, stated, deff, skip, pos = 1252, None, None, 0, 0
    unicode_already = is_utf_8(data)
    html = rows = opened = False

    def of_font(number):
        font = fonts.get(deff if number is None else number, {})
        if "cpg" in font:
            return codec(font["cpg"])
        charset = font.get("charset", 1)
        if charset == 2:
            return None
        return codec(CHARSETS[charset] if charset in CHARSETS else stated or page)

    while pos < len(data):
        m = TOKEN.match(data, pos)
        if not m:
            pos += 1
            continue
        start, pos = m.span()
        word, number, hexed, symbol, brace, _, high, text = m.groups()
        first, opened = opened, brace == b"{"
        if brace:
            skip = 0
            if brace == b"{":
                stack.append(state)
                state = dict(state, field=False)
            elif stack:
                state = stack.pop()
        elif hexed or high:
            byte = int(hexed, 16) if hexed else high[0]
            if skip:
                skip -= 1
                if high:
                    edits.append((start, pos, b"?"))
                continue
            if byte < 0x80:
                continue
            if high and unicode_already:
                continue
            name = of_font(state["f"])
            found = None
            # a double-byte run may name its font only as the associated one
            if name and name not in MULTIBYTE and state["run"] == b"dbch" and state["af"] is not None:
                other = of_font(state["af"])
                if leads(byte, other):
                    found, end = sign(data, byte, pos, other)
            if found is None and name:
                found, end = sign(data, byte, pos, name)
            if found is not None:
                new = escaped(found, state["uc"])
                # signs that follow each other share one edit, or a long run of them costs a gigabyte
                if edits and edits[-1][1] == start and type(edits[-1]) is list:
                    edits[-1][1] = end
                    edits[-1][2] += new
                else:
                    edits.append([start, end, bytearray(new)])
                pos = end
            elif name and end:
                pos = end
        elif symbol:
            skip = max(skip - 1, 0)
        elif text:
            skip = max(skip - len(text), 0)
        elif word:
            n = int(number) if number else None
            if word == b"bin":
                # binary data is stepped over: a brace or a backslash in it is not RTF
                pos += n or 0
                if not start < pos <= len(data):
                    raise ValueError("binary data beyond the end")
            if skip:
                skip -= 1
                continue
            if word == b"u" and n is not None:
                skip = state["uc"]
                # pandoc goes back to \uc1 at every \pard, so a larger count is said again where it is needed
                if state["pard"] and skip != 1:
                    edits.append((start, start, b"\\uc%d" % skip))
            elif word == b"pard":
                state["pard"] = True
            elif word == b"uc":
                state["uc"], state["pard"] = max(n or 0, 0), False
                if state["uc"] > 16:
                    raise ValueError("uc")
            elif word in (b"f", b"af"):
                state[word.decode()] = n
            elif word in (b"loch", b"hich", b"dbch"):
                state["run"] = word
            elif word == b"plain":
                state.update(f=None, af=None, run=None)
            elif word == b"deff":
                deff = n
            elif word == b"ansicpg" and n:
                stated = n
            elif word in (b"mac", b"pc", b"pca"):
                page = {b"mac": 10000, b"pc": 437, b"pca": 850}[word]
            elif word == b"fonttbl":
                state["table"] = True
            elif word == b"fmodern" and state["table"]:
                fonts.setdefault(state["f"], {})["modern"] = (start, pos)
            elif word in (b"fcharset", b"cpg") and state["table"] and n is not None:
                font = fonts.setdefault(state["f"], {})
                font["charset" if word == b"fcharset" else "cpg"] = n
                if n in EAST and word == b"fcharset" and "modern" in font:  # there a font of one width is for reading, and pandoc would take each sign for code
                    edits.append((*font["modern"], b"\\fnil "))
            elif word == b"rtf" and len(stack) > 1 and first:
                # pandoc refuses a document inside a document
                edits.append((start, pos, b""))
            elif word == b"fromhtml":
                html = True
            elif word == b"field" and first:
                state["field"] = True
            elif word == b"htmlrtf" and html and state["field"] and (data[start - 1] in b"}{\r\n" or edits and edits[-1][1] == start):
                # pandoc drops the text of a field that has anything after its result; next to a brace the switch can go and glue nothing
                edits.append((start, pos, b""))
            elif word == b"cell":
                cells.append((start, start + 5, b"\\tab"))
            elif word in (b"row", b"nestrow", b"intbl"):
                rows = True
    # pandoc drops cells that no row holds
    if not rows:
        edits += cells
    # and refuses a file that ends inside a group
    if stack:
        edits.append((len(data), len(data), b"}" * len(stack)))
    if not edits:
        return data
    out, done = [], 0
    for start, end, new in sorted(edits, key=lambda e: (e[0], e[1])):
        out += (data[done:start], new)
        done = end
    out.append(data[done:])
    return b"".join(out)


def unicode_rtf(data: bytes) -> bytes:
    """The same document with every sign above ASCII as \\uN, decoded with the code page that holds where it stands. Data that cannot be followed comes back unchanged."""
    if not re.match(rb"(?:\xef\xbb\xbf)?\s*\{\\rtf", data):
        return data
    try:
        return rewritten(data)
    except Exception:
        return data
