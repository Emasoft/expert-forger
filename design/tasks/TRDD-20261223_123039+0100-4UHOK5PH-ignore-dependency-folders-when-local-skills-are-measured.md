---
trdd-id: 4UHOK5PH
title: Ignore dependency folders when local skills are measured
column: todo
status: tasked
created: 2026-12-23T12:30:39+0100
updated: 2026-12-23T12:30:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:39+0100
priority: 2
---

# Ignore dependency folders when local skills are measured

## Problem
Severity medium. Finding M14 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:284 - discover-local token count includes node_modules
Skill with 4 MB node_modules/big.js -> tokens 1000010 (real ~10); also walks it (slow).

## Design
prune SKIP_DIRS.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
