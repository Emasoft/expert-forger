---
trdd-id: Y0S70OLI
title: Keep the OCR pages that another source still needs
column: complete
status: archived
created: 2026-12-24T19:08:08+0100
updated: 2026-12-24T20:03:37+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T19:08:08+0100
implementation-commits: [d7bcb46]
---

# Keep the OCR pages that another source still needs

## Problem
Found by the review of 9c923c6. Removing or replacing a source deletes the pages that OCR read from its files, by hash of the file. Another source can hold the same PDF: then that book goes through OCR again, which can take hours. No text is lost.

## Design
Delete the pages of a file only when no source holds it any more.

## Acceptance
- [x] With the same PDF in two sources, removing one keeps the pages, removing both deletes them
- [x] A regression test fails without the fix and passes with it

## Approval log

- 2026-12-24T19:08:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T19:46:52+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T19:47:07+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T20:03:37+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

d7bcb46: pages go when no source holds their file any more.
Closed after the review, which asked for no change here.
