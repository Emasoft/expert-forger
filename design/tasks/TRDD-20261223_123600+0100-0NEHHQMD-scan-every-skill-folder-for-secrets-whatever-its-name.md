---
trdd-id: 0NEHHQMD
title: Scan every skill folder for secrets whatever its name
column: todo
status: tasked
created: 2026-12-23T12:36:00+0100
updated: 2026-12-23T12:36:00+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:00+0100
priority: 2
---

# Scan every skill folder for secrets whatever its name

## Problem
Severity medium. Finding F38 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Secret/junk scan skips any folder named `forge`, `.claude`, `.janitor` or `*_dev` at any depth. validate.py:205
skills/forge/SKILL.md holding an AKIA key -> `validate --strict` PASS; same key in skills/do-it/x.md -> ERROR.

## Design
skip only top-level workspace folders.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:00+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
