---
trdd-id: 2TGMYE9N
title: Make grading reliable and test the grader
column: dev
status: tasked
created: 2026-12-23T11:49:38+0100
updated: 2026-12-23T19:39:05+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:38+0100
priority: 1
---

# Make grading reliable and test the grader

## Problem
`forge-grader` is pinned to haiku. On the same baseline answers it gave 13 of 20 where a Sonnet stand-in gave 15 of 20. Nobody measured which is right. One grading decides the score.
Observed 2026-12-23: a haiku reader of exam keys gave 19 ok and 2 wrong, then changed three more verdicts after criticism without reading the statements again. A verdict counts only as first given; disagreement goes to a second, independent reader and never back to the first one.

## Design
Grade twice with independent runs, send disagreements to a stronger model, and log the agreement rate. Include control answers with known verdicts; a grader that fails a control voids the grading.

## Acceptance
- [ ] Agreement between gradings is recorded in AUDIT.md
- [ ] A failed control answer voids the grading
- [ ] The chosen model is justified by a measurement on graded samples

## Approval log

- 2026-12-23T11:49:38+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T19:39:05+0100 — column → dev by main-agent@expert-forger.
