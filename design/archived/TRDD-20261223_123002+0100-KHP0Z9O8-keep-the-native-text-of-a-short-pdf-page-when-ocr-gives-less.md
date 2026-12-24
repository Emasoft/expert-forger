---
trdd-id: KHP0Z9O8
title: Keep the native text of a short PDF page when OCR gives less
column: complete
status: archived
created: 2026-12-23T12:30:02+0100
updated: 2026-12-24T18:54:59+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:02+0100
priority: 2
implementation-commits: [a4085bf, 9c923c6]
---

# Keep the native text of a short PDF page when OCR gives less

## Problem
Severity medium. Finding M3 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:384-397 - OCR replaces native text of short pages, even with nothing
2-page PDF, page 2 "Never run VACUUM FULL live." (<40 chars). convert(lang="xxx") page 2 = '' (flag "empty:1 of 2 pages"). ocr off keeps it.

## Design
keep the native text unless OCR returns more.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T17:51:46+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T17:52:00+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T18:54:59+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

a4085bf: OCR replaces a page only when it gives more. A page is empty when it has fewer than three words, not fewer than 40 letters, so a document of short pages is read. The error of the tool is shown, for example a language that is missing.
9c923c6: a page also counts as text with six or more characters of Chinese, Japanese, Korean or Thai, because OCR writes a space behind each and no word of two letters is left. A page that cannot be drawn is an error now, not a blank page.
No independent review exists of 9c923c6, so its author read it again on 2026-12-24. Result: one fault, headings in a pre block of a web page, which does not concern this card; fixed in 2d86519.
