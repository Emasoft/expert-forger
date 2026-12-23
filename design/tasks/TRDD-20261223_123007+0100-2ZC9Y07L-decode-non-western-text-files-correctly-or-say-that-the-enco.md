---
trdd-id: 2ZC9Y07L
title: Decode non-Western text files correctly or say that the encoding was guessed
column: todo
status: tasked
created: 2026-12-23T12:30:07+0100
updated: 2026-12-23T12:30:07+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:07+0100
priority: 2
---

# Decode non-Western text files correctly or say that the encoding was guessed

## Problem
Severity medium. Finding M5 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:439-446 - non-Western encodings become mojibake silently
Shift-JIS txt/html (even with `<meta charset=shift_jis>`) and cp1251 -> cp1252 garbage, flags [].

## Design
honour meta charset; note "decoded as cp1252".

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:07+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
