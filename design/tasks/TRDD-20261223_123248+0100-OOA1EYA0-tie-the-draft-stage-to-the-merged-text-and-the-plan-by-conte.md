---
trdd-id: OOA1EYA0
title: Tie the draft stage to the merged text and the plan by content
column: todo
status: tasked
created: 2026-12-23T12:32:48+0100
updated: 2026-12-23T12:32:48+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:48+0100
priority: 1
npt: []
---

# Tie the draft stage to the merged text and the plan by content

## Problem
Severity high. Finding F20 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. A hand edit marks DRAFT done while references are stale. audit.py:124
Change merged/vacuum.md (status `[ ] DRAFT`), then `touch` skills/tune-vacuum/SKILL.md -> `[x] DRAFT`, reference lacks the new text. plan.json changes are not tracked at all (READ-ONLY).
Consequence: merge corrections never reach the plugin; check-plugin would pass the stale reference (READ-ONLY).

## Design
record hashes of merged/*.md and plan.json in assembled.json and compare.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:48+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
