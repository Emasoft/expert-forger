---
trdd-id: LXNH2UGV
title: Leave the stamp of a scanner out of a page on which OCR finds nothing
column: complete
status: archived
created: 2026-12-25T01:20:05+0100
updated: 2026-12-25T09:43:40+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-25T01:20:05+0100
implementation-commits: [8c3ba48, 5b7d754, d21e4d4]
---

# Leave the stamp of a scanner out of a page on which OCR finds nothing

## Problem
Severity low. Left over from TRDD-TM12GDUC and found by the review of 2026-12-25. Where OCR finds nothing on a stamped page, the text of the page is still the line of the scanner, for example 'Scanned with the Pocket Machine app', and goes into a chunk.

## Design
OCR has looked at such a page, so what it did not find is not there: take the page without its stamp. A page that OCR could not read, or was not asked to read, keeps its text.

## Acceptance
- [x] A blank page with a stamp gives no text after OCR
- [x] The test fails without the fix and passes with it

## Approval log

- 2026-12-25T01:20:05+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T02:05:38+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T09:43:40+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

8c3ba48. Tried with pages made for the test and the real tesseract.
5b7d754, after the review: 8c3ba48 also took out a short sentence that an author repeats on every page of a file with pictures. The line now stays once, where it stood first, and the note on the file names it. Lines that differ in a number stay each, unless the number runs with the pages. So one page of a stamped scan still holds the stamp, on purpose.
d21e4d4, after the second review: a numbered sentence stays on every page also when its number runs with the pages; only a bare page number of up to two words is left out, and the note counts them. The case of the repeated sentence is tested with a stand-in for OCR, not with tesseract.
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.
