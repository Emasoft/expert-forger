# Changelog

Dates are those of the release. The reasons for each change stand in the commits and in `design/`.

## 0.5.4 (2027-01-01)

- `assemble` says when it renews a description in a written draft, and prints the old one. In 0.5.3 a description that somebody had written into the draft by hand was replaced without a word.
- After a changed description the checks, the exam and the audit have to be run again, because their results are about the plugin as it was. `assemble` says that too.
- The report on other parts that start on a near miss, new in 0.5.3, has been tried with made-up results only, not yet with a model.

## 0.5.3 (2027-01-01)

- A description that was changed in `plan.json` did not reach an agent or skill that was already written: `assemble` stopped its warning, and the plugin kept the old description. It is carried over now. So the advice given with 0.5.2 for experts that you forged before did not work; with this version it does.
- The practice cases also tell when another part of the plugin started on a phrase that is none for the part it names.
- Corrected: the price of the practice cases, and the figures under 0.5.2.

## 0.5.2 (2027-01-01)

- A forged expert hardly ever started by itself, because a model that knows the field does the task by itself. One more sentence in each description, to load it before the first command and before an answer, changes that. The forger is told to write it, and `assemble` names an English description without the word "before". No expert has been forged under this rule yet: in both trials below the sentences were put into finished experts.
- Git expert, Haiku, one run for each phrase: with the same corrected cases 3 of 12 phrases started it without the sentence and 12 of 12 with it, 10 of them the very part that was meant. (The first run, with the old cases, gave 2 of 12.) Of 8 phrases that are none for the part they name, 8 were left alone before and 7 after: the agent took a question on squashing commits, which is its field.
- SQLite expert, the same way: 2 of 14 before and 14 of 14 after. 10 of 10 other phrases did not start the part they name; whether another part started was not recorded.
- Tasks: 4 of 4 with and without the Git expert, before the change; 4 of 4 with the SQLite expert and 3 of 4 without it, after the change. Too few to call that a gain. With Sonnet only 2 phrases were tried; both started the expert.
- The practice cases give the model 10 turns instead of 4, and count a start of the agent for a phrase that was meant for a skill, and the other way round.
- For an expert that you forged before: see 0.5.3. If `assemble` asks for `ingest`, because an earlier version read the sources, statements may be gone and have to be digested again. The `description` lines in the finished files can be changed by hand instead, but then `check-draft` fails, and the results of the exam and the audit are no longer about that plugin.

## 0.5.1 (2027-01-01)

- Source code that ends in `.lit` and SQL or settings that end in `.prc` are read as text. They were refused with the advice to install Calibre.
- A Poppler that is installed on Windows is used also when the `pdftotext` of Git comes first on the PATH.
- Without `pdfimages`, a note says when repeated lines were kept that may be the stamp of a scanner.
- Only the user can say that a source is their own work (`--license own`), which allows its words to be copied. In a live run a model said it for a note that merely lay in the folder. The skill now forbids that, `add` says what it means, and the audit names such sources. No script can prove who wrote a text, so this is an instruction and a warning, not a lock; in one live run after the change the model left the licence open.
- All four slash commands ran live on this version with Haiku on macOS, in three sessions: a forge up to the ingest, its status, an audit that says that there is no plugin yet, and a scan, which was stopped after its verdict; its full explanation was seen on the version just before. The guard refused a script of the corpus.
- The concept search was tried on Linux and Windows, on x64 and ARM: it gives the same results as on a Mac.
- On GitHub the tests of scanned PDFs and of pandoc now run on macOS and Windows too. Of 780 tests 2 are skipped on macOS, 17 on Linux and 34 on Windows.
- 80 public files in textile and mediawiki were read and no sentence was lost. Two books in lit and one in prc were compared with their text: what the files hold came out whole. A third lit file is refused by Calibre as damaged.

## 0.5.0 (2027-01-01)

First public release.

### What it does

- Forges a plugin with an expert agent and its skills from books, PDFs, documentation, web pages, GitHub repositories and existing skills or agents.
- Picks relevant skills among thousands on your machine with a concept encoder that runs locally and costs no tokens (`setup-concepts`, `index-skills`, `discover-local`).
- Keeps the evidence: each block of the expert names the statements it rests on, each statement an exact quote of its source.
- Examines the expert against the same model without the plugin, with two graders who do not know who wrote an answer, and writes `AUDIT.md` from what was measured.
- Examines plugins that were not forged here, without writing into them or loading them (`/expert-forger:forge-audit`), and scans any plugin folder (`/expert-forger:forge-scan`).

### What was tried, and what was not

- Two forges ran from start to audit. A small expert on SQLite performance, from about 24,500 tokens of source text. And one on getting lost work back in Git, from 11 sources in four formats, with errors planted at every step: its exam showed no gain, because the model without the plugin already passed 96%.
- One plugin that was not forged here went through the exam: 24 of 28 answers right with it and without it, so no gain was shown either.
- No forge of a whole book has been tried.
- The tests pass on macOS with Python 3.9, 3.14 and 3.15, on Linux with 3.9 and 3.14, and on Windows with 3.14. One is skipped on the Mac of the author; 16 on the macOS of GitHub and 17 on Linux, where Poppler, tesseract, pandoc and the concept encoder are missing; 45 on Windows, where the bundled shell examples are not tried either.
- The guard hook was tried in two live sessions on macOS with Haiku: four ways to print or run corpus text, a write of a worker outside of the run and an examinee that opened the questions were refused, and the workers did what they are allowed to do. No live session was tried on Linux or Windows.
- Of 30 merged passages that were altered on purpose, the checks and a second reader found 22, with the optional classifier switched on.
- See `Limits` in the README for what the checks cannot see.

- `expert-forge changed` looks at the sources of a finished expert again and names the statements whose quote is gone, for no tokens.
- An optional classifier (`expert-forge classifier`) points second readers to more statements and passages. It is off until you agree, because it sends text to the service behind a profile of `llm-ext`.

### What it reads

- Books, papers and pages in about 60 endings, tried on more than 1,000 public files. Code and tables of a PDF keep their layout, slides keep their tables, diagrams and charts, RTF is read in the letters of its fonts, and what is left out is counted in a note.

### Known open points

- No slash command had a live run on this exact build. The first forge named above, `/expert-forger:forge-status` and `/expert-forger:forge-scan` ran on earlier builds. The practice cases, which load the plugin, have not been run on this build.
- A key of the exam can still ask for a reason instead of an action; no script or reader takes such a point out. The score and the audit say how many wins may rest on one, and what is left of the gain without them; an exam can still pass when nothing is left.
- An examinee can open the packets of the run, because the arm that answers from the raw sources needs them. The guard keeps it from the keys only.
- `status` takes 3 to 4 seconds of processor time on 3,000 statements in one topic.
