---
trdd-id: 637CTNLD
title: Check all text files for copied passages
column: todo
status: tasked
created: 2026-12-23T12:36:08+0100
updated: 2026-12-23T12:36:08+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:08+0100
priority: 2
---

# Check all text files for copied passages

## Problem
Severity medium. Finding F39 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Licence check skips files. draft.py:224
60 copied words in .sql, .js, .yaml and references/SOURCES.md -> `copied passages: 0` (control in .md: 1). Nested LICENSE excluded too.

## Design
scan all text files; exclude only root LICENSE and SOURCES.md.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
