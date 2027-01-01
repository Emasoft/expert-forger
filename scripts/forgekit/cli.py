"""expert-forge: one command per step. Exit 0 = passed, 1 = a check failed, 2 = the step could not run."""
import argparse
import re
import sys
from pathlib import Path

from . import (
    audit,
    classify,
    concepts,
    digest,
    draft,
    exam,
    ingest,
    practice,
    renew,
    sources,
    validate,
)
from .core import ForgeError, find_workspace
from .state import checked


def meta_of(a):
    return {k: getattr(a, k) or "" for k in ("kind", "title", "date", "version", "license", "origin")}


def build():
    ap = argparse.ArgumentParser(prog="expert-forge", description=__doc__)
    ap.add_argument("-w", "--workspace", help="default: EXPERT_FORGE_WS, or the only workspace under ./forge")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="COMMAND")

    def cmd(name, text, *args, meta=False):
        p = sub.add_parser(name, help=text, description=text)
        for flags, opts in args:
            p.add_argument(*flags.split(), **opts)
        if meta:
            p.add_argument("--kind", help=", ".join(sources.RANK))
            for k in ("title", "date", "version", "license", "origin"):
                p.add_argument(f"--{k}")

    cmd("init", "create ./forge/NAME", ("name", {}), ("--subject", {"required": True}), ("--audience", {"default": ""}), ("--task", {"action": "append", "default": []}),
        ("--examine", {"metavar": "PLUGIN", "help": "examine this finished plugin, which was not forged here, instead of forging one"}))
    cmd("setup-concepts", "fetch the model that ranks skills by what they are about, or say what it needs", ("--yes", {"action": "store_true", "help": "the user agrees to the download"}))
    cmd("index-skills", "encode the installed skills for the concept search, once each", ("--root", {"action": "append"}), ("--agents", {"action": "store_true", "help": "agents and commands too"}))
    cmd("discover-local", "rank the skills under ~/.claude by what they are about", ("terms", {"nargs": "+", "metavar": "QUESTION", "help": "what the expert must know, one phrase in quotes for each topic, with the name of the field in it; all in one call, because most of the time goes into reading the folders"}), ("--root", {"action": "append", "help": "search this folder instead"}),
        ("--limit", {"type": int, "help": "skills for each question; default 25 for one question, fewer for several, and 3 from 11 on"}), ("--agents", {"action": "store_true", "help": "agents and commands too"}), ("--everywhere", {"action": "store_true", "help": "also skills elsewhere on the disk with a word of the query in their path (needs lokii)"}))
    cmd("discover-github", "search GitHub repositories and SKILL.md files", ("terms", {"nargs": "+"}), ("--limit", {"type": int, "default": 15}))
    cmd("add", "add a file, folder or URL", ("target", {}), meta=True)
    cmd("add-github", "add a repository or one folder of it", ("repo", {}), ("--path", {}), ("--include", {"action": "append", "help": "glob, for example 'docs/**/*.md'; default: documents and skill folders"}), meta=True)
    cmd("skip", "record a source that cannot be used", ("origin_url", {}), ("reason", {}))
    cmd("remove", "remove a source", ("sid", {}))
    cmd("trust", "keep passages of a source that the gate withholds, with a label", ("sid", {}))
    cmd("sources", "list sources")
    cmd("changed", "look at every source again: which have changed, and which statements lost their quote; writes nothing")
    cmd("ingest", "convert, gate and chunk the corpus", ("--max-tokens", {"type": int, "default": 800}), ("--lang", {"default": "eng", "help": "tesseract language"}), ("--no-ocr", {"action": "store_true"}))
    cmd("outline", "structure and token cost of the corpus", ("--depth", {"type": int, "default": 2}), ("--source", {}),
        ("--chunks", {"metavar": "PATTERN", "help": "instead: the chunks of the sections that match, with their ids and first words"}))
    cmd("scope", "exclude headings, files or chunk ids that match", ("pattern", {}), ("reason", {}), ("--source", {}))
    cmd("packets", "write packets for the digest workers, and say what the run will cost", ("--size", {"type": int, "default": 10000}))
    cmd("ceiling", "stop before the workers start if the run is expected to use more tokens", ("tokens", {"type": int, "help": "0 for none"}), ("reason", {"help": "who set it, and why; the audit repeats it"}))
    cmd("classifier", "let a classifier say which more statements and merged passages a second reader must see", ("profile", {"help": "a classifier profile of llm-ext, or off"}), ("reason", {"nargs": "?", "help": "who agreed that statements, their sections and merged passages go to the service behind it; the audit repeats it"}),
        ("--without", {"action": "append", "default": [], "metavar": "SID", "help": "never send this source"}))
    cmd("check-atoms", "verify what the digest workers wrote")
    cmd("audit-list", "packets to read a second time", ("--share", {"type": float, "default": 0.3, "help": "share of the packets without a high-value or doubtful statement, thinnest first"}))
    cmd("alias", "map a proposed or renamed topic to one of the map", ("new", {}), ("topic", {}))
    cmd("topics", "write one packet per topic", ("--size", {"type": int, "default": 18000}))
    cmd("check-merge", "verify that no knowledge was lost or invented")
    cmd("accept", "leave a question of the map open, with a reason", ("topic", {}), ("number", {"type": int}), ("reason", {}))
    cmd("give-up", "leave a refused high-value statement without a correction, with a reason", ("id", {}), ("reason", {}))
    cmd("assemble", "build the plugin from plan.json", ("--force", {"action": "store_true"}))
    cmd("check-draft", "tie the text of the agent and the skills to statements")
    cmd("check-plugin", "run every check on the plugin", ("plugin", {"nargs": "?"}))
    cmd("validate", "validate any plugin, no workspace needed", ("plugin", {}), ("--strict", {"action": "store_true"}))
    cmd("scan", "validate any plugin strictly and run the skill scanner on it, no workspace needed", ("plugin", {}))
    cmd("exam-source", "store an official page that holds keys for the exam and is not in the corpus", ("target", {}), meta=True)
    cmd("exam-check", "verify the exam questions", ("--no-field", {"metavar": "REASON", "help": "examine without questions from the map alone; the audit says why"}))
    cmd("exam-sheet", "write the questions without the answers", ("--harmless", {"metavar": "REASON", "help": "let a worker act on a plugin from elsewhere although it holds passages that look like orders; the audit repeats the reason"}))
    cmd("exam-grade", "write the sheets for the graders of an exam by subagents, and check what they wrote", ("--not-blind", {"metavar": "REASON", "help": "grade answers that show who wrote them; the audit repeats the reason"}))
    cmd("exam-export", "write official eval cases", ("plugin", {"nargs": "?"}))
    cmd("exam-score", "score the exam", ("--result", {"help": "aggregate-result.json of claude plugin eval; default: exam/grades.jsonl"}), ("--expert", {"default": "a", "help": "without --result: letter of the plugin's answer files; exam-sheet makes it a"}),
        ("--model", {"help": "without --result: the model that all examinees ran on"}), ("--grader", {"help": "without --result: the agent and model that graded"}),
        ("--sources", {"help": "arm that had the raw sources instead of the plugin, if there was one"}))
    cmd("exam-practice", "try whether the skills start and the tasks are done", ("--result", {"action": "append", "help": "result files of the eval commands it prints"}), ("--plugin", {}))
    cmd("status", "progress and next step")
    cmd("bump", "count a fix loop (limit 3)", ("stage", {}))
    cmd("audit", "write AUDIT.md from the recorded results", ("plugin", {"nargs": "?"}))
    return ap


def run(a):
    """Return (text, ok)."""
    c = a.cmd
    if c == "init":
        ws = find_workspace(a.workspace or f"forge/{a.name}")
        return sources.init(ws, a.name, a.subject, a.audience, a.task, a.examine), True
    if c == "discover-local":
        return sources.discover_local(a.terms, a.root, a.limit, a.agents, a.everywhere), True
    if c == "setup-concepts":
        return concepts.setup(a.yes)
    if c == "index-skills":
        return sources.index_skills(a.root, a.agents), True
    if c == "discover-github":
        return sources.discover_github(a.terms, a.limit), True
    if c == "validate":
        return validate.validate(a.plugin, a.strict)
    if c == "scan":
        return audit.scan(a.plugin)
    ws = find_workspace(a.workspace)

    def logged(name, check):
        return checked(ws, name, check)

    def scored():
        by = {"model": a.model, "grader": a.grader}
        if not a.result and not all(by.values()):  # before anything is logged: a forgotten option voids no score
            raise ForgeError("say who took and graded the exam, as it really was: exam-score --model MODEL --grader \"AGENT, MODEL\"; the audit names both")
        if not a.result:
            try:
                text, marks, _ = exam.grading(ws)
            except Exception:
                pass  # score() meets it again, and there it is recorded
            else:
                if marks is None:  # unfinished work is no refused score
                    raise ForgeError(text)
        try:  # two lines: what the expert makes of its corpus, and what it knows of the field
            return checked(ws, "exam-score", lambda: exam.score(ws, a.result and Path(a.result), a.expert, by, a.sources), lines=2)
        except Exception:
            exam.record(ws, "refused")
            raise

    steps = {
        "add": lambda: (sources.add(ws, a.target, meta_of(a)), True),
        "add-github": lambda: (sources.add_github(ws, a.repo, a.path, a.include, meta_of(a)), True),
        "skip": lambda: (sources.skip(ws, a.origin_url, a.reason), True),
        "remove": lambda: (sources.remove(ws, a.sid), True),
        "trust": lambda: (sources.trust(ws, a.sid), True),
        "sources": lambda: (sources.list_sources(ws), True),
        "changed": lambda: renew.changed(ws),
        "ingest": lambda: ingest.ingest(ws, a.max_tokens, a.lang, not a.no_ocr),
        "outline": lambda: (digest.chunk_list(ws, a.chunks, a.source) if a.chunks else digest.outline(ws, a.depth, a.source), True),
        "scope": lambda: (digest.scope(ws, a.pattern, a.reason, a.source), True),
        "packets": lambda: digest.packets(ws, a.size),
        "ceiling": lambda: (digest.ceiling(ws, a.tokens, a.reason), True),
        "classifier": lambda: (classify.choose(ws, a.profile, a.reason, a.without), True),
        "check-atoms": lambda: logged("check-atoms (evidence)", lambda: digest.check_atoms(ws)),
        "audit-list": lambda: (digest.audit_list(ws, a.share), True),
        "alias": lambda: (digest.alias(ws, a.new, a.topic), True),
        "topics": lambda: digest.topic_packets(ws, a.size),
        "check-merge": lambda: logged("check-merge (nothing lost)", lambda: digest.check_merge(ws)),
        "accept": lambda: (digest.accept(ws, a.topic, a.number, a.reason), True),
        "give-up": lambda: (digest.give_up(ws, a.id, a.reason), True),
        "assemble": lambda: (draft.assemble(ws, a.force), True),
        "check-draft": lambda: logged("check-draft (agent and skill text)", lambda: draft.check_draft(ws)),
        "check-plugin": lambda: audit.check_plugin(ws, audit.output(ws, a.plugin)),
        "exam-source": lambda: (exam.add_key(ws, a.target, meta_of(a)), True),
        "exam-check": lambda: logged("exam-check (questions and keys)", lambda: exam.check(ws, a.no_field)),
        "exam-sheet": lambda: (exam.sheet(ws, a.harmless), True),
        "exam-export": lambda: (exam.export(ws, audit.output(ws, a.plugin)), True),
        "exam-grade": lambda: (lambda text, marks, _: (text, marks is not None))(*exam.grading(ws, a.not_blind)),
        "exam-score": scored,
        "exam-practice": lambda: logged("exam-practice (skills start, tasks done)", lambda: practice.score(ws, a.result)) if a.result else practice.export(ws, audit.output(ws, a.plugin)),
        "status": lambda: (audit.status(ws), True),
        "bump": lambda: audit.bump(ws, a.stage),
        "audit": lambda: (audit.audit(ws, audit.output(ws, a.plugin)), True),
    }
    return steps[c]()


def runnable(text, workspace):
    """Print commands as they can be typed: the bare name is not on PATH, and a chosen workspace must be named again."""
    script = (Path(__file__).resolve().parent.parent / "expert-forge").as_posix()  # with "/" on Windows too: these lines go to bash
    chosen = f" -w \"{Path(workspace).as_posix()}\"" if workspace else ""
    return re.sub(r"\bexpert-forge (?=[a-z])", lambda m: f"\"{script}\"{chosen} ", text)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):  # a console of Windows has no sign for many letters of a corpus, and printing one would end the command
            stream.reconfigure(encoding="utf-8", errors=stream.errors)
    args = build().parse_args(argv)
    try:
        text, ok = run(args)
    except ForgeError as e:
        print(f"error: {runnable(str(e), args.workspace)}", file=sys.stderr)
        return 2
    except OSError as e:  # no permission, no room: nothing that a list of calls would explain
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(runnable(text, args.workspace) if args.cmd in ("status", "init", "exam-export", "exam-practice", "setup-concepts", "index-skills", "discover-local") else text)
    return 0 if ok else 1
