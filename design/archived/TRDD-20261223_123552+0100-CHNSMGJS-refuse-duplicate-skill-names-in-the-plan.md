---
trdd-id: CHNSMGJS
title: Refuse duplicate skill names in the plan
column: complete
status: archived
created: 2026-12-23T12:35:52+0100
updated: 2026-12-25T11:49:46+0100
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
implementation-commits: [299ce91]
---

# Refuse duplicate skill names in the plan

## Problem
Severity medium. Finding F37 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Duplicate skill names accepted. draft.py:102-111
Both skills `tune-vacuum` with no prior output -> exit 0; one SKILL.md lists only `references/indexes.md`; vacuum.md orphaned.

## Design
reject duplicates.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:52+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T10:22:17+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T10:23:52+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T11:49:46+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

299ce91. The plan is refused before anything is written.
299ce91 also holds two tests of JRVYM6I4, which fail on that commit and pass from 154c6de on.
