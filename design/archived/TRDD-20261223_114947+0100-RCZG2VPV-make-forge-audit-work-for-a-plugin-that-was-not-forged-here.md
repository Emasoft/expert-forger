---
trdd-id: RCZG2VPV
title: Make forge-audit work for a plugin that was not forged here
column: complete
status: archived
created: 2026-12-23T11:49:47+0100
updated: 2026-12-24T10:18:06+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:47+0100
priority: 2
---

# Make forge-audit work for a plugin that was not forged here

## Problem
`/forge-audit [plugin]` promises to examine any forged expert. The exam needs map, statements and sources of a workspace (exam.py:23-26). For a plugin without its workspace no step after the validator can run, and forge-router only says "`forge-verify` for the exam idea".

## Design
Either let the exam run without a workspace, with questions from the plugin's stated tasks and official sources, or have the command say at once what it can do for a foreign plugin.

## Acceptance
- [x] `/forge-audit` on a plugin without workspace gives an exam or a clear statement of what is missing
- [x] Command, router and README say the same

## Approval log

- 2026-12-23T11:49:47+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T02:59:11+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T10:18:06+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
