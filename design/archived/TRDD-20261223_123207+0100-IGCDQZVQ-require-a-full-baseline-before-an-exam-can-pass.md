---
trdd-id: IGCDQZVQ
title: Require a full baseline before an exam can pass
column: complete
status: archived
created: 2026-12-23T12:32:07+0100
updated: 2026-12-23T14:46:43+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:07+0100
priority: 1
implementation-commits: [7438092, 2376804, e0414da]
---

# Require a full baseline before an exam can pass

## Problem
Severity high. Finding F13 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Exam passes without a baseline or with a 1-question baseline. exam.py:142-175
Grades for arm a only -> `expert 100% ... baseline not measured`, exit 0, no AUDIT gap. Arm b graded only for q3 -> `gain +100% on 1 questions`, exit 0.
Consequence: "beats no plugin" is not established but EXAM is done.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
fail unless every in-field question has both arms.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:07+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:28:09+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T14:46:43+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
