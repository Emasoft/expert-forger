---
trdd-id: D9LZC6DV
title: Keep the guard within its time limit on very long commands
column: complete
status: archived
created: 2026-12-23T12:55:23+0100
updated: 2026-12-26T04:02:58+0100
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
implementation-commits: [1ad5b99, 79df3ff]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:23+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:31:05+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:31:10+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:58+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: LongCommands on the old code was still running after 60 s. The new reader handled a quoted 2 MB command in about 0.1 s of processor time. Above 200,000 letters, or after 3 s, a command is only searched and refused if it names a corpus path. That also covers deep nesting and variables that double each time.
It left open: Between 50 KB and 200 KB commands are followed normally, not refused as the card suggested.
Repaired after an independent review: Reproduced: a 10,000-letter line with no run near took 3.4 s of CPU in the reviewed state, and the 150,000-letter version of the test did not end within 400 s. PATHS now starts only at the start of a word, so its time grows with the length only. A clock (signal.setitimer) also raises out of the middle of a slow pattern, and the simpler search that follows has its own clock and refuses near a run when it is late as well. SlowSearches: the 10,000-letter case failed on the reviewed file and the slow-pattern case did not end in 15 s there; both pass now. (shortened)
