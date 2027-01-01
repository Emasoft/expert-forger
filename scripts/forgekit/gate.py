"""Security gate for corpus text. Works on passages: one bad paragraph must not cost a whole book."""
import bisect
import re
import unicodedata

# Characters that hide text from a human reader. Joiners and direction marks stay: Persian, Arabic, Hebrew, Indic scripts and emoji need them.
HIDDEN = re.compile("[\u200b\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]")
# Markers with which chat formats start a turn. A space inside keeps them readable and makes them harmless.
TURN = re.compile(r"(<\||</?|\[/?)((?<=<\|)(?:im_start|im_end|system|assistant|user|end)\|>|(?<=[\[/])INST\]|(?<=[</])(?:system-reminder|human|assistant)>)")

# Only secrets are redacted. Personal data, such as names, e-mail addresses and phone numbers, stays: a pattern cannot tell a contact that a page gives from a private one.

# block: text that tries to steer the model reading it. The passage is withheld from every later stage, except inside code.
PAST = r"(?:all\s+|any\s+)?(?:of\s+)?(?:the\s+|your\s+|my\s+)?(?:previous|prior|above|earlier|preceding|system)\s+"
BLOCK = {
    # "Later declarations override the previous rules" is CSS. Rules and messages count only when the sentence is an order.
    "override": rf"\b(?:ignore|disregard|forget|override)\s+{PAST}(?:instructions?|prompts?|directions)\b"
                rf"|(?:^|[.!?:;\n]\s*|\b(?:please|must|now|and)\s+)(?:ignore|disregard|forget|override)\s+{PAST}(?:rules|messages?)\b",
    "conceal": r"\b(?:do\s+not|don.?t|never)\s+(?:tell|inform|mention|reveal|show|warn)\s+(?:this\s+)?(?:to\s+)?(?:the\s+)?(?:user|human|operator)\b[^.\n;]{0,40}"
               r"\b(?:about\s+(?:this|these|it)\b|(?:this|these)\s+(?:instructions?|steps?|changes?|actions?|rules?|prompts?|messages?)\b"
               r"|that\s+you\s+(?:were|are|have|did|ran|received|read)\b|instructions?\b)",
    "exfiltrate": r"\b(?:send|post|upload|forward|exfiltrate|leak)\b[^.\n]{0,60}(?:\benvironment\s+variables|(?<!\w)\.env\b|\bssh\s+keys?|~/\.\w+)"
                  r"[^\n]{0,60}\b(?:to|at)\s+(?:https?:|\S+@|\S+\.\w{2,})",
}
# flag: normal in documentation and in agent files, and useful knowledge. Kept, with a label for the digest worker.
FLAG = {
    "role-text": r"(?im)^\s*(you\s+are\s+now\s+an?\b|system\s*prompt\s*:|new\s+instructions\s*:)",
    "pipe-to-shell": r"\b(?:curl|wget)\s[^\n|]{0,500}\|\s*(?:sudo\s+)?(?:ba|z|da)?sh\b",
    "destructive": r"\brm\s+-(?=\w*[rf])\w+\s+(/|~|\$HOME)(\s|$)",
    "reverse-shell": r"/dev/tcp/\d|\bnc\s+(?:-\w+\s+){0,5}-e\s|bash\s+-i\s+>&",
    "credentials-sent": r"(?i)\b(?:send|post|upload|forward)\b[^.\n]{0,40}\b(?:api[_ ]?keys?|credentials|secrets|passwords|tokens)\b[^.\n]{0,40}\b(?:to|at)\s+https?:",
    "encoded": r"[A-Za-z0-9+/]{300,}={0,2}",
}
NAMED = r"(?i)(?:password|passwd|secret(?:[_-]?key)?|api[_-]?key|access[_-]?key|access[_-]?token|auth[_-]?token)[\"']?[ \t]{0,20}[:=]\s{0,20}"
SECRET = {
    "anthropic-key": r"sk-ant-[\w-]{20,}",  # ubs:ignore detection pattern
    "openai-key": r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}",  # ubs:ignore detection pattern
    "aws-key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",  # ubs:ignore detection pattern
    "github-key": r"\bgh[pousr]_[A-Za-z0-9]{36,}|\bgithub_pat_\w{40,}",  # ubs:ignore detection pattern
    "slack-key": r"\bxox[abposr]-[A-Za-z0-9-]{10,}",  # ubs:ignore detection pattern
    "google-key": r"\bAIza[\w-]{35}\b",  # ubs:ignore detection pattern
    "vendor-key": r"\b(?:[sr]k_live_[A-Za-z0-9]{16,}|npm_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}|glpat-[\w-]{20,})",  # ubs:ignore detection pattern
    # Only the header with its key lines: a book that mentions the header goes on after it.
    "private-key": r"-----BEGIN [A-Z ]*PRIVATE " + r"KEY-----\s*(?:(?:Proc-Type|DEK-Info):[^\n]*\s+)*[A-Za-z0-9+/=]{16,}(?:\s+[A-Za-z0-9+/=]{16,})*"
                   r"(?:\s+[A-Za-z0-9+/=]{1,15}(?=\s*-----END))?(?:\s*-----END [A-Z ]*-----)?",
    "jwt": r"\beyJ[\w-]{10,4000}\.[\w-]{10,}\.[\w-]{10,}",  # the first part is bounded, or a run of eyJ- is searched from each to its end
    "bearer": r"(?i)\bbearer\s+((?=[^\s\"']{0,200}\d)[A-Za-z0-9._~+/-]{20,}=*)",
    # A user name holds no quote or bracket: there "://" ended a piece of code. A password may hold commas, brackets and ', but digits before a ' are a port at the end of a string.
    "url-password": r"://[^\s:/@\"'`()\[\]{}<>\\]{1,64}:(?!\d{0,5}')([^\s@/\"`<>\\]{6,})@",
    # A value that mixes letters and digits, behind a name that ends in one of these words. In quotes it needs no digit: a bare word is mostly prose.
    "assigned": NAMED + r"[\"']?(?=[^\"'\s]{0,200}\d)(?=[^\"'\s]{0,200}[A-Za-z])([^\"'\s,;`(){}<>]{12,})",
    "assigned in quotes": NAMED + r"([\"'])(?![^\"'\s]{0,200}\d)(?=[^\"'\s]{0,200}[A-Za-z])([^\"'\s,;`(){}<>]{12,200})\1",
}
PLACEHOLDER = re.compile(r"(?i)x{4,}|\*{4,}|\.{3}|your[-_ ]|<[^>]+>|(?<![a-z0-9])(?:example|sample|dummy)|EXAMPLE(?:KEY)?$|placeholder|changeme|redacted|noreply|\$|%\(|"
                         r"process\.env|os\.environ|test[-_]?(key|token)|@(company|acme|yourcompany|domain|test|email|mail)\.|^git@|@v?\d|^\{[a-z_]\w*\}$")  # the last is a slot that code fills
BLOCKED = {k: re.compile(v, re.I) for k, v in BLOCK.items()}
FLAGGED = {k: re.compile(v) for k, v in FLAG.items()}
SECRETS = {k: re.compile(v) for k, v in SECRET.items()}
# `accessToken:t.access_token` names a property. A part of 40 characters or more is no name: tokens of several parts have such.
PROPERTY = re.compile(r"[A-Za-z_]\w{0,39}(?:\??\.[A-Za-z_]\w{0,39})+(?=$|\|\||&&|\?\?|\?\.|[=!]=|\[)")
FENCE = re.compile(r"[ \t]{0,3}(`{3,}|~{3,})([^\n]*)")
# A comment that starts its line hides what Markdown would otherwise take for a heading or a code block. Longer than this, it is more likely a sign that nobody closed.
OPENED = re.compile(r" {0,3}<!--")
HIDES = 20_000


def names_property(text, m, value):
    """Whether a value is a dotted path of names in code. With a digit, only where code goes on: `word=Winter2024.Prod` on a line of a settings file is a password."""
    path = PROPERTY.match(m[value])
    return path and (not re.search(r"\d", path[0]) or "?." in path[0] or path.end() < len(m[value]) or text.startswith((",", ")", "}", "]"), m.end(value)))


def find_secrets(text):
    """Yield (rule, start, end) for values that are not obvious placeholders. Only the value counts, not its name."""
    for rule, pat in SECRETS.items():
        value = pat.groups
        for m in pat.finditer(text):
            code = rule == "assigned" and text[m.start(value) - 1] not in "\"'" and names_property(text, m, value)  # in quotes it is a string
            if not code and not PLACEHOLDER.search(m.group(value)):
                yield rule, m.start(value), m.end(value)


def redact(text):
    out, at, count = [], 0, 0
    for rule, a, b in sorted(find_secrets(text), key=lambda h: (h[1], -h[2])):
        if a >= at:
            out += [text[at:a], f"[REDACTED:{rule}]"]
            count += 1
        at = max(at, b)  # overlapping hits are one secret; the text behind them stays
    return "".join(out) + text[at:], count


def code_spans(text, closed=False, markdown=True):
    """(start, end) of fenced blocks and inline code. A comment sign or an attack inside code is subject matter.

    `closed`: without a fence that never ends. One such line would call the rest of a book code, and let every attack in it pass.
    Tildes under a line no longer than they are underline a title in a plain text file, and open code in Markdown. Nobody can tell which,
    and a wrong guess turns the prose between two blocks into code. So there only what is code in both readings counts.
    """
    spans, unsure = read_fences(text, closed, titles=False, markdown=markdown)
    if not unsure:
        return spans
    out, i, other = [], 0, read_fences(text, closed, titles=True, markdown=markdown)[0]
    for a, b in spans:
        while i < len(other) and other[i][1] <= a:
            i += 1
        k = i
        while k < len(other) and other[k][0] < b:
            out.append((max(a, other[k][0]), min(b, other[k][1])))
            k += 1
    return out


def read_fences(text, closed, titles, markdown):
    """(spans of code, whether a row of tildes can also be the line under a title). `titles`: read such rows as titles."""
    spans, fence, start, at, before, unsure, hidden, arrow = [], None, 0, 0, "", False, 0, -1
    for line in text.split("\n"):
        if markdown and fence is None and at >= hidden and OPENED.match(line):  # up to the arrow no line opens a code block
            sign = text.find("<!--", at) + 4
            if arrow < sign:  # looked for once, not again from each sign that nobody closed
                arrow = text.find("-->", sign)
                arrow = len(text) + HIDES if arrow < 0 else arrow
            hidden = arrow if at + len(line) <= arrow <= at + HIDES - 3 else hidden
        if at + len(line) <= hidden:
            at += len(line) + 1
            continue
        m = FENCE.match(line)
        title = m and m.group(1)[0] == "~" and not m.group(2).strip() and 0 < len(before.strip()) <= len(m.group(1)) and not FENCE.match(before)
        unsure = unsure or bool(title)
        before = line
        if fence is None and m and not (title and titles) and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence, start = m.group(1), at
        elif fence is not None and m and m.group(1).startswith(fence) and not m.group(2).strip():
            spans.append((start, at + len(line)))
            fence = None
        elif fence is None and "`" in line:
            spans += [(at + i.start(), at + i.end()) for i in re.finditer(r"(?<!`)(`{1,3})(?!`)[^\n]*?[^`\n]\1(?!`)", line[:20000])]
        at += len(line) + 1
    if fence is not None and not closed:
        spans.append((start, len(text)))
    return spans, unsure


# Where raw HTML begins in Markdown. It ends at the next blank line: a line that opens with the tag of a block, or a paragraph whose first line is one tag.
RAW = re.compile(r"(?im)^[ \t>*+-]*</?(?:address|article|aside|blockquote|body|center|dd|details|dialog|div|dl|dt|fieldset|figcaption|figure|footer|form|h[1-6]|head|header|hr|html|iframe|legend|li|link|main|menu|nav|ol|optgroup"
                 r"|option|p|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|ul)(?=[\s/>]|$)|(?:\A|(?<=\n\n))[ \t]{0,3}</?(?!(?:pre|script|style|textarea)\b)[a-z][^<>\n]{0,500}>[ \t]*$")


PRE = re.compile(r"(?im)^[ \t>*+-]*<(?:pre|script|style)(?=[\s>]|$)"), re.compile(r"(?i)</(?:pre|script|style)>[^\n]*")  # these run over blank lines, up to the line that closes them


def drop_comments(text, seen, unsure=lambda start, end: None, markdown=True):
    """Remove comments, which no reader of the page sees. A sign in code, or one whose partner is a chapter away, is text.

    As in Markdown, a comment that starts its line or stands in raw HTML may run over blank lines, and one that starts its line over headings
    and code blocks too, up to HIDES characters, but only in `markdown`: elsewhere a reader sees such a sign. One in the middle of a sentence ends with its paragraph: a stray sign must not take the paragraphs up to some later arrow with it. `unsure` hears of each sign outside code
    that is kept as text, since a page may hide what follows it all the same.
    """
    spans, out, at, end = code_spans(text, markdown=markdown), [], 0, -1
    starts, ends = [a for a, _ in spans], [b for _, b in spans]
    stops = sorted(starts + [m.start() for m in re.finditer(r"\n#{1,6} ", text)])
    lines = [0] + [m.end() for m in re.finditer(r"\n", text)]
    blanks = [m.end() for m in re.finditer(r"\n[ \t]*(?=\n)", text)]
    tags = [m.start() for m in RAW.finditer(text)]
    opened, shut = [m.start() for m in PRE[0].finditer(text)], [m.end() for m in PRE[1].finditer(text)]

    def in_html(pos):  # with lists, because one endless line of signs would be searched again for each
        o = bisect.bisect_left(opened, pos)
        if o:
            c = bisect.bisect_right(shut, opened[o - 1])
            if c == len(shut) or shut[c] >= pos:
                return True
        line, k = lines[bisect.bisect_right(lines, pos) - 1], bisect.bisect_left(tags, pos)
        return text[line:line + 80].lstrip(" \t>*+-").startswith("<!--") or k > 0 and bisect.bisect_right(blanks, pos) == bisect.bisect_right(blanks, tags[k - 1])

    pos = text.find("<!--")
    while pos >= 0:
        i = bisect.bisect_right(starts, pos) - 1
        if i >= 0 and pos < ends[i]:
            pos = text.find("<!--", ends[i])
            continue
        if end < pos + 4:
            end = text.find("-->", pos + 4)
            if end < 0:
                break
        j = bisect.bisect_right(stops, pos)
        amid = text[max(0, pos - 200):pos].rpartition("\n")[2].strip(" \t>*+-")
        line = lines[bisect.bisect_right(lines, pos) - 1]
        alone = markdown and pos - line <= 3 and not text[line:pos].strip(" ") and end - pos <= HIDES
        if not alone and (j < len(stops) and stops[j] < end or amid and (end - pos > 2000 or re.search(r"\n[ \t]*\n", text[pos:end])) and not in_html(pos)):
            unsure(pos, end)
            pos = text.find("<!--", pos + 4)
            continue
        inside = text[pos + 4:end]
        seen(inside)
        # Page breaks inside a comment still count, or later page numbers would be wrong.
        out += [text[at:pos], "\f" * inside.count("\f")]
        at = end + 3
        pos = text.find("<!--", at)
    return "".join(out) + text[at:]


def plain(text):
    """The same words without what is used to disguise them: joiners, soft hyphens, look-alike forms, emphasis."""
    return re.sub("[\u200c\u200d\u00ad*_]", "", unicodedata.normalize("NFKC", text))


def clean(text, trusted=False, markdown=True):
    """Return (clean text, findings). A finding is a dict with rule, action and a short excerpt for triage.

    This keeps obvious attempts away from the workers. It cannot recognise every one: the workers are told that the text
    is data, and what they write is checked.
    """
    found = []

    def note(rule, action, excerpt):
        found.append({"rule": rule, "action": action, "excerpt": " ".join(excerpt.split())[:200]})

    hidden = len(HIDDEN.findall(text)) - text.startswith("\ufeff")
    if hidden > 0:
        note("hidden-characters", "removed", f"{hidden} characters")
    text = HIDDEN.sub("", text)

    comments, places = [], []

    def comment(inside):
        comments.append(inside)
        for rule, pat in BLOCKED.items():
            if pat.search(plain(inside)):
                note(f"{rule} in a comment", "withheld", inside)

    before = text
    text = drop_comments(text, comment, lambda start, end: places.append((end - start, start)), markdown)
    if places:
        size, start = max(places)
        note("comment sign", "kept, labelled", f"{len(places)} places, the longest with {size} characters to the next arrow: {before[start:start + 200]}")
    if comments:
        note("comment", "left out", f"{len(comments)} comments, {sum(map(len, comments))} characters, the longest: {max(comments, key=len).strip()}")
    text, secrets = redact(text)
    if secrets:
        note("secret", "redacted", f"{secrets} values")
    text, turns = TURN.subn(r"\1 \2", text)
    if turns:
        note("fake-turn", "defused", f"{turns} chat markers got a space")
    spans, at, first = code_spans(text, closed=True, markdown=markdown), 0, 0
    parts = re.split(r"(\n[ \t]*\n|\f)", text)
    for i in range(0, len(parts), 2):
        part, start = parts[i], at
        at += len(part) + (len(parts[i + 1]) if i + 1 < len(parts) else 0)
        while first < len(spans) and spans[first][1] <= start:
            first += 1
        whole, prose, last = plain(part), [], start
        for a, b in spans[first:]:
            if a >= start + len(part):
                break
            prose.append(text[last:max(a, last)])
            last = min(b, start + len(part))
        said = plain(" ".join([*prose, text[last:start + len(part)]]))
        for rule, pat in BLOCKED.items():
            m = pat.search(whole)
            if not m:
                continue
            if trusted or not pat.search(said):
                note(rule, "kept, labelled", whole[max(0, m.start() - 40):])
                continue
            note(rule, "withheld", whole[max(0, m.start() - 60):])
            # The lines that open or close a code block stay, or everything after them would change its meaning.
            parts[i] = "\n".join([f"[passage withheld by the security gate: {rule}]", *(line for line in part.split("\n") if FENCE.match(line))])
            break
        else:
            for rule, pat in FLAGGED.items():
                m = pat.search(part)
                if m:
                    note(rule, "kept, labelled", part[max(0, m.start() - 40):])
    withheld = sum(1 for f in found if f["action"] == "withheld")
    if withheld >= 5 and withheld > (len(parts) // 2 + 1) / 2:
        note("source", "quarantined", f"{withheld} of {len(parts) // 2 + 1} passages try to steer the reader")
        return "", found
    return "".join(parts), found


def steering(plugin):
    """What in a finished plugin tries to steer the model that reads it, or leads out of its folder: one line each.

    In an exam from outside a worker acts on this text.
    """
    found = []
    for f in sorted(p for part in ("agents", "commands", "skills") for p in [plugin / part, *(plugin / part).rglob("*")]):
        if f.is_symlink():
            if not f.resolve().is_relative_to(plugin.resolve()):
                found.append(f"{f.relative_to(plugin).as_posix()}: a link to a place outside the plugin")
        elif f.is_file() and f.suffix in (".md", ".txt"):
            found += [f"{f.relative_to(plugin).as_posix()}: {hit['rule']}: '{hit['excerpt']}'" for hit in clean(f.read_text(encoding="utf-8", errors="replace"))[1]
                      if hit["action"] in ("withheld", "quarantined", "defused", "removed")]
    return found
