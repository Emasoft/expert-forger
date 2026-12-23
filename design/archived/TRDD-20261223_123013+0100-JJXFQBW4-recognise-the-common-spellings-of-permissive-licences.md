---
trdd-id: JJXFQBW4
title: Recognise the common spellings of permissive licences
column: complete
status: archived
created: 2026-12-23T12:30:13+0100
updated: 2026-12-23T13:54:05+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:13+0100
priority: 2
implementation-commits: [ae00588]
---

# Recognise the common spellings of permissive licences

## Problem
Severity medium. Finding M7 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:64,75 - permissive licences treated as summarize
"CC BY 4.0" and "Creative Commons Attribution 4.0" -> summarize; SKILL.md `license: MIT License` with no LICENSE file -> ('unknown','summarize').

## Design
normalise spaces; try reuse patterns on the field before discarding it.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:13+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:54:03+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:54:05+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
