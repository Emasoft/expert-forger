---
trdd-id: F81SL17K
title: Count each epub chapter once
column: todo
status: tasked
created: 2026-12-23T12:56:05+0100
updated: 2026-12-23T12:56:05+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:05+0100
priority: 3
---

# Count each epub chapter once

## Problem
Severity low. Finding C-02 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. EPUB spine repetition multiplies output past the 300 MB cap
convert.py:138-141. 654-byte epub, 500 repeated `itemref` of one 100 KB chapter: 50 MB text in 19 s. Scales with the itemref count.

## Design
visit each manifest item once and cap total text.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:56:05+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
