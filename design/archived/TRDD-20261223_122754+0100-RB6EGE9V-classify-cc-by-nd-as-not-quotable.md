---
trdd-id: RB6EGE9V
title: Classify CC BY-ND as not quotable
column: complete
status: archived
created: 2026-12-23T12:27:54+0100
updated: 2026-12-23T13:53:40+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:27:54+0100
priority: 1
implementation-commits: [ae00588]
---

# Classify CC BY-ND as not quotable

## Problem
Severity high. Finding H4 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:51-55,62 - CC BY-ND classified CC-BY-4.0, verbatim
Repro: LICENSE "Attribution-NoDerivatives 4.0 International ... Creative Commons Attribution-NoDerivatives 4.0 International Public License" -> ('CC-BY-4.0','verbatim').

## Design
add ND pattern before CC-BY.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:27:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:53:38+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:53:40+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
