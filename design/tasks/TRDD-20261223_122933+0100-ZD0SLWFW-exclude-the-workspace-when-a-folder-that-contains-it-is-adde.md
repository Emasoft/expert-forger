---
trdd-id: ZD0SLWFW
title: Exclude the workspace when a folder that contains it is added
column: todo
status: tasked
created: 2026-12-23T12:29:33+0100
updated: 2026-12-23T12:29:33+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:33+0100
priority: 1
---

# Exclude the workspace when a folder that contains it is added

## Problem
Severity high. Finding H10 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:107-121 - adding a folder that contains the workspace recurses until crash
Repro: proj/a.md, workspace proj/forge/t; add(ws, proj) -> `OSError [Errno 63] File name too long: .../sources/sbd4d0d/forge/t/sources/sbd4d0d/forge/t/...`.
Consequence: `add .` from the usual cwd (./forge/<name> lives there) fills disk with nested junk.

## Design
exclude ws.root from the walk.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:33+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
