---
trdd-id: 4CX4CHX0
title: Refuse a chunk size of zero or less
column: complete
status: archived
created: 2026-12-23T12:30:50+0100
updated: 2026-12-26T04:00:56+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:50+0100
priority: 3
implementation-commits: [e461b24]
---

# Refuse a chunk size of zero or less

## Problem
Severity low. Finding L3 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED `--max-tokens 0` / `-5` accepted.

## Design
minimum.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:50+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:17:27+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:17:32+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:00:56+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): ingest() now refuses a limit below 1 and names --max-tokens. test_read.ChunkSize failed before (no error for 0) and passes.
