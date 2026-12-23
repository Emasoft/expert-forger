---
trdd-id: M979BDP1
title: Protect workspaces that are not under a forge folder
column: todo
status: tasked
created: 2026-12-23T12:55:13+0100
updated: 2026-12-23T12:55:13+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:13+0100
priority: 3
---

# Protect workspaces that are not under a forge folder

## Problem
Severity low. Finding G-05 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Workspaces outside ./forge are unprotected
guard_exec.py:14. `-w` and `EXPERT_FORGE_WS` accept any folder; the regex needs `forge/<name>/sources`. Allowed: `bash myws/sources/s1/x.sh`, `cd .../myws/sources/s1 && ./x.sh`.

## Design
detect a `brief.json` beside `sources`, or refuse such workspaces in `init`.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:13+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
