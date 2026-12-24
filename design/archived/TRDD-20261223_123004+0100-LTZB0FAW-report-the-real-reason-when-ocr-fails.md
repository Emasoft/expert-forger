---
trdd-id: LTZB0FAW
title: Report the real reason when OCR fails
column: complete
status: archived
created: 2026-12-23T12:30:04+0100
updated: 2026-12-24T22:08:38+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:04+0100
priority: 2
implementation-commits: [7754d96, 848e28d]
---

# Report the real reason when OCR fails

## Problem
Severity medium. Finding M4 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:223,396 - wrong OCR error
Scanned PDF with `--lang xxx` -> "scanned PDF that needs tesseract and pdftoppm" (both installed). A text PDF with only tiny pages ("Part One") says the same with ocr off.

## Design
report tesseract stderr; check `tesseract --list-langs` once.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:04+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T21:18:23+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T21:18:42+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T22:08:38+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

7754d96: a missing language and switched-off OCR are named, a PDF of tiny pages is read. A stamp of three words or more on each page still passes as text of that page.
848e28d, after the review: a PDF with pictures and only a few words on each page stays a gap unless OCR has seen its pages.
Closed after the review, which asked for no change to 848e28d.
