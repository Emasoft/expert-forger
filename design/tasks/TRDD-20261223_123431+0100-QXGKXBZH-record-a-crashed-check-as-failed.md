---
trdd-id: QXGKXBZH
title: Record a crashed check as failed
column: todo
status: tasked
created: 2026-12-23T12:34:31+0100
updated: 2026-12-23T12:34:31+0100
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
---

# Record a crashed check as failed

## Problem
Severity medium. Finding F29 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. A crashed check leaves the earlier pass on record. cli.py:79-84
After a pass, add a grades row without id: `exam-score` crashes; `audit` still shows `exam-score | 0 | expert 100%`; same for check-atoms.

## Design
catch Exception in logged()/scored() and log exit 2.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:34:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
