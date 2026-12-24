---
trdd-id: RR49KCTK
title: Do not drop skills and chapters in folders named build, target or dist
column: complete
status: archived
created: 2026-12-23T12:28:30+0100
updated: 2026-12-24T12:17:46+0100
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:28:30+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T12:03:36+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T12:17:46+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-24: the reproduction reads all three skills and docs/build, and discover-local finds them. On the study repositories on this disk the old rule lost one folder with documents (cangjie-skill/dist, 54); the two folders that the new rule still leaves out hold none. add-github uses the same copy step; no import from GitHub was run for this. README needed no change: it never spoke of these folders.
