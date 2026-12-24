---
trdd-id: BEEO804N
title: Read RST underlines, inline code and leading rules without losing headings
column: complete
status: archived
created: 2026-12-23T12:29:38+0100
updated: 2026-12-24T15:18:17+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:38+0100
priority: 1
implementation-commits: [50aa4e5]
---

# Read RST underlines, inline code and leading rules without losing headings

## Problem
Severity high. Finding H11 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:10-12,25-58 - heading structure lost
- RST `~~~~~~` underline is read as a code fence: sections Sub/Other/Last disappear, chunks start with inserted `~~~~~~`.
- line "```x``` is inline code." opens a fence never closed: headings B, C lost, fake ``` added.
- file starting with "---" (thematic break, not frontmatter): `# A`, `# B` not headings (heading '').

## Design
backtick fence info may not contain backticks; `~~~` under a text line in .rst is an underline; frontmatter only if a closing --- precedes the first heading and lines look like YAML.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:38+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T15:00:17+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T15:18:17+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Result

2026-12-24: titles of .rst and .rst.txt files become Markdown headings in convert.py, with levels in the order in which the kinds of lines appear. Compared with docutils on 2525 files of the CMake manual: 4962 titles, none missing, none extra, all levels equal; without the reader 590 were right.
The gate gained too: behind a title with ~~~~ an attack was only labelled, as if it stood in code; now it is withheld. Inline code in three backticks opens no block. Settings count as such only if every line between the two rules looks like one. Of 7077 study documents five change their headings, none loses one.
Four new tests fail on the old code; 18 broken variants are caught. Left: RST text in files named .txt or without ending is read as before, so ~~~~ below a title still opens code there. AsciiDoc, org and TeX titles are in TRDD-D0WFA2RN.
