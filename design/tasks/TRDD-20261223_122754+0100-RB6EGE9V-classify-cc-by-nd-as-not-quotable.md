---
trdd-id: RB6EGE9V
title: Classify CC BY-ND as not quotable
column: todo
status: tasked
created: 2026-12-23T12:27:54+0100
updated: 2026-12-23T12:27:54+0100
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
---

# Classify CC BY-ND as not quotable

## Problem
Severity high. Finding H4 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:51-55,62 - CC BY-ND classified CC-BY-4.0, verbatim
Repro: LICENSE "Attribution-NoDerivatives 4.0 International ... Creative Commons Attribution-NoDerivatives 4.0 International Public License" -> ('CC-BY-4.0','verbatim').

## Design
add ND pattern before CC-BY.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:27:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
