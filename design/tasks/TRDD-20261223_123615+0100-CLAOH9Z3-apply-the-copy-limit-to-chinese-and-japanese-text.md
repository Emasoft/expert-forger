---
trdd-id: CLAOH9Z3
title: Apply the copy limit to Chinese and Japanese text
column: todo
status: tasked
created: 2026-12-23T12:36:15+0100
updated: 2026-12-23T12:36:15+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:15+0100
priority: 2
---

# Apply the copy limit to Chinese and Japanese text

## Problem
Severity medium. Finding F40 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Licence limits do nothing for CJK text. core.py:123-126
400 CJK characters copied verbatim from restricted source -> `copied passages: 0`. norm() sees one "word"; COPIED_RUN at atoms same (READ-ONLY).

## Design
tokenise CJK per character, with its own threshold.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:15+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
