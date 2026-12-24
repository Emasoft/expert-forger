---
trdd-id: RDFFDOF4
title: Take numbers from the source text and not from the quote string
column: complete
status: archived
created: 2026-12-23T12:33:12+0100
updated: 2026-12-24T21:38:50+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:33:12+0100
priority: 2
implementation-commits: [2217f30]
---

# Take numbers from the source text and not from the quote string

## Problem
Severity medium. Finding F23 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Quote punctuation launders numbers. core.py:123-126, digest.py:157-159, 404
Source `See section 14. 500 rows are inserted...`; quote `See section 14,500 rows are inserted` accepted; merged `inserts 14,500 rows per batch` -> `check-merge` exit 0.

## Design
take numbers for evidence from the chunk span matched, not from the worker quote string.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T21:19:40+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T21:19:55+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T21:38:50+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

2217f30: the passage of the source is stored as the quote. On the finished run 270 of 272 quotes matched it sign for sign before, all do now.
Closed after the review. The worker file already asks for a quote copied exactly from the chunk, so no document had to change.
