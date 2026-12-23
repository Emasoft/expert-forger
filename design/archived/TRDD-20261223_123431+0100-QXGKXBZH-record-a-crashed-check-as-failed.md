---
trdd-id: QXGKXBZH
title: Record a crashed check as failed
column: complete
status: archived
created: 2026-12-23T12:34:31+0100
updated: 2026-12-23T20:41:15+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:34:31+0100
priority: 2
implementation-commits: [2962b11]
---

# Record a crashed check as failed

## Problem
Severity medium. Finding F29 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. A crashed check leaves the earlier pass on record. cli.py:79-84
After a pass, add a grades row without id: `exam-score` crashes; `audit` still shows `exam-score | 0 | expert 100%`; same for check-atoms.

## Design
catch Exception in logged()/scored() and log exit 2.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:34:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T20:38:18+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T20:41:15+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
