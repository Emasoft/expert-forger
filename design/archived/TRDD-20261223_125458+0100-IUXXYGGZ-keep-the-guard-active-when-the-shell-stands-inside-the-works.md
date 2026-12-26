---
trdd-id: IUXXYGGZ
title: Keep the guard active when the shell stands inside the workspace
column: complete
status: archived
created: 2026-12-23T12:54:58+0100
updated: 2026-12-26T04:02:21+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:54:58+0100
priority: 2
implementation-commits: [1ad5b99, 79df3ff]
---

# Keep the guard active when the shell stands inside the workspace

## Problem
Severity medium. Finding G-01 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Guard off when cwd is inside forge/
hooks/scripts/guard_exec.py:124-126.
`in_forge` only looks for a `forge` child of cwd or `.../forge/x/sources` in cwd; else `check()` runs only if the command text holds `forge/`.
cwd=W/forge/pg, all allowed: `bash sources/s1/x.sh`, `cd sources/s1 && bash x.sh`, `python3 sources/s1/x.py`, `./sources/s1/x.sh`, `chmod +x sources/s1/x.sh`. cwd=W/forge, all allowed: `bash pg/sources/s1/x.sh`, `./pg/sources/s1/x.sh`.
Consequence: a session whose cwd is inside the workspace gets no guard for relative paths. READ-ONLY, not tested: if the main session keeps the cwd between Bash calls, one earlier `cd forge/<name>` is enough, which would make this high.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
drop the early exit; resolve paths against cwd and match `sources` under any ancestor holding `brief.json`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:54:58+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:42:47+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:42:55+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:21+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Every command of the card was already refused by the current code. One case still failed: a shell in another folder of the run, `bash ../sources/s1/x.sh` from merged/. The guard now looks upwards for the run. Proof: InsideTheWorkspace.
