---
trdd-id: M979BDP1
title: Protect workspaces that are not under a forge folder
column: complete
status: archived
created: 2026-12-23T12:55:13+0100
updated: 2026-12-26T04:02:42+0100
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
implementation-commits: [1ad5b99, 79df3ff]
---

# Protect workspaces that are not under a forge folder

## Problem
Severity low. Finding G-05 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Workspaces outside ./forge are unprotected
guard_exec.py:14. `-w` and `EXPERT_FORGE_WS` accept any folder; the regex needs `forge/<name>/sources`. Allowed: `bash myws/sources/s1/x.sh`, `cd .../myws/sources/s1 && ./x.sh`.

## Design
detect a `brief.json` beside `sources`, or refuse such workspaces in `init`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:13+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:49:14+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:49:19+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:42+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: running and reading in myws/ was allowed (5 failures in WorkspaceElsewhere). The files of the run decide now, not the folder name. The Read hook starts for sources/, packets/ and chunks.jsonl anywhere, instead of only below forge/.
It left open: The three new `if` patterns in hooks.json were checked by the validator and a unit test, not in a live session. A recursive search that starts above a run outside forge/ is caught only when that run lies directly below the searched folder and the command or the shell's folder already points to a run.
