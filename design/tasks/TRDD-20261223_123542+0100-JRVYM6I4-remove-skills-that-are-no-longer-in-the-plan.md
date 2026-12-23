---
trdd-id: JRVYM6I4
title: Remove skills that are no longer in the plan
column: todo
status: tasked
created: 2026-12-23T12:35:42+0100
updated: 2026-12-23T12:35:42+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:35:42+0100
priority: 2
---

# Remove skills that are no longer in the plan

## Problem
Severity medium. Finding F36 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Removed or renamed skills stay in the plugin. draft.py:136-181
Replace 2 skills with `all-in-one`, `assemble` -> on disk `all-in-one, pick-index, tune-vacuum`.
Consequence: stale knowledge ships and can be routed to.

## Design
delete unedited files listed in assembled.json but no longer generated; warn on edited ones.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:42+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
