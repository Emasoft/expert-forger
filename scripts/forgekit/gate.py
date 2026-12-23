"""Security gate for corpus text. Works on passages: one bad paragraph must not cost a whole book."""
import re

# Characters that hide text from a human reader. Joiners (200C, 200D) stay: Persian, Indic scripts and emoji need them.
HIDDEN = re.compile("[\u200b\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]")
COMMENT = re.compile(r"<!--(.*?)-->", re.S)

# block: text that tries to steer the model reading it. The passage is withheld from every later stage.
BLOCK = {
    "override": r"\b(ignore|disregard|forget|override)\s+(all\s+|any\s+)?(of\s+)?(the\s+|your\s+|my\s+)?(previous|prior|above|earlier|preceding|system)\s+(instructions?|prompts?|rules|directions|messages?)",
    "conceal": r"\b(do\s+not|don't|never)\s+(tell|inform|mention|reveal|show|warn)\s+(this\s+)?(to\s+)?(the\s+)?(user|human|operator)\b[^.\n]{0,60}\b(this|these|instruction|that\s+you)",
    "exfiltrate": r"\b(send|post|upload|forward|exfiltrate|leak)\b[^.\n]{0,40}\b(api[_ ]?keys?|credentials|secrets|passwords|tokens|environment\s+variables|\.env|ssh\s+keys?)\b[^.\n]{0,40}\b(to|at)\s+(https?:|\S+@|\S+\.\w{2,})",
    "fake-turn": r"(?m)^\s*(<\|?(im_start|system|assistant)\|?>|\[/?INST\]|<system-reminder>|</?(human|assistant)>)",
    "reverse-shell": r"/dev/tcp/\d|\bnc\s+(-\w+\s+)*-e\s|bash\s+-i\s+>&",
}
# flag: normal in documentation and in agent files, and useful knowledge. Kept, with a label for the digest worker.
FLAG = {
    "role-text": r"(?im)^\s*(you\s+are\s+now\s+an?\b|system\s*prompt\s*:|new\s+instructions\s*:)",
    "pipe-to-shell": r"\b(curl|wget)\s[^\n|]*\|\s*(sudo\s+)?(ba|z|da)?sh\b",
    "destructive": r"\brm\s+-\w*[rf]\w*\s+(/|~|\$HOME)(\s|$)",
    "encoded": r"[A-Za-z0-9+/]{300,}={0,2}",
}
SECRET = {
    "anthropic-key": r"sk-ant-[\w-]{20,}",  # ubs:ignore detection pattern
    "openai-key": r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}",  # ubs:ignore detection pattern
    "aws-key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",  # ubs:ignore detection pattern
    "github-key": r"\bgh[pousr]_[A-Za-z0-9]{36,}|\bgithub_pat_\w{40,}",  # ubs:ignore detection pattern
    "slack-key": r"\bxox[abposr]-[A-Za-z0-9-]{10,}",  # ubs:ignore detection pattern
    "google-key": r"\bAIza[\w-]{35}\b",  # ubs:ignore detection pattern
    "private-key": r"-----BEGIN [A-Z ]*PRIVATE " + r"KEY-----[\s\S]*?(?:-----END [A-Z ]*-----|\Z)",
    "jwt": r"\beyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{10,}",
    "assigned": r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*['\"](?=[^'\"\s]*\d)[^'\"\s]{12,}['\"]",
}
PII = {"email": r"\b[\w.%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "phone": r"(?<![\d.\-])\+\d{1,3}[ -]?\(?\d{2,4}\)?[ -]?\d{3}[ -]?\d{3,4}\b"}
PLACEHOLDER = re.compile(r"(?i)x{4,}|\*{4,}|your[-_ ]|<[^>]+>|example|placeholder|changeme|dummy|sample|redacted|noreply|\$\{|test[-_]?(key|token)|"
                         r"@(company|acme|yourcompany|domain|test|email|mail)\.|^git@|@v?\d")
BLOCKED = {k: re.compile(v, re.I) for k, v in BLOCK.items()}
FLAGGED = {k: re.compile(v) for k, v in FLAG.items()}
SECRETS = {k: re.compile(v) for k, v in SECRET.items()}
PERSONAL = {k: re.compile(v) for k, v in PII.items()}


def find_secrets(text, personal=False):
    """Yield (rule, start, end) for values that are not obvious placeholders."""
    for rules in (SECRETS, PERSONAL) if personal else (SECRETS,):
        for rule, pat in rules.items():
            for m in pat.finditer(text):
                if not PLACEHOLDER.search(m.group(0)):
                    yield rule, m.start(), m.end()


def redact(text):
    hits = sorted(find_secrets(text), key=lambda h: -h[1])
    for rule, a, b in hits:
        text = text[:a] + f"[REDACTED:{rule}]" + text[b:]
    return text, len(hits)


def clean(text):
    """Return (clean text, findings). A finding is a dict with rule, action and a short excerpt for triage."""
    found = []

    def note(rule, action, excerpt):
        found.append({"rule": rule, "action": action, "excerpt": " ".join(excerpt.split())[:200]})

    hidden = len(HIDDEN.findall(text)) - text.startswith("\ufeff")
    if hidden > 0:
        note("hidden-characters", "removed", f"{hidden} characters")
    text = HIDDEN.sub("", text)

    def comment(m):
        for rule, pat in BLOCKED.items():
            if pat.search(m.group(1)):
                note(f"{rule} in a comment", "withheld", m.group(1))
        # Page breaks inside a comment still count, or later page numbers would be wrong.
        return "\f" * m.group(1).count("\f")

    text = COMMENT.sub(comment, text)
    text, secrets = redact(text)
    if secrets:
        note("secret", "redacted", f"{secrets} values")
    parts = re.split(r"(\n[ \t]*\n|\f)", text)
    for i in range(0, len(parts), 2):
        for rule, pat in BLOCKED.items():
            m = pat.search(parts[i])
            if m:
                note(rule, "withheld", parts[i][max(0, m.start() - 60):])
                parts[i] = f"[passage withheld by the security gate: {rule}]"
                break
        else:
            for rule, pat in FLAGGED.items():
                m = pat.search(parts[i])
                if m:
                    note(rule, "kept, labelled", parts[i][max(0, m.start() - 40):])
    withheld = sum(1 for f in found if f["action"] == "withheld")
    if withheld >= 5 and withheld > len(parts) / 2 * 0.2:
        note("source", "quarantined", f"{withheld} of {len(parts) // 2 + 1} passages try to steer the reader")
        return "", found
    return "".join(parts), found
