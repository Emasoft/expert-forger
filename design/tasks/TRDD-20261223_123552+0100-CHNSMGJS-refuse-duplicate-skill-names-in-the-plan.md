---
trdd-id: CHNSMGJS
title: Refuse duplicate skill names in the plan
column: todo
status: tasked
created: 2026-12-23T12:35:52+0100
updated: 2026-12-23T12:35:52+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:35:52+0100
priority: 2
---

# Refuse duplicate skill names in the plan

## Problem
Severity medium. Finding F37 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Duplicate skill names accepted. draft.py:102-111
Both skills `tune-vacuum` with no prior output -> exit 0; one SKILL.md lists only `references/indexes.md`; vacuum.md orphaned.

## Design
reject duplicates.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:52+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
