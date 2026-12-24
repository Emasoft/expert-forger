---
trdd-id: 5GPP4NDB
title: Do not lose a fully scanned book when a few pages time out
column: complete
status: archived
created: 2026-12-24T14:33:14+0100
updated: 2026-12-24T18:54:51+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T14:33:14+0100
implementation-commits: [a4085bf, 9c923c6]
---

# Do not lose a fully scanned book when a few pages time out

## Problem
Left open by TRDD-ZDL2LA3Q. OCR stops after three pages in a row that fail. In a book with a text layer that costs a few blank pages. In a scan without text the whole book counts as unreadable, and on a busy machine three slow pages are likely: one page of Planck took 90 of the 120 seconds allowed. What was read before is thrown away too, since ingest keeps no page, so a second run starts from the first page.

## Design
Keep each page that OCR has read in the workspace, by hash of the file, page and language, so that a second ingest goes on where the first stopped. Allow more time per page, and try a page that ran out of time once more at the end. Say how many pages are read and how many wait, and keep the text of a book of which only a part is read.

## Acceptance
- [x] A scan of which three pages in a row time out keeps the pages that were read, and says which are missing
- [x] A second ingest reads only the missing pages
- [x] A regression test fails without the fix and passes with it

## Approval log

- 2026-12-24T14:33:14+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T17:51:28+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T17:51:43+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T18:54:51+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

a4085bf: read pages are kept in sources/.ocr by hash of the file, page and language. Tried with a real scan of three pages: 10 s, then 1 s. With three timeouts in a row the first pages count, and the next run asks for the missing ones only (test). Time per page doubled to 240 and 300 s. No whole scanned book has been read.
9c923c6, after the review, with a correction: the scan of three pages was made for the test from generated lines, it was no real scan. A page that cannot be drawn is an error and is not stored; stored pages go with their source; pages in Chinese, Japanese, Korean or Thai count as text.
No independent review exists of 9c923c6, so its author read it again on 2026-12-24. Result: one fault, headings in a pre block of a web page, which does not concern this card; fixed in 2d86519.
