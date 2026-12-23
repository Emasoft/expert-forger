---
trdd-id: GD2SA9S4
title: Record which arm was the expert
column: todo
status: tasked
created: 2026-12-23T12:37:02+0100
updated: 2026-12-23T12:37:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:37:02+0100
priority: 3
---

# Record which arm was the expert

## Problem
Severity low. Finding F46 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

low, READ-ONLY. `--expert` letter is free and not recorded in the log or AUDIT; the other letter swaps expert and baseline. exam.py:103-112, cli.py.

## Design
See the problem.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:37:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
