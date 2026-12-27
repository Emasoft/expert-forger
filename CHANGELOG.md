# Changelog

Dates are those of the release. The reasons for each change stand in the commits and in `design/`.

## 0.5.0 (2026-12-26)

First public release.

### What it does

- Forges a plugin with an expert agent and its skills from books, PDFs, documentation, web pages, GitHub repositories and existing skills or agents.
- Picks relevant skills among thousands on your machine with a concept encoder that runs locally and costs no tokens (`setup-concepts`, `index-skills`, `discover-local`).
- Keeps the evidence: each block of the expert names the statements it rests on, each statement an exact quote of its source.
- Examines the expert against the same model without the plugin, with two graders who do not know who wrote an answer, and writes `AUDIT.md` from what was measured.
- Examines plugins that were not forged here, without writing into them or loading them (`/expert-forger:forge-audit`), and scans any plugin folder (`/expert-forger:forge-scan`).

### What was tried, and what was not

- One forge ran from start to audit: a small expert on SQLite performance, from about 24,500 tokens of source text. No forge of a whole book has been tried.
- All tests ran on macOS with Python 3.9 and 3.15.
- The guard hook was tried in two live sessions on macOS with Haiku: four ways to print or run corpus text, a write of a worker outside of the run and an examinee that opened the questions were refused, and the workers did what they are allowed to do. No live session was tried on Linux or Windows.
- See `Limits` in the README for what the checks cannot see.

### What it reads

- Books, papers and pages in about 60 endings, tried on more than 1,000 public files. Code and tables of a PDF keep their layout, slides keep their tables, diagrams and charts, RTF is read in the letters of its fonts, and what is left out is counted in a note.

### Known open points

- No command had a live run on this exact build. The forge named above, `/expert-forger:forge-status` and `/expert-forger:forge-scan` ran on earlier builds. No complete exam of a plugin that was not forged here has been run.
- A key of the exam can still ask for a reason instead of an action; no script or reader takes such a point out. The score and the audit say how many wins may rest on one, and what is left of the gain without them; an exam can still pass when nothing is left.
- An examinee can open the packets of the run, because the arm that answers from the raw sources needs them. The guard keeps it from the keys only.
- `status` takes 3 to 4 seconds of processor time on 3,000 statements in one topic.
