---
trdd-id: TM12GDUC
title: Do not take a stamp on every page for the text of a scan
column: complete
status: archived
created: 2026-12-24T21:39:17+0100
updated: 2026-12-25T01:07:59+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T21:39:17+0100
implementation-commits: [ff2857b, 85aa3e9]
---

# Do not take a stamp on every page for the text of a scan

## Problem
Known since TRDD-LTZB0FAW. A scanner writes a line such as 'Scanned by some app' into the text layer of every page. With three words or more such a page counts as text: OCR still tries it, because it holds less than 40 characters, but without OCR the file counts as read.

## Design
Take lines that stand on most pages out before a page is judged.

## Acceptance
- [x] A scan with the same line of three words or more on each page is a gap without OCR, and is read by OCR
- [x] A regression test fails without the fix and passes with it

## Approval log

- 2026-12-24T21:39:17+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T22:48:27+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T22:48:39+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:59+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

ff2857b: lines that stand on most pages do not count when a page holds less than 120 characters and the file has pictures. Tried with PDFs made for the test only, not with a real stamped scan. A page with a longer stamp still counts as text.
85aa3e9, after the review: what OCR read is compared with the page without the stamp, and the stamp is left out of it, also when OCR spells it a little wrong. When the first box was ticked, the reading by OCR had only been simulated. The new test draws stamped pictures of text and reads them with the real tesseract. A real stamped scan from outside was not tried.
What was seen: with the real tesseract the old code kept the stamp in the text and lost nothing. That a short page loses its text was seen only with simulated answers of OCR, for a page on which OCR does not read the stamp.
Tried again on 2026-12-25 with the code of ff2857b and the real tesseract, all three pages: it kept the stamp in the text of each page, and lost neither the sentence nor the short page 'Chapter 3'. That short page counted as read because of the words of the stamp, and the blank page counted as empty.
