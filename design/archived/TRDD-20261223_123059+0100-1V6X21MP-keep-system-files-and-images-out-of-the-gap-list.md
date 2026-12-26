---
trdd-id: 1V6X21MP
title: Keep system files and images out of the gap list
column: complete
status: archived
created: 2026-12-23T12:30:59+0100
updated: 2026-12-26T04:01:05+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:59+0100
priority: 3
implementation-commits: [e461b24]
---

# Keep system files and images out of the gap list

## Problem
Severity low. Finding L5 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED every folder add with .DS_Store/images prints `GAP ... unreadable binary file`; noise hides real gaps (only 20 shown, ingest.py:202).

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:59+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:15:01+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:15:05+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:01:05+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Seen: .DS_Store, ._ files, Thumbs.db and pictures each printed a GAP line. System files are now passed over; pictures get status 'picture' and one 'NOT READ' line. test_read.Gaps failed before and passes.
It left open: AUDIT.md (audit.py) still lists each picture as 'File not used (picture)'.
