---
trdd-id: MZYOFI2O
title: Resolve encoded and relative chapter paths in epub files
column: complete
status: archived
created: 2026-12-23T12:29:43+0100
updated: 2026-12-24T17:00:44+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:43+0100
priority: 1
implementation-commits: [5668a18, 1608fcf]
---

# Resolve encoded and relative chapter paths in epub files

## Problem
Severity high. Finding H12 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:139-141 - epub chapters silently dropped
Repro: href "ch%C3%A9.xhtml" (file ché.xhtml) -> only the other chapter; href "../Text/a.xhtml" from OEBPS/c.opf -> dropped; spine of only missing item -> ''. No note.

## Design
urllib.parse.unquote + posixpath.normpath; note every unresolved spine item.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:43+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T16:02:46+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T16:29:00+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T17:00:44+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

2026-12-24: addresses are decoded and resolved, also with other upper and lower case or another form of an accent. Missing chapters are named, and a book without any text is a gap. Both reproductions of the card give all chapters now.
Measured on 47 books (45 samples of the EPUB standard, 2 of Project Gutenberg): 44 give the same letters as before; three picture books change. In two of them JPEG bytes had been read as text, 495198 and 730126 letters. None of the 47 had lost a chapter by its address, so that part rests on tests alone. All six tests fail on the old code, 24 broken variants are caught.
README says that text inside pictures is read in scanned PDF pages only. No skill or agent file describes the epub reader.
After the review, 1608fcf, and a correction: compared by text and not by number of letters, 43 of 47 books are the same and four picture books differ. Chapters without text are reported from the second one on; one counts as the cover. A page that holds only comments counts as empty, so svg-in-spine is refused now.
