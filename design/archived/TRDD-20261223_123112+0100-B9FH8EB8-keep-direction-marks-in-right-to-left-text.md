---
trdd-id: B9FH8EB8
title: Keep direction marks in right-to-left text
column: complete
status: archived
created: 2026-12-23T12:31:12+0100
updated: 2026-12-23T13:54:28+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:12+0100
priority: 3
implementation-commits: [ae00588]
---

# Keep direction marks in right-to-left text

## Problem
Severity low. Finding L9 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED gate.py:5: U+200F/200E removed from RTL text and reported as "hidden-characters".

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:54:26+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:54:28+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
