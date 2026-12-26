---
trdd-id: OF3SQQ00
title: Stop the guard from refusing harmless commands in a workspace
column: complete
status: archived
created: 2026-12-23T12:55:19+0100
updated: 2026-12-26T04:02:53+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:19+0100
priority: 3
implementation-commits: [1ad5b99, 79df3ff]
---

# Stop the guard from refusing harmless commands in a workspace

## Problem
Severity low. Finding G-07 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. False blocks inside a workspace
guard_exec.py:52, :76, :78. Denied: `chmod 644|600 S/x.sh`, `chmod -x|a-x|go-x S/x.sh` (they remove or do not add execute; `-x` contains "x"); `uv run tool.py S/a.md`; `npm run lint -- S`; `docker run -v $PWD/S:/d:ro img`; `go test ./... -run X S/a.md`; `cargo run --bin reader S/a.md`; `cd S && git log -1 && make --version`; `(cd S && ls) && npm test` (subshell cd leaks); single-quoted `echo` or `git commit -m` text containing `$(bash S/x.sh)` or a backticked one; heredoc writing a note whose line starts `bash S/x.sh`.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
parse the chmod mode; do not scan `$()` inside single quotes; restore cwd at `)`; skip heredoc bodies.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:19+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:52:39+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:52:43+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:53+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: 20 cases of HarmlessCommands failed on the old code. The card's commands are allowed now, and their dangerous neighbours (chmod 755, `npm --prefix <corpus> run`, `$(...)` in double quotes) are still refused.
It left open: `docker run -v <corpus>:/d` without `:ro` is refused.
Repaired after an independent review: Same regression as above. The harmless forms of the card stay allowed: `npm run lint -- S`, `cargo run --bin reader S/a.md`, `go test ./... -run X S/a.md`, docker with `:ro` (HarmlessCommands and Runners pass).
