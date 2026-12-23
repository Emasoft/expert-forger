---
trdd-id: D9LZC6DV
title: Keep the guard within its time limit on very long commands
column: todo
status: tasked
created: 2026-12-23T12:55:23+0100
updated: 2026-12-23T12:55:23+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:23+0100
priority: 3
---

# Keep the guard within its time limit on very long commands

## Problem
Severity low. Finding G-08 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Very large commands exceed the 10 s timeout
guard_exec.py:31-48 (shlex is quadratic on long tokens). In a forge cwd: quoted 200 KB 3.0 s; quoted 1 MB 44 s; unquoted 1 MB word 45 s; 2 MB quoted followed by `; bash S/x.sh` still running at 60 s. A hook timeout does not block the call (platform behaviour, READ-ONLY), so it fails open after a 10 s stall.
Normal latency (50 runs, ms, median/p95/max): `python3 -c pass` 39/55/70; hook unrelated 50/58/72; hook in workspace 50/70/78. So about 11 ms plus Python start on every Bash call.

## Design
deny (or regex-scan) commands over ~50 KB that name a corpus path.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:23+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
