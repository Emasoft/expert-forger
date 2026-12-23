---
trdd-id: ELFB2LAR
title: Read shell options correctly in the guard
column: todo
status: tasked
created: 2026-12-23T12:55:02+0100
updated: 2026-12-23T12:55:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:02+0100
priority: 2
---

# Read shell options correctly in the guard

## Problem
Severity medium. Finding G-02 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. `-e`, `-euo pipefail` swallow the script name
guard_exec.py:20, :92. `TAKES_VALUE` applies `-e/-o/-n/-I` to shells, where `-e`, `-n`, `-I` take no value; combined `-euo` is not recognised, so `pipefail` is read as the script.
Allowed: `bash -e forge/pg/sources/s1/x.sh`, `sh -e ...`, `bash -euo pipefail ...`, `bash -euxo pipefail ...`. (`bash -x` and `python3 -u` are denied.)
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
per-interpreter option tables; for shells only `-c`, `-o`/`-O` (also as last letter of a cluster) take a value.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
