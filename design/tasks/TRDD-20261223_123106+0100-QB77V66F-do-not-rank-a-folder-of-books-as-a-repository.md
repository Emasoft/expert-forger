---
trdd-id: QB77V66F
title: Do not rank a folder of books as a repository
column: todo
status: tasked
created: 2026-12-23T12:31:06+0100
updated: 2026-12-23T12:31:06+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:06+0100
priority: 3
---

# Do not rank a folder of books as a repository

## Problem
Severity low. Finding L7 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:125-135: folder of books is kind "repo" (rank 4) unless --kind.

## Design
See the problem.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:06+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
