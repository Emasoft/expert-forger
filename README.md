# expert-forger

A Claude Code plugin whose agent forges other plugins: each one an expert agent in a field, built from books, PDFs, documentation, existing skills and agents (on this machine or on GitHub), and examined before it is handed over.

## Installation

In Claude Code:

```text
/plugin marketplace add Emasoft/emasoft-plugins
/plugin install expert-forger@emasoft-plugins
```

To try a copy of this repository without installing it: `claude --plugin-dir ./expert-forger`.

## Usage

```text
/expert-forger:forge PostgreSQL performance, from ~/Books/pg-internals.pdf and the postgres skills on my machine
```

A forge costs millions of tokens, see [Cost](#cost). The forger tells you what it expects before the workers start.

**This is an early release.** Two small forges ran from start to audit, one from about 24,500 tokens of source text, both on versions before this one. Nobody has forged a whole book with it yet. Begin with a chapter or a few skills.

Other commands: `/expert-forger:forge-status`, `/expert-forger:forge-audit [plugin]`, `/expert-forger:forge-scan <plugin>`. The scan lists the parts of a plugin that it recognises as able to run something on your machine: hooks, servers, monitors, broad permissions, and scripts, of which it names the first 20. A plugin with such a part does not pass the scan: read the parts, and judge them yourself.

`forge-audit` also takes a plugin that was not forged here. It gets the checks, an exam on its field with answers from official pages, and an audit in the workspace. Nothing is written into the plugin, and it is not loaded. The sources it was built from are not at hand, so three things stay open, and the audit says so: whether its rules rest on evidence, whether it uses its corpus, and whether it copies text that it may not.

## How it works

1. **Map.** What the expert must know, as topics with the questions a senior would ask.
2. **Collect.** Installed skills, GitHub, books, official docs. Each source keeps its date, version and licence. A concept encoder that runs on your machine picks the relevant skills among thousands by what they are about, for no tokens; it shows why it picked each.
3. **Digest.** Workers turn the text into single statements, each with an exact quote. A script rejects a statement if its quote is not in the source, or if a number or its unit is not in the same section. A refused statement of high value stays on the list until a worker corrects it or the forger gives it up with a reason, which the audit shows. The script cannot judge meaning: a second worker reads each packet that holds a high-value statement or hardly any statement, and decides on every statement that a script finds doubtful, for example because only one side says "not".
4. **Merge.** All statements on a topic, from all sources, become one reference. Conflicts are decided by rank and version. A script proves that each statement is used or dropped with a reason, and that each passage cites statements, uses their words and has no number that they lack. A second reader checks the reasons, and compares each passage with its statements that shows a sign of a changed meaning. The script also puts each setting with different values in several topics side by side; the forger must say why both can stand, or correct one. Values and rules that only community sources give are checked against official pages where these exist, and marked *(unconfirmed)* where not. A line that tells the reader to run a script, or to change a file such as CLAUDE.md, stays only with your yes. Questions of the map without an answer send the run back for sources, or are named in the expert and the audit.
5. **Draft.** An agent with a way of working, skills per task, references for the facts. Each block names the statements it rests on; a script checks numbers and names, a second reader the meaning.
6. **Verify.** Validator, licence check, security scan, then an exam against the same model without the plugin. One part tests what the expert makes of its corpus; the other asks what the field demands, with answers from official pages the expert was not built from. In the first part a lead passes only when chance is an unlikely explanation (95% interval above zero); otherwise the result is "not decided". The score also says how few changed verdicts would take a pass back, and what is left of the gain without the wins that may rest on a phrase of the source. In the second the expert must reach 60% and may not trail the bare model. Two graders read every answer without knowing who wrote it, with control answers mixed in; a third decides where they disagree. Answers whose words show that their writer had the plugin are refused before the grading; one or two that hint at it are named. Optional practice cases load the plugin and try whether its skills start on the right requests and whether it does small tasks. They cost money on your account: about $0.09 with Haiku for 20 requests and 4 tasks, much more with a larger model.
7. **Audit.** `AUDIT.md`, generated from what was measured: score, gain, the models used, every hand-out of the exam and its scores, which answer files were the plugin's, gaps, tools that did not run, and checks that never ran or whose result is not about the files as they are now.

Everything happens in `./forge/<name>/`, which ignores itself in git. An exam by subagents also makes two folders `./forge/arm-<random>/`, one for each arm, with only what that arm may read; the next hand-out removes them, and they are no sandbox. The result is in `./forge/<name>/out/<name>/`.

## Requirements

Python 3.9 or later; no packages. These are used when present, and reported as gaps when a file needs them:

| Tool | For |
|---|---|
| `pdftotext` and `pdftohtml` (poppler), or `pypdf`, which gives the words only; the `pdftotext` that comes with Git for Windows gives plain lines only | PDF, with its code and tables |
| `tesseract` and `pdftoppm` | scanned PDF |
| `pandoc` | odt, rtf, textile, mediawiki |
| LibreOffice (`soffice`); for .doc also `textutil` of macOS | doc, ppt, xls, odp, ods, pages, numbers, wps, wpd |
| Calibre (`ebook-convert`) | mobi, azw3, azw, prc, chm, lit |
| `gh`, `git` | GitHub search and import |
| [`uv`](https://docs.astral.sh/uv/), or a Python from 3.12 to 3.14 | the concept search over installed skills, see below |
| [`lokii`](https://github.com/huangy7/lokii) with its app running (macOS) | finding skills outside `~/.claude`, on request |
| `claude` on the PATH | the official check of the plugin format |
| `skill-scanner` (Cisco) | security scan of the result; runs locally |
| [`llm-ext`](https://github.com/Emasoft/llm-externalizer-plugin) with a classifier profile | an optional second opinion on statements; off until you agree, see below |

The concept search uses [`klpeng/uce-gemma`](https://huggingface.co/klpeng/uce-gemma), a universal concept encoder (Apache-2.0). After your yes it downloads 1.5 GB once into the plugin's data folder: the model from huggingface.co, and `numpy`, `onnxruntime` and `tokenizers` from pypi.org. Each of these files is checked by its hash and nothing is compiled; where `uv` finds no Python 3.13, it fetches one too. Your skills are read on your machine only. It was tried on a Mac with Apple silicon, and on Linux (glibc) and Windows with x64 and ARM processors, with the same results; for Macs with Intel and for Alpine Linux there is no ready-made `onnxruntime`. The text model inside UCE sets the order; the concepts are shown as the reason. Without the model the words of the query decide, and the output says so. The way to run the model fast on a CPU comes from [`uce-fast`](https://github.com/Heman10x-NGU/uce-fast).

A classifier can point the second readers to more statements and passages. `expert-forge classifier PROFILE "who agreed"` switches it on for one run; it is off otherwise. `check-atoms` then sends each statement of middle or low value that shows no sign of a changed meaning, together with its section, to the service behind that profile of `llm-ext`, and `check-merge` each merged passage without such a sign, together with its statements. With a local profile both stay on your machine, and `--without SID` keeps a source out of it. In a trial with 334 right statements and 60 wrong ones the script alone found 36 of the wrong ones and both together 59, for one cent; the classifier doubted at most 3 right ones. It missed the one mistake that nobody had planted, so it replaces no reader. Of 60 merged passages that were altered on purpose the script stopped or marked 25, the classifier 24 more, and it doubted none of 525 right ones. It was also tried as a grader of exams and passed too many wrong answers. When it does not answer, the run goes on as without it.

Markdown, reStructuredText, AsciiDoc, org, TeX, epub, fb2, docx, pptx, xlsx, html, saved pages and letters (mhtml, eml), notebooks, subtitles and source code need nothing. More than 1,000 public files in all these formats were read and compared with a second program where there is one; Of old e-books in lit and prc only a few real files were at hand, and for azw none: it was tried with an azw3 file under that name. A lit file that Calibre finds damaged is refused with its message. Source code or SQL that ends in .lit or .prc is read as text. A file with a wrong ending, such as a PDF named `.txt`, is read as what it is, with a note, and files attached to a PDF are named but not read. In plain text (`.txt`) chapter lines and numbered titles that stand alone become titles, as in a PDF. Slides keep their tables, diagrams, charts and notes. In a PDF, code keeps its indentation and tables their rows where the script can match them exactly; code in a proportional font and most tables in papers of two columns stay plain lines. Keynote is not read. Licence files and pictures are not read, and a text file over 50 MB is a gap. Protected (DRM) books are not read. Text inside pictures is read in scanned PDF pages only. Text files and web pages in other encodings than UTF-8 are read when they, or the server, name the encoding. Otherwise they are read as Western European with a note, or, if their letters are clearly others, named as a gap.

## Cost

Digestion reads the corpus at least twice with a small model, except for sections without anything important; what the second reader adds or leaves undecided is read once more with its whole section. Merging and the exam use a mid-size model. The forger states the expected use before the workers start, and `expert-forge ceiling` holds the run when that is over your limit.

Measured on one small forge (SQLite performance, 24,500 tokens of source text, 5 topics, 2026-12-24), in new input and output tokens plus a tenth of what is read again from the cache:

| Part | Million tokens |
|---|---|
| The forger's own session (Sonnet) | 2.7 |
| Digest and second reading (Haiku) | 0.8 |
| Merging (Sonnet) | 0.2 |
| Reviews of the draft and the exam keys (Haiku) | 0.2 |
| Exam: questions, answers, grading, practice cases | 0.7 |
| **Together** (the parts are rounded) | **4.5** |

The run took two sessions on two versions of the plugin, and a review tool of the machine made workers do part of their work twice (0.5 million). Text costs about 22 tokens for each token read (20 in this run, more on a denser packet), so a 500-page book (about 250,000 tokens) adds about 5.5 million. That is an estimate; no book has been measured.

## Limits

- Statements are checked against their source, not against the truth: a wrong book gives a wrong statement.
- The script compares numbers with the section, not with the sentence, and it reads English signs of a changed meaning only. The rest depends on the second reader, a small model that can overlook an error. The same goes for the limit on copied words in statements: lists of names and values may stand as they are, and a script tells prose from them only roughly.
- Nothing watches the sources of a finished expert by itself. `expert-forge changed` looks at each of them again, for no tokens, and names the statements whose quote is gone. It needs the folder of the run, and it does not see new pages or that a quote now stands beside other words.
- A statement that a digester puts under a wrong topic of the map passes: no script compares it with the questions of its topic. The merger can drop it as off topic; the topic where it belongs does not get it.
- A merged passage without a sign of a changed meaning is read by nobody but the forger. Of 60 passages that were altered on purpose, 35 showed none: most had lost a condition, had two things swapped or said the opposite without a "not". With the classifier 11 were left. In 525 right passages 66 showed a sign and were read for nothing.
- Chinese, Japanese, Thai and other text without spaces between words is compared by characters. The signs of a changed meaning are known in English only, so a second reader checks every statement from such a source, which costs more.
- The guard hook stops everybody from running corpus files by mistake, and everybody but the workers from reading them: Claude in your own conversation too, wherever the run lies. Only commands that are known to look at files may name a corpus file, and `grep` or the Grep tool with content from above a run must leave the run out (`--exclude-dir=forge`). `rg` and `pytest` stay out of the corpus by two small files in each run; other programs that go through a whole project, such as `jest`, `go test ./...`, a formatter or `npm test`, are not stopped, so leave the folder of the run out in their settings. The workers write into the workspace only, and never into its `out/` folder. An examinee is the exception: it writes its answers in the folder made for it beside the workspace, and of `exam/`, where the keys lie, it reads only the sheet and the answers of the arm with the raw sources. You can open the files yourself. It is not a sandbox: a script of your own that is given a corpus file can still run it. The hook starts Python for each Bash, Monitor, Grep, Write and Edit call in every project, and for a Read of `chunks.jsonl` or of a file below a folder named `sources`, `packets` or `exam`, which took about 60 ms of processor time.
- Keys and passwords are replaced by `[REDACTED:...]` in the corpus, as far as their form is known. Personal data, such as names, e-mail addresses and phone numbers, is kept: take it out of private notes before you add them.
- Only the user can say that a source is their own work (`--license own`), which allows its words to be copied. A model can claim it all the same: `add` prints a warning and the audit names the source, but nothing stops it.
- The forger needs a machine with Python and a shell: Claude Code, not the web chat.
- It was used on macOS only. On Linux and Windows its tests pass, but nobody has forged an expert there or tried the guard hook in a session. Of 784 tests 17 are skipped on Linux, where the tests run without Poppler, tesseract and pandoc, and 34 on Windows, where these are installed: most of the 34 try the bundled shell examples.

## Licence

MIT. The authoring skills `plugin-structure`, `skill-development`, `agent-development`, `command-development`, `hook-development`, `mcp-integration`, `plugin-settings` and the agents `plugin-validator`, `skill-reviewer`, `agent-creator` come from Anthropic's plugin-dev (Apache-2.0) and were corrected against the current documentation; see `third_party/plugin-dev/NOTICE`.
