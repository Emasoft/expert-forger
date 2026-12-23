---
trdd-id: LTZB0FAW
title: Report the real reason when OCR fails
column: todo
status: tasked
created: 2026-12-23T12:30:04+0100
updated: 2026-12-23T12:30:04+0100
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
---

# Report the real reason when OCR fails

## Problem
Severity medium. Finding M4 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:223,396 - wrong OCR error
Scanned PDF with `--lang xxx` -> "scanned PDF that needs tesseract and pdftoppm" (both installed). A text PDF with only tiny pages ("Part One") says the same with ocr off.

## Design
report tesseract stderr; check `tesseract --list-langs` once.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:04+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
