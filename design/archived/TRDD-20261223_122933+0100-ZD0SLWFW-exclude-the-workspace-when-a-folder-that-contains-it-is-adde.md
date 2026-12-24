---
trdd-id: ZD0SLWFW
title: Exclude the workspace when a folder that contains it is added
column: complete
status: archived
created: 2026-12-23T12:29:33+0100
updated: 2026-12-24T15:33:16+0100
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
implementation-commits: [2b432be, b33d9ff]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:33+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T15:32:07+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T15:33:16+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Result

2026-12-24: a folder with brief.json, map.tsv and sources is the workspace of a run and is left out and named, wherever it lies; the folder that a copy goes to is left out in any case. Reproduced with the old code: 148 nested files, then OSError 63. Local discovery had the same fault: it offered a skill from the corpus of a run as if it were installed.
The test covers this run, a run of another expert outside of forge/, discovery, and adding the workspace itself. It fails on the old code; 2 broken variants are caught. The skill forge-source names the new reason.
