"""Create a workspace, find knowledge sources (local skills, GitHub, files, URLs) and copy them in with provenance."""
import collections
import contextlib
import filecmp
import fnmatch
import functools
import hashlib
import http.client
import ipaddress
import itertools
import json
import math
import os
import re
import shlex
import shutil
import socket
import stat
import subprocess
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

from . import concepts
from .convert import ASCIIDOC, EBOOKS, READABLE, WESTERN, encoding, not_western
from .convert import DOCUMENTS as DOC_EXT
from .core import (
    NAME,
    ForgeError,
    frontmatter,
    plugin_name,
    read_json,
    read_jsonl,
    short_hash,
    tokens,
    write_json,
    write_jsonl,
    write_text,
)
from .gate import HIDDEN, clean, redact
from .licence import (
    IMAGES,
    MODES,
    a_book,
    detect,
    exceptions,
    is_licence,
    licence_file,
    parts,
    published,
    recognise,
    reuse_mode,
)
from .state import content

# Authority, highest first. DIGEST and MERGE rank conflicting claims by it.
RANK = {"official": 9, "standard": 9, "changelog": 8, "book": 7, "paper": 7, "guide": 6, "skill": 5, "agent": 5,
        "repo": 4, "tutorial": 3, "notes": 3, "qa": 2}
TOOL_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", ".idea", ".trashcan", ".janitor"}
# These names are also ordinary words: a skill or a chapter can be called so. Only a project file beside it makes such a folder build output.
OUTPUT_DIRS = {"build", "dist", "target"}
PROJECT_FILES = ("package.json", "pyproject.toml", "setup.py", "Cargo.toml", "pom.xml", "build.gradle", "build.gradle.kts", "build.sbt", "CMakeLists.txt", "Makefile", "go.mod")
# Names of files that may hold credentials, and folders that hold nothing else. Both are compared without case.
SECRET_FILES = (".env", ".env.*", "*.env", ".envrc", "*.pem", "*.key", "*.p12", "*.pfx", "id_rsa*", "id_ed25519*", "id_ecdsa*", "id_dsa*", ".netrc", ".npmrc", ".pypirc",
                "credentials", "credentials*.json", ".git-credentials", "secrets.yaml", "secrets.yml", "secrets.json", "secrets.toml", "service[-_]account*.json", "*.kdbx", "*.keychain*", ".*_history")
SECRET_DIRS = {".ssh", ".aws"}
CODE_HOMES = {"scripts", "hooks", "references", "examples", "templates", "assets", "agents", "commands", "skills", "rules"}
MAX_FILE = 200 * 1024 * 1024
MAX_URL = 60 * 1024 * 1024
FETCH_SECONDS = 600  # for a page as a whole: the time limit of a socket starts again with every byte that comes
OFFICE = "application/vnd.openxmlformats-officedocument."
PAGE_TYPES = {"text/html": ".html", "application/xhtml+xml": ".html", "application/pdf": ".pdf", "text/markdown": ".md", "application/epub+zip": ".epub", "application/json": ".json",
              f"{OFFICE}wordprocessingml.document": ".docx", f"{OFFICE}presentationml.presentation": ".pptx"}
# What an examination from outside leaves open. The audit repeats it.
UNKNOWN = "So nobody can say here whether its rules rest on evidence, how well it uses what it was built from, or whether it repeats text that its sources do not allow to copy."


def keep_out(ws):
    """Tools of the project around a run go through its folders too: git would commit private books, rg print the corpus, and pytest run the tests that came with a source."""
    for name, text in ((".gitignore", "*\n"), (".ignore", "sources/\npackets/\nchunks.jsonl\n"), ("conftest.py", 'collect_ignore_glob = ["*"]  # nothing in a forge run is a test of yours\n')):
        if not (ws.root / name).exists():
            write_text(ws.root / name, text)


def init(ws, name, subject, audience, tasks, examine=None):
    if not NAME.match(name):
        raise ForgeError("the name must be kebab-case, for example postgres-tuning-expert")
    if ws.brief.exists():
        raise ForgeError(f"{ws.brief} exists; continue that run or choose another name")
    plugin = examinable(examine) if examine else None
    ws.sources.mkdir(parents=True, exist_ok=True)
    keep_out(ws)
    write_json(ws.brief, {"name": name, "subject": subject, "audience": audience, "tasks": tasks,
                          "created": time.strftime("%Y-%m-%d"), **({"examines": str(plugin)} if plugin else {})})
    write_text(ws.map, "topic\tpriority\ttitle\tquestions\n")
    if not plugin:
        return f"workspace {ws.root}; next: fill {ws.map.name} (topic, core|common|rare, title, questions split by ' | ')"
    twins = [p.parents[1] for p in ws.root.parent.glob(f"*/out/{plugin_name(plugin)}")]
    return "\n".join([f"workspace {ws.root}, to examine {plugin}. Nothing is written into that folder, and the plugin is not loaded.",
                      f"The sources it was built from are not at hand. {UNKNOWN}",
                      *(f"note: {run} forged a plugin of this name. If this is a copy of it, that run can check all of this: use -w {run}" for run in twins),
                      "next: expert-forge check-plugin"])


def examinable(target):
    """The folder of a finished plugin from elsewhere. One that was forged here has a run that can check more."""
    plugin = Path(target).expanduser().resolve()
    if not [*plugin.glob("agents/*.md"), *plugin.glob("skills/*/SKILL.md")]:
        raise ForgeError(f"{target} holds no agents/*.md and no skills/*/SKILL.md: nothing in it can take an exam")
    run = plugin.parents[1] if len(plugin.parents) > 1 else plugin
    if plugin.parent.name == "out" and (run / "brief.json").exists():
        raise ForgeError(f"{plugin.name} was forged in {run}, which can check more than an examination from outside: go on there with -w {run}")
    return plugin


# ---------------------------------------------------------------- copying

def wanted(rel, include):
    """In a repository keep documents everywhere, and code only where it is part of a skill or a plugin.

    In a pattern `*` also stands for `/`, and `**/` for no folder too.
    """
    if include:
        return any(fnmatch.fnmatch(rel.as_posix(), p) for g in include for p in (g, g.replace("**/", "")))
    return Path(unpacked(rel.name)).suffix.lower() in DOC_EXT or bool(CODE_HOMES & set(rel.parts[:-1]))


RUN = {"brief.json", "map.tsv", "sources"}  # what lies in the workspace of a run


def project_beside(folder):
    """The project file beside a folder named for build output, or None."""
    return next((name for name in PROJECT_FILES if (folder.parent / name).exists()), None) if folder.name in OUTPUT_DIRS else None


WRITTEN = {".md", ".mdx", ".markdown", ".rst", ".txt"} | ASCIIDOC


def written(folder):
    """Whether only what somebody writes lies in it, with pictures and a licence: a build leaves pages, programs or archives."""
    found = False
    for f in folder.rglob("*"):
        if f.suffix.lower() in WRITTEN:
            found = True
        elif f.is_file() and f.suffix.lower() not in IMAGES and not is_licence(f.name) and f.name != ".DS_Store":
            return False
    return found


def generated(folder):
    """Why nobody wrote what lies in this folder for a reader, or None."""
    if folder.name in TOOL_DIRS:
        return "made by a tool"
    if all((folder / name).exists() for name in RUN):  # its corpus is other people's text, its drafts are ours
        return "the workspace of a run"
    if folder.name == "venv" and (folder / "pyvenv.cfg").exists():
        return "a Python environment"
    beside = project_beside(folder)
    if not beside or not (folder / "CACHEDIR.TAG").exists() and (any(folder.rglob("SKILL.md")) or written(folder)):
        return None
    return f"build output beside {beside}, {sum(f.suffix.lower() in DOC_EXT for f in folder.rglob('*'))} documents in it"


CLOSED = "cannot be read"
SECRET = "may hold credentials"
ODD = "its name holds control characters"
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")  # a line break in a name would start a line of its own


def told(text, limit=None):
    """A name or a description that somebody else wrote, as the forger may read it: on one line, and judged by the gate."""
    line = CONTROL.sub(" ", HIDDEN.sub("", str(text or "")))
    # Nothing in a name or a description is an example of code, so the marks of code do not excuse an order.
    rule = next((found["rule"] for found in clean(re.sub(r"`|^\s*~{3,}", "", line))[1] if found["action"] == "withheld"), None)
    return f"[withheld by the security gate: {rule}]" if rule else redact(line)[0][:limit]


def holds_secrets(name):
    """By its name alone. macOS and Windows take .ENV for .env."""
    return any(fnmatch.fnmatchcase(name.lower(), g) for g in SECRET_FILES)


def refuse_secret(real, name):
    """For what is added by name. The copy of a folder leaves the same out."""
    if SECRET_DIRS & {p.lower() for p in real.parts} or real.is_file() and holds_secrets(real.name):
        raise ForgeError(f"{name} {SECRET}: it is not copied")


def copy_in(src, dst, include=None, everything=True):
    """Copy regular files only. A symlink in an untrusted repository can point at any private file on this machine.

    Returns the number of files, what was left out with the reason (folders that a reader may miss come first), and how many
    files of each top folder the choice of files did not take.
    """
    copied, skipped, tools, rest = 0, [], [], collections.Counter()
    src = Path(src)
    if src.is_file():
        if src.is_symlink():
            src = src.resolve()
        if CONTROL.search(src.name):
            return 0, [(CONTROL.sub(" ", src.name), ODD)], rest
        dst.mkdir(parents=True, exist_ok=True)
        take(src, dst / src.name)
        return 1, skipped, rest
    left, into = [], dst.parent.resolve()

    def closed(error):
        left.append((f"{Path(error.filename).relative_to(src).as_posix()}/", CLOSED))

    for folder, dirs, files in os.walk(src, onerror=closed, followlinks=False):
        kept = []
        for name in sorted(dirs):
            d = Path(folder) / name
            why = "symlink" if d.is_symlink() else ODD if CONTROL.search(name) else SECRET if name.lower() in SECRET_DIRS else CLOSED if not os.access(d, os.R_OK | os.X_OK) else "this copy goes there" if d.resolve() == into else generated(d)
            if why:
                if name not in (".git", ".hg", ".svn"):  # the history of a project is no part of it that somebody could miss
                    (tools if name in TOOL_DIRS else left).append((f"{d.relative_to(src).as_posix()}/", why))
            else:
                kept.append(name)
        dirs[:] = kept
        for name in sorted(files):
            f = Path(folder) / name
            rel = f.relative_to(src)
            if f.is_symlink():
                skipped.append((rel.as_posix(), "symlink"))
            elif CONTROL.search(name):
                skipped.append((rel.as_posix(), ODD))
            elif holds_secrets(name):
                skipped.append((rel.as_posix(), SECRET))
            elif not os.access(f, os.R_OK):
                skipped.append((rel.as_posix(), CLOSED))
            elif f.stat().st_size > MAX_FILE:
                skipped.append((rel.as_posix(), "over 200 MB"))
            elif everything and not include or wanted(rel, include):
                (dst / rel).parent.mkdir(parents=True, exist_ok=True)
                take(f, dst / rel)
                copied += 1
            else:
                rest[f"{rel.parts[0]}/" if len(rel.parts) > 1 else "./"] += 1
    return copied, [(CONTROL.sub(" ", name), why) for name, why in left + skipped + tools], rest


BOOKS = {".pdf", ".epub", ".fb2"} | EBOOKS


def unpacked(name):
    """FictionBook usually comes as x.fb2.zip: the name of what is in it."""
    return name[:-4] if name.lower().endswith(".fb2.zip") else name


def take(src, dst):
    """Copy one file, a packed FictionBook without its archive."""
    if unpacked(src.name) != src.name:
        try:
            with zipfile.ZipFile(src) as z:
                inside = [i for i in z.infolist() if i.filename.lower().endswith(".fb2")]
                if len(inside) == 1 and inside[0].file_size <= MAX_FILE:
                    dst.with_name(unpacked(dst.name)).write_bytes(z.read(inside[0]))
                    return
        except (zipfile.BadZipFile, RuntimeError, OSError):  # damaged or with a password: the copy as it is becomes a named gap
            pass
    shutil.copyfile(src, dst)


def guess_kind(path, copy, rest=()):
    """`copy` holds what was taken from the path and `rest` counts what the choice of files left behind: a folder is judged by both."""
    path = Path(path)
    if path.is_dir():
        if (path / "SKILL.md").exists():
            return "skill"
        # Books only if all that was taken besides them is pictures, licences and hidden files. No list of endings knows every
        # program (Dockerfile, main.zig), and a book counts as firm, so whatever is in doubt is a repository.
        files = [f for f in copy.rglob("*") if f.is_file()]
        other = [f for f in files if f.suffix.lower() not in BOOKS | IMAGES and not is_licence(f.name) and not f.name.startswith(".")]
        return "book" if not rest and not other and any(f.suffix.lower() in BOOKS for f in files) else "repo"
    if Path(unpacked(path.name)).suffix.lower() in BOOKS:
        return "book"
    if path.suffix == ".md":
        meta = frontmatter(path.read_text(encoding="utf-8", errors="replace"))[0]
        if meta.get("name") and meta.get("description"):
            return "agent"
    return "notes"


GIVEN = ("kind", "title", "date", "version", "license")


def unpinned(origin):
    """The address without the commit: a folder of a repository stays the same source when the repository moves on."""
    return re.sub(r"(?<=/tree/)[0-9a-f]{40}(?=/|$)", "", origin)


def difference(old, new):
    """How the files of two folders differ, in words; empty if they do not."""
    a, b = ({p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()} for d in (old, new))
    counts = {"changed": sum(not filecmp.cmp(old / f, new / f, shallow=False) for f in a & b), "new": len(b - a), "gone": len(a - b)}
    return ", ".join(f"{n} {word}" for word, n in counts.items() if n)


def register(ws, src, origin, meta, include=None, everything=True, found=None):
    """Copy a source and list it. One that is listed already is read afresh under its old id, so that unchanged sections keep theirs.

    `meta` is what the user says, and holds until the user says otherwise; `found` is what the way here showed.
    """
    if meta.get("kind") and meta["kind"] not in RANK:
        raise ForgeError(f"unknown kind '{meta['kind']}'; use one of: {', '.join(RANK)}")
    keep_out(ws)
    rows = read_jsonl(ws.sources_db)
    same = [r for r in rows if unpinned(r["origin"]) == unpinned(origin)]
    old = next((r for r in same if not r.get("skip")), None)
    sid = old["sid"] if old else "s" + short_hash(origin, 6)
    said = {k: meta[k] for k in GIVEN if meta.get(k)}
    # A list from before `given` existed does not tell what the user said, so all of it counts.
    kept = {k: old[k] for k in old.get("given", GIVEN) if k not in said and old.get(k) not in (None, "", "unknown")} if old else {}
    known = {**(found or {}), **kept, **said}
    home, fresh = ws.sources / sid, ws.sources / f"{sid}.new"

    def enter(row):
        write_jsonl(ws.sources_db, [row if r is old else r for r in rows if r is old or r not in same] + ([] if old else [row]))

    licence = known.get("license") or detect(src)
    reuse = reuse_mode(licence)
    own = detect(src) if "license" in kept else "unknown"
    strictness = MODES.index
    warning = (f"; WARNING: it stays under {licence}, as before, but the source itself now says {own}: if that holds, add it again with --license"
               if own != "unknown" and strictness(reuse_mode(own)) > strictness(reuse) else "")
    if reuse == "forbidden":
        enter({"sid": sid, "origin": origin, "skip": f"licence: {licence}"})
        shutil.rmtree(home, ignore_errors=True)
        shutil.rmtree(ws.sources / ".converted", ignore_errors=True)  # its text would wait there for the next ingest
        forget(ws)
        return f"{sid} skipped: the licence forbids this use" + ("; its copy is gone, run ingest again" if old else "")
    shutil.rmtree(fresh, ignore_errors=True)
    try:
        copied, skipped, rest = copy_in(src, fresh, include, everything)
        if not copied:
            raise ForgeError(f"{told(origin)}: no usable file found" + "".join(f"; {told(a)} ({b})" for a, b in skipped[:3]))
        row = {"sid": sid, "origin": origin, "kind": known.get("kind") or guess_kind(src, fresh, rest), "title": CONTROL.sub(" ", known.get("title") or Path(src).name),
               "date": known.get("date", ""), "version": known.get("version", ""), "license": licence, "reuse": reuse,
               "files": copied, "alone": Path(src).is_file(), "content": content(fresh), "added": time.strftime("%Y-%m-%d")}
        stricter = parts(src, licence, fresh)
        if stricter:
            row["parts"] = stricter
        not_taken = ""
        if rest:
            why = "that no --include pattern takes" if include else "that are neither documents nor part of a skill"
            where = ", ".join(f"{told(top)} {n}" for top, n in rest.most_common(3))
            more_folders = f" and {len(rest) - 3} more folders" if len(rest) > 3 else ""
            not_taken = f"not taken: {sum(rest.values())} files {why}, in {where}{more_folders}"
        if skipped or rest:
            row["left_out"] = [not_taken] * bool(rest) + [f"{told(a)}: {b}" for a, b in skipped]  # first, so that the audit's cut of a long list does not lose it
        if known.get("commit"):
            row["commit"] = known["commit"]
        row["given"] = [k for k in GIVEN if k in said or k in kept]  # also when empty: without it, a list counts as one from an older version
        news = ""
        if old:
            files = difference(home, fresh)
            if old.get("trusted") and not files:
                row["trusted"] = True
            if not files and {**row, "added": ""} == {**old, "added": ""}:
                return f"{sid} is already in the corpus, and nothing in it has changed ({told(origin)})"
            news = (f"; read again, files: {files or 'as before'}" + (f"; still as you said before: {', '.join(f'{k} {v}' for k, v in kept.items())}" if kept else "") + warning
                    + ("; the gate is on again, because the text you trusted has changed" if old.get("trusted") and files else "") + "; run ingest again")
        shutil.rmtree(home, ignore_errors=True)
        fresh.rename(home)
        forget(ws)
    finally:
        shutil.rmtree(fresh, ignore_errors=True)
    enter(row)
    # A book of somebody else and a manual of one's own look the same from here: say what the user can do.
    own_way = not origin.startswith("http") and (any(a_book(home / part) for part in stricter) or licence == "unknown" and published(Path(src)))
    hint = "; a book takes no licence from its folder: to quote a text that you wrote, add that file by itself with --license own" if own_way else ""
    if recognise(licence) == "own":  # a model wrote it for a note that merely lay in the user's folder
        hint += "; own means that it may be copied word for word, and only the user can say so: if the user did not, add it again with --license unknown"
    more = len(skipped) - 8
    note = f"; left out {len(skipped)}: " + ", ".join(f"{told(a)} ({b})" for a, b in skipped[:8]) + (f" and {more} more, listed in {ws.sources_db.name}" if more > 0 else "") if skipped else ""
    note += f"; {not_taken}" if not_taken else ""
    return f"{sid} {row['kind']} '{told(row['title'])}' files={copied} licence={licence} reuse={reuse}{news}{note}{exceptions({told(part): lic for part, lic in stricter.items()})}{hint}"


def add(ws, target, meta):
    ws.need(ws.brief, "run expert-forge init first")
    if re.match(r"^https?://", target):
        return add_url(ws, target, meta)
    path = Path(target).expanduser()
    if not path.exists():
        raise ForgeError(f"{target} not found")
    if not os.access(path, os.R_OK):
        raise ForgeError(f"{path.name} {CLOSED}")
    refuse_secret(path.resolve(), target)
    return register(ws, path, meta.get("origin") or str(path.resolve()), meta)


def forget(ws):
    """Delete the pages that OCR read from files which no source holds any more. Two sources can hold the same book."""
    kept = [*(ws.sources / ".ocr").glob("*-*")]
    held = {hashlib.sha256(f.read_bytes()).hexdigest()[:16] for f in ws.sources.rglob("*") if f.suffix.lower() == ".pdf" and f.is_file()} if kept else set()
    for pages in kept:
        if pages.name.split("-")[0] not in held:
            shutil.rmtree(pages)


def remove(ws, sid):
    rows = read_jsonl(ws.sources_db)
    if not any(r["sid"] == sid for r in rows):
        raise ForgeError(f"no source {sid}")
    write_jsonl(ws.sources_db, [r for r in rows if r["sid"] != sid])
    if (ws.sources / sid).is_dir():
        shutil.rmtree(ws.sources / sid)
    shutil.rmtree(ws.sources / ".converted", ignore_errors=True)
    forget(ws)
    return f"removed {sid}; run ingest again, then status: it names each step until no text rests on this source"


# ---------------------------------------------------------------- URLs

NAT64 = ipaddress.ip_network("64:ff9b::/96")  # a gateway goes on from here to the IPv4 address in the last four bytes
NAT64_LOCAL = ipaddress.ip_network("64:ff9b:1::/48")  # the same, for addresses inside one network


def inside(address):
    """Whether an address leads into this machine or its network."""
    ip = ipaddress.ip_address(address.split("%")[0])
    if ip in NAT64:
        ip = ipaddress.ip_address(int(ip) & 0xFFFFFFFF)
    held = [x for x in (getattr(ip, "ipv4_mapped", None), getattr(ip, "sixtofour", None), *(getattr(ip, "teredo", None) or ())) if x]  # old ways to carry an IPv4 address: Python 3.9 does not look inside
    if held:
        return any(not x.is_global for x in held) or getattr(ip, "teredo", None) is not None
    return not ip.is_global or ip in NAT64_LOCAL


def public_addresses(host, port):
    """The addresses of a name, refused if one of them leads inside."""
    try:
        infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    except (OSError, ValueError) as e:  # no such name, or no such port
        raise ForgeError(f"{host}: {e}") from e
    if any(inside(info[4][0]) for info in infos):
        raise ForgeError(f"refused: {host} resolves to a private address")
    return [info[4][0] for info in infos]


def connect_public(address, *args):
    """In place of socket.create_connection. It connects to the very addresses that it has checked: asked a second time, a name server can point inside."""
    host, port = address
    error = OSError(f"{host}: no address")
    for ip in public_addresses(host, port):
        try:
            return socket.create_connection((ip, port), *args)
        except OSError as e:
            error = e
    raise error


class CheckedHandler(urllib.request.HTTPSHandler, urllib.request.HTTPHandler):
    def do_open(self, http_class, req, **kw):
        def connection(host, **more):
            made = http_class(host, **more)
            # A proxy that the user has set looks the name up itself, and it often stands on this machine or in its network.
            if not (req.has_proxy() or req._tunnel_host):
                made._create_connection = connect_public  # the name stays for the Host line and the certificate
            return made

        return super().do_open(connection, req, **kw)


def check_public(url):
    """Refuse addresses inside this machine or its network: a page must not steer the forger to private services."""
    try:
        parts = urllib.parse.urlsplit(url)
        port = parts.port or 443
    except ValueError as e:
        raise ForgeError(f"{url}: {e}") from e
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ForgeError(f"refused: {url} is not an http(s) address")
    public_addresses(parts.hostname, port)


class PublicRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_public(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    """(type, named encoding, bytes) of a page. It is read in a thread of its own: so it can be given up whatever the server is slow with, on every system."""
    got = []

    def read():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "expert-forge/1 (documentation reader)"})
            with urllib.request.build_opener(PublicRedirect, CheckedHandler).open(req, timeout=60) as r:
                data, size = r.read(MAX_URL + 1), r.headers.get("Content-Length", "").strip()
                if size.isdigit() and len(data) < min(int(size), MAX_URL + 1) and not r.headers.get("Transfer-Encoding"):  # a lost connection ends a page without an error
                    raise ForgeError(f"{url}: cut short, {len(data)} of {size} bytes came")
                got.append((r.headers.get_content_type(), encoding(r.headers.get_content_charset() or ""), data))
        except BaseException as e:  # carried over to the caller
            got.append(e)

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    reader.join(FETCH_SECONDS)
    if reader.is_alive():
        raise ForgeError(f"{url}: took more than {FETCH_SECONDS} s")
    if isinstance(got[0], BaseException):
        raise got[0]
    return got[0]


def add_url(ws, url, meta):
    """Save the page as served. A model-made summary of a page is not a source."""
    check_public(url)
    try:
        kind, named, data = fetch(url)
    except (OSError, ValueError, http.client.HTTPException) as e:  # the words of an error can be those of the server
        raise ForgeError(f"{url}: {told(e, 300)}") from e
    if len(data) > MAX_URL:
        raise ForgeError(f"{url}: over 60 MB")
    stem = re.sub(r"[^A-Za-z0-9]+", "-", urllib.parse.urlsplit(url).netloc + urllib.parse.urlsplit(url).path).strip("-")[:80]
    end = Path(urllib.parse.urlsplit(url).path).suffix.lower()  # what follows the last dot can be a version
    ext = PAGE_TYPES.get(kind) or (end if end and end in READABLE else ".txt")
    if named and kind.startswith("text/") and not (named in WESTERN and not_western(data)):  # only the server says it, so it would be lost with the reply
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            with contextlib.suppress(UnicodeDecodeError):  # wrong: then the page is judged by itself
                data = data.decode(named).encode("utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / (stem.removesuffix(ext.replace(".", "-")) + ext)
        f.write_bytes(data)
        return register(ws, f, url, meta, found={"title": url, "license": "unknown", "kind": "guide"})


# ---------------------------------------------------------------- local discovery

def local_roots():
    """What is installed comes first, then all else below the folder of Claude Code, such as the plugins that a marketplace offers."""
    home = Path.home() / ".claude"
    return [home / "skills", home / "agents", home / "commands", home / "plugins/cache", home]


def newest_versions(cache):
    """The plugin cache keeps old versions: cache/<marketplace>/<plugin>/<version>. Use the newest of each."""
    for plugin in sorted(cache.glob("*/*")):
        versions = [v for v in plugin.iterdir() if v.is_dir()] if plugin.is_dir() else []
        if versions:
            yield max(versions, key=lambda v: v.stat().st_mtime)


def put_away(name):
    """Folders of what somebody threw away, or locked up because it is dangerous."""
    return name.lower() in (".trash", ".trashes", ".trashcan") or "quarantine" in name.lower()


def left_aside(folder, passed):
    """Whether discovery passes a folder over; build output is noted, so that the output can name it."""
    why = generated(folder)
    if why and folder.name in OUTPUT_DIRS and passed is not None:
        passed.add(folder)
    return why


def not_searched(passed):
    names = sorted(p.as_posix() for p in passed)
    more = f" and {len(names) - 3} more" if len(names) > 3 else ""
    return [f"# not searched, as build output beside a project file: {', '.join(told(n) for n in names[:3])}{more}; name one with --root to search it"] * bool(names)


def local_items(roots, passed=None):
    done = set()  # a folder that was walked on its own is not walked again as a part of a larger one
    for root in roots:
        root = Path(root).expanduser()
        if not root.is_dir():
            continue
        before = set(done)
        done.add(root.resolve())
        if root.parts[-2:] == ("plugins", "cache"):
            tops = list(newest_versions(root))
        else:
            tops = [root, *(p for p in sorted(root.iterdir()) if p.is_symlink() and p.is_dir())]
        for top in tops:
            for folder, dirs, files in os.walk(top.resolve(), followlinks=False):
                here = Path(folder)
                if RUN <= {*files, *dirs}:
                    dirs[:] = []
                    continue
                # `generated` looks into a folder, and here are 80,000 of them: ask only where the name gives a reason to.
                dirs[:] = sorted(d for d in dirs if d not in TOOL_DIRS and not put_away(d) and here / d not in before and (d not in {*OUTPUT_DIRS, "venv"} or not left_aside(here / d, passed)))
                if "SKILL.md" in files:
                    dirs[:] = []
                    yield "skill", here, here / "SKILL.md"
                elif here.name in ("agents", "commands"):
                    for f in sorted(files):
                        if f.endswith(".md"):
                            yield here.name[:-1], here / f, here / f


BEYOND = 10  # skills from outside the usual folders that are shown, also when the usual ones fill the list
MEASURED = 2000  # files and folders that are counted for the size of a skill: one can lie in a folder with the whole of somebody's downloads
ANSWER_LIMIT = 5000  # files in one answer of lokii on 2026-12-25, whatever --limit says; it does not tell that there are more
NOT_HERE = 0x40000000  # SF_DATALESS: the file lies in a cloud, and reading it would fetch it


def readable(f):
    """Whether a file is there, may be read, and lies on this machine."""
    try:
        state = f.stat()
    except OSError:
        return False
    return stat.S_ISREG(state.st_mode) and os.access(f, os.R_OK) and not getattr(state, "st_flags", 0) & NOT_HERE


def elsewhere(words, usual):
    """(skills outside the usual folders with one of the words in their path, notes for the reader).

    Only lokii is asked, an index of file names on macOS. To search the disk itself would take minutes and slow the machine down.
    """
    exe, found, cut, silent = shutil.which("lokii"), {}, [], []
    if not exe:
        return [], ["# only the usual folders were searched (lokii is not installed); name others with --root"]
    made = functools.lru_cache(None)(generated)  # thousands of files share their upper folders
    for n, word in enumerate(words):
        try:  # all in lower case: one capital, and lokii looks at the case of every letter
            r = subprocess.run([exe, "search", "--json", "--online-only", "--match-path", "--limit", str(ANSWER_LIMIT), "--", f"{word} skill.md"], capture_output=True, text=True, encoding="utf-8", timeout=20)
            files = [Path(row["path"]) for row in json.loads(r.stdout)] if not r.returncode else None
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError):
            files = None
        if files is None:  # its app is not running, or hangs: the next question would wait as long
            silent = words[n:]
            break
        cut += [word] * (len(files) >= ANSWER_LIMIT)
        for f in files:  # the index can be behind the disk, and it matches loosely
            if f.name == "SKILL.md" and all(w in str(f).lower() for w in word.split()) and not any(f.is_relative_to(u) for u in usual) and readable(f):
                found[f] = None
    skills = [("skill", f.parent, f) for f in found if not any(map(put_away, f.parts)) and not any(p.name not in OUTPUT_DIRS and made(p) for p in f.parents)]
    notes = [f"# lokii shows only the first {ANSWER_LIMIT} files for: {', '.join(cut)}; a rarer word finds the rest"] if cut else []
    if silent:
        notes.append(f"# lokii gave no answer for: {', '.join(silent)}; is its app running? Without it, name other folders with --root")
    return skills, notes


def measured(folder):
    """The tokens of a skill, roughly: only what `add` would copy and `ingest` can read. "over" where not all of it was counted.

    Build output is left out without a look: to find a skill in it, `generated` walks all of it.
    """
    seen = size = 0
    for here, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if not project_beside(Path(here) / d) and not generated(Path(here) / d)]
        for name in files:
            f = Path(here) / name
            seen += 1
            if seen > MEASURED:
                return f"over {size // 4}"
            if f.suffix.lower() in READABLE and not f.is_symlink():
                with contextlib.suppress(OSError):  # it is gone by now, or closed
                    size += f.stat().st_size
        seen += len(dirs)
    return str(size // 4)


def told_skills(roots, agents, passed=None):
    """{key: (kind, path, name, description, what is encoded)} of all skills in these folders. Of two with the same name and description the first counts."""
    out = {}
    for kind, path, doc in local_items(roots, passed):
        if kind == "skill" or agents:
            try:
                meta, body = frontmatter(doc.read_text(encoding="utf-8", errors="replace"))
            except OSError:  # it is gone by now, or closed
                continue
            name = meta.get("name") or (path.name if kind == "skill" else path.stem)
            text = concepts.gist(name, meta, body)
            out.setdefault(concepts.key(text), (kind, path, name, " ".join(meta.get("description", "").split()), text))
    return out


def index_skills(extra_roots, agents):
    """Encode what is new. It can be stopped: what is encoded stays."""
    if not concepts.ready():
        raise ForgeError("the concept search is not set up; expert-forge setup-concepts says what it needs")
    found = told_skills(extra_roots or local_roots(), agents)
    fresh = {k: row[4] for k, row in found.items() if k not in concepts.encoded()}
    if fresh:
        concepts.work(fresh)
    return f"{len(found)} different skills, {len(fresh)} of them encoded now; next: expert-forge discover-local \"what the expert is about\""


def by_concepts(terms, roots, agents, limit, passed):
    """Rank skills by what they are about, for each question by itself. Returns the lines, or a note why the words have to do."""
    if not concepts.ready():
        return None, "# ranked by the words of the query only: a skill that uses other words is missing. The concept search finds it; expert-forge setup-concepts says what it needs"
    found = told_skills(roots, agents, passed)
    fresh = found.keys() - concepts.encoded()
    if len(fresh) > concepts.AT_ONCE:
        return None, f"# ranked by the words of the query only: {len(fresh)} of {len(found)} skills are not encoded yet. Run expert-forge index-skills once, in the background, then search again"
    answers = concepts.work({k: row[4] for k, row in found.items()}, terms, limit)
    look, lines, twins, listed = functools.lru_cache(None)(licence_file), ["score\tkind\ttokens\tlicence\tpath\tconcepts\tdescription"], set(), {}
    for question, answer in zip(terms, answers):
        lines.append(f"# {question}: about {', '.join(answer['query']) or 'no concept that the model knows'}")
        if answer["hits"] and answer["hits"][0]["score"] < concepts.FAR:
            lines.append(f"# the best score is {answer['hits'][0]['score']:.2f}, so probably no skill here is about this")
        above = []
        for hit in answer["hits"]:
            kind, path, name, desc, _ = found[hit["key"]]
            twins.update(hit["near"])
            if listed.setdefault(hit["key"], question) != question:
                above.append(told(name))
                continue
            size = measured(path) if path.is_dir() else str(tokens(path.read_text(encoding="utf-8", errors="replace")))
            lines.append("\t".join([f"{hit['score']:.2f}", kind, size, detect(path, look), told(path.as_posix()), ", ".join(hit["concepts"][:3] or hit["about"][:2]), told(desc, 160)]))
        lines += [f"# listed above, and fit here too: {', '.join(above)}"] * bool(above)
    twins -= listed.keys()
    lines.append(f"# {len(listed)} of {len(found)} different skills, the best {limit} for each question" + (f"; {len(twins)} other versions of these left out" if twins else "") + "; raise --limit for more")
    return lines, None


def discover_local(terms, extra_roots, limit=None, agents=False, everywhere=False):
    limit = limit or concepts.room(len(terms))
    words = [t.lower() for t in terms]
    single = list(dict.fromkeys(w for t in words for w in t.split() if len(w) > 1)) or words  # a query can be one phrase
    seen, near, beyond, usual = set(), [], [], extra_roots or local_roots()
    passed = set()
    ranked, why = by_concepts(terms, usual, agents, limit, passed)
    if ranked and not everywhere:
        return "\n".join([*ranked, *not_searched(passed)])
    more, notes = elsewhere(words, [Path(r).expanduser().resolve() for r in usual]) if everywhere else ([], [])
    notes += [why + ("; and all questions were taken together" if len(terms) > 1 else "")] if why else []
    for rows, (kind, path, doc) in itertools.chain(((near, item) for item in local_items(usual, passed)), ((beyond, item) for item in more)):  # of two copies the first counts
        if kind != "skill" and not agents:
            continue
        try:
            text = doc.read_text(encoding="utf-8", errors="replace")
        except OSError:  # it is gone by now, or closed
            continue
        key = short_hash(text, 16)
        if key in seen:
            continue
        seen.add(key)
        meta, body = frontmatter(text)
        name, desc, low = meta.get("name", path.stem).lower(), meta.get("description", ""), body.lower()
        score = matched = 0
        for w in single:
            pat = re.compile(rf"\b{re.escape(w)}")
            s = 5 * bool(pat.search(name)) + 3 * bool(pat.search(desc.lower())) + min(3, math.log2(1 + len(pat.findall(low))))
            score += s
            matched += s > 0
        if matched:
            rows.append((score * matched / len(single), kind, path, tokens(text), " ".join(desc.split()), name))
    near.sort(key=lambda r: -r[0])
    names, others, same = {r[-1] for r in near if r[1] == "skill"}, [], []
    for row in sorted(beyond, key=lambda r: -r[0]):  # a disk holds many copies and older versions of one skill
        (same if row[-1] in names else others).append(row)
        names.add(row[-1])
    look = functools.lru_cache(None)(licence_file)

    def shown(score, kind, path, size, desc, _):
        """Size and licence need a look into other folders, which can be huge: only for what is shown."""
        return "\t".join([f"{score:.1f}", kind, measured(path) if path.is_dir() else str(size), detect(path, look), told(path.as_posix()), told(desc, 110)])

    lines = ranked or ["score\tkind\ttokens\tlicence\tpath\tdescription", *(shown(*r) for r in near[:limit])]
    if len(near) > limit and not ranked:
        lines.append(f"# {len(near) - limit} more; raise --limit or add a term")
    if others:
        room = max(limit - len(near), min(limit, BEYOND))
        lines += ["# outside the usual folders, found by lokii: they may be old copies, or not meant for use", *(shown(*r) for r in others[:room])]
        lines += [f"# {len(others) - room} more outside them; raise --limit or add a term"] * (len(others) > room)
    if same:
        lines.append(f"# {len(same)} left out, because a skill of the same name is listed: {', '.join(told(r[2]) for r in same[:5])}" + (f" and {len(same) - 5} more" if len(same) > 5 else ""))
    return "\n".join([*(lines if near or others else ["# no local skill, agent or command matches"]), *notes, *not_searched(passed)])


# ---------------------------------------------------------------- GitHub

def gh(args):
    if not shutil.which("gh"):
        raise ForgeError("UNAVAILABLE: the gh command is not installed")
    try:
        r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    except subprocess.TimeoutExpired:
        raise ForgeError(f"gh {' '.join(args[:2])}: no answer in 60 s; try again later") from None
    if r.returncode:
        raise ForgeError(f"gh {' '.join(args[:2])}: {r.stderr.strip()[:300]}")
    try:
        return json.loads(r.stdout or "[]")
    except ValueError as e:
        raise ForgeError(f"gh returned no JSON: {e}") from e


def discover_github(terms, limit):
    """Read-only searches: repositories by description, and files named SKILL.md by content."""
    lines, repos, used = ["type\tstars\tlicence\tupdated\trepo\tdetail"], [], len(terms)
    # GitHub requires every word, so drop words from the end until something matches.
    while used and not repos:
        repos = gh(["search", "repos", *terms[:used], "--sort", "stars", "--limit", str(limit), "--json",
                    "fullName,description,stargazersCount,license,updatedAt,isArchived"])
        used -= 1
    for r in repos:
        lic = (r.get("license") or {}).get("key") or "unknown"
        old = " [archived]" if r.get("isArchived") else ""
        lines.append(f"repo\t{r['stargazersCount']}\t{lic}\t{r['updatedAt'][:10]}\t{r['fullName']}\t{told(r.get('description'), 100)}{old}")
    if repos and used + 1 < len(terms):
        lines.append(f"# no repository matched every word; these match: {' '.join(terms[:used + 1])}")
    try:
        groups = {}
        for r in gh(["search", "code", " ".join(terms), "--filename", "SKILL.md", "--limit", str(limit * 3), "--json", "repository,path"]):
            path = Path(r["path"])
            groups.setdefault(path.parent.name if path.name == "SKILL.md" else path.stem, []).append((r["repository"]["nameWithOwner"], r["path"]))
        for name, hits in sorted(groups.items(), key=lambda g: -len(g[1]))[:limit]:
            # Skills are copied from repository to repository: many copies point to one original worth finding.
            note = f" ({len(hits)} copies; look for the original: discover-github {shlex.quote(told(name))})" if len(hits) > 1 else ""
            lines.append(f"skill\t\t\t\t{hits[0][0]}\t{told(hits[0][1])}{note}")
    except ForgeError as e:
        lines.append(f"# code search failed: {e}")
    return "\n".join(lines)


def add_github(ws, slug, sub, include, meta):
    ws.need(ws.brief, "run expert-forge init first")
    slug = re.sub(r"^https://github\.com/|\.git$|/$", "", slug)
    deep = re.match(r"([\w.-]+/[\w.-]+)/(?:tree|blob)/[^/]+/(.+)$", slug)
    if deep:
        raise ForgeError(f"give the repository as owner/name and the folder with --path: {deep[1]} --path {deep[2]} (the default branch is read)")
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9._-]+$", slug):
        raise ForgeError("give the repository as owner/name")
    if sub and (Path(sub).is_absolute() or ".." in Path(sub).parts):
        raise ForgeError("--path must stay inside the repository")
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
    with tempfile.TemporaryDirectory() as tmp:
        clone = Path(tmp) / "repo"
        # Hooks and symlinks are off, so cloning untrusted code runs nothing and links to nothing.
        try:
            r = subprocess.run(["git", "clone", "--quiet", "--depth", "1", "--no-tags", "-c", "core.hooksPath=/dev/null",
                                "-c", "core.symlinks=false", f"https://github.com/{slug}", str(clone)],
                               capture_output=True, text=True, timeout=300, env=env)
            if r.returncode:
                raise ForgeError(f"clone of {slug} failed: {r.stderr.strip()[:300]}")
            log = subprocess.run(["git", "-C", str(clone), "log", "-1", "--format=%H %cs"], capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired as e:
            raise ForgeError(f"clone of {slug}: git took more than {e.timeout} s") from e
        commit, date = (log.stdout.split() + ["", ""])[:2]
        src = clone / sub if sub else clone
        if not src.exists():
            raise ForgeError(f"{sub} not found in {slug}")
        refuse_secret(src, sub or slug)
        found = {"commit": commit, "date": date, "title": slug + (f"/{sub}" if sub else "")}
        whole = src.is_file() or (src / "SKILL.md").exists()
        return register(ws, src, f"https://github.com/{slug}" + (f"/tree/{commit}/{sub}" if sub else ""), meta, include, whole, found)


def trust(ws, sid):
    """The user read what the gate withheld and wants it: from the next ingest on, passages of this source are labelled only."""
    rows = read_jsonl(ws.sources_db)
    if not any(r["sid"] == sid and not r.get("skip") for r in rows):
        raise ForgeError(f"no source {sid}")
    write_jsonl(ws.sources_db, [{**r, "trusted": True} if r["sid"] == sid else r for r in rows])
    return f"{sid}: the gate labels its passages and withholds none; run ingest again"


def list_sources(ws):
    lines = ["sid\tkind\treuse\tdate\tversion\tfiles\ttitle"]
    for r in read_jsonl(ws.sources_db):
        if r.get("skip"):
            lines.append(f"{r['sid']}\tSKIPPED\t\t\t\t\t{told(r['origin'])} ({r['skip']})")
        else:
            lines.append("\t".join(told(r[k]) for k in ("sid", "kind", "reuse", "date", "version", "files", "title")))
    return "\n".join(lines)


def skip(ws, origin, reason):
    ws.need(ws.brief, "run expert-forge init first")
    path = Path(origin).expanduser()
    if not re.match(r"^https?://", origin) and path.exists():
        origin = str(path.resolve())  # as add() writes it
    rows = read_jsonl(ws.sources_db)
    same = [r for r in rows if unpinned(r["origin"]) == unpinned(origin)]
    for r in same:
        if not r.get("skip"):
            raise ForgeError(f"{origin} is in the corpus as {r['sid']}; to do without it: expert-forge remove {r['sid']}, then skip it")
    write_jsonl(ws.sources_db, [r for r in rows if r not in same] + [{"sid": "s" + short_hash(origin, 6), "origin": origin, "skip": reason}])
    return f"recorded as a gap: {origin} ({reason})"


def brief(ws):
    return read_json(ws.need(ws.brief, "run expert-forge init first"))
