---
trdd-id: B2Y92B1P
title: Tell sentences full of names from lists of values for the copy limit
column: complete
status: archived
created: 2026-12-24T22:48:41+0100
updated: 2026-12-25T01:07:14+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T22:48:41+0100
implementation-commits: [9e2d3ba, 65a4063]
---

# Tell sentences full of names from lists of values for the copy limit

## Problem
Follows the closed card TRDD-VBQ4PUZ3, whose result says that the rule was right on all 19 constants of the finished run. That is wrong: it was right on 18. 'PRAGMA incremental_vacuum(100) reclaims up to 100 pages' is a sentence and passed as a list. The part of the rule for other languages was never measured either.

## Design
Measure on sentences and code of the study documents, and choose the limits by that.

## Acceptance
- [x] The sentence above counts as prose, and sentences in German, French, Spanish, Italian and Russian do too
- [x] The rule is measured on sentences and on code, and the figures stand beside it
- [x] A regression test fails without the fix and passes with it

## Approval log

- 2026-12-24T22:48:41+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T22:49:06+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T22:49:19+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:14+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

9e2d3ba: small words of ten languages from a share of 12 percent, and any text in letters other than Latin. On 4000 English sentences and 2010 pieces of code, 14 to 60 words each, 9.4 percent of the sentences pass as lists (9.8 before) and 32.2 percent of the code for prose (42.5 before). German, French and Russian stand in the test; Spanish and Italian were tried by hand. Other languages than English were not measured on real documents.
65a4063, after the review: the limit was chosen on the same documents that gave the figures above. On 1500 other documents 7.4 percent of 3000 sentences pass as lists. For prose pass 35.5 percent of 2816 pieces of code, 33.6 of 280 pieces of settings, 27.6 of 1379 groups of table rows with names or sentences, and 15.9 of 264 with values. With the rule before 9e2d3ba the regression test fails. The message of 9e2d3ba names the closed card TRDD-VBQ4PUZ3 instead of this one.
