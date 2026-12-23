---
trdd-id: RR49KCTK
title: Do not drop skills and chapters in folders named build, target or dist
column: todo
status: tasked
created: 2026-12-23T12:28:30+0100
updated: 2026-12-23T12:28:30+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:28:30+0100
priority: 1
---

# Do not drop skills and chapters in folders named build, target or dist

## Problem
Severity high. Finding H6 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:23-24,108 - folders named build/target/dist/venv silently dropped
Repro: CLI add of skills/{build,target,ok}/SKILL.md -> `files=1`, no "skipped" note. add-github: docs/build/guide.md absent.
Consequence: skills or doc chapters about "build"/"target" disappear.

## Design
skip these only next to a project manifest (never when they hold SKILL.md) and always list skipped dirs.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:28:30+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
