---
trdd-id: F81SL17K
title: Count each epub chapter once
column: complete
status: archived
created: 2026-12-23T12:56:05+0100
updated: 2026-12-24T16:43:37+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:05+0100
priority: 3
implementation-commits: [5668a18]
---

# Count each epub chapter once

## Problem
Severity low. Finding C-02 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. EPUB spine repetition multiplies output past the 300 MB cap
convert.py:138-141. 654-byte epub, 500 repeated `itemref` of one 100 KB chapter: 50 MB text in 19 s. Scales with the itemref count.

## Design
visit each manifest item once and cap total text.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:56:05+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T16:28:35+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T16:29:15+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T16:43:37+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

2026-12-24: done with TRDD-MZYOFI2O. A chapter counts once, however often the book lists it. The text cannot pass the limit of 300 MB for the unpacked file any more, so there is no second limit. test_a_chapter_counts_once lists one chapter 501 times. No document describes this.
