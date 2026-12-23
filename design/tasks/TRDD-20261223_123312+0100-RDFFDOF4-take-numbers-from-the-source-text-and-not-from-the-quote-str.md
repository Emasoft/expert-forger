---
trdd-id: RDFFDOF4
title: Take numbers from the source text and not from the quote string
column: todo
status: tasked
created: 2026-12-23T12:33:12+0100
updated: 2026-12-23T12:33:12+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:33:12+0100
priority: 2
---

# Take numbers from the source text and not from the quote string

## Problem
Severity medium. Finding F23 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Quote punctuation launders numbers. core.py:123-126, digest.py:157-159, 404
Source `See section 14. 500 rows are inserted...`; quote `See section 14,500 rows are inserted` accepted; merged `inserts 14,500 rows per batch` -> `check-merge` exit 0.

## Design
take numbers for evidence from the chunk span matched, not from the worker quote string.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
