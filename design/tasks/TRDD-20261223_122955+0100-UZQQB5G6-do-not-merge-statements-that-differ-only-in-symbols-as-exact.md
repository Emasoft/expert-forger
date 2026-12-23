---
trdd-id: UZQQB5G6
title: Do not merge statements that differ only in symbols as exact duplicates
column: todo
status: tasked
created: 2026-12-23T12:29:55+0100
updated: 2026-12-23T12:29:55+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:55+0100
priority: 2
---

# Do not merge statements that differ only in symbols as exact duplicates

## Problem
Severity medium. Finding M1 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:175-182, core.py:123-126 - "exact" duplicates ignore symbols
"lag > 10 and retries != 0" and "lag < 10 and retries == 0" -> `exact duplicates merged 1`, second dropped. norm equal also: "-1"/"1", "C++"/"C#".
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
dedup key = whitespace-collapsed raw text.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:55+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
