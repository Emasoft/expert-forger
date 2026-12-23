---
trdd-id: 32AVETXL
title: Refuse a merged topic that has no statements
column: todo
status: tasked
created: 2026-12-23T12:31:35+0100
updated: 2026-12-23T12:31:35+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:35+0100
priority: 1
---

# Refuse a merged topic that has no statements

## Problem
Severity high. Finding F07 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Merged file of a topic with no atoms is never checked, and assemble ships it. digest.py:385, draft.py:89-133
merged/locks.md = uncited invented text (`DROP TABLE takes no lock at all, ... 5000 connections`), add `locks` to a plan skill. `check-merge` exit 0 (locks not listed); `assemble` writes references/locks.md with that text. check-plugin failed here only because my pre-edited SKILL.md did not mention the file (a freshly generated SKILL.md lists it: READ-ONLY).
Consequence: a merger or stale file (topic renamed, atoms removed) injects unverified knowledge; load_plan even demands it be placed ("in no skill").

## Design
check_merge must fail on every merged/*.md without atoms; load_plan must reject it.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:35+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
