---
trdd-id: Q5IZ2HPW
title: Require lists in the answer key
column: dev
status: tasked
created: 2026-12-23T12:34:57+0100
updated: 2026-12-23T14:28:16+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:34:57+0100
priority: 2
---

# Require lists in the answer key

## Problem
Severity medium. Finding F31 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. `must` as a string passes exam-check. exam.py:43-52
`"must":"wait 45 minutes"` -> `problems 0`; number checks see single digits; rubric lists `- w - a - i - t ...`.

## Design
require list of strings (also must_not, evidence).

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:34:57+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:28:16+0100 — column → dev by main-agent@expert-forger.
