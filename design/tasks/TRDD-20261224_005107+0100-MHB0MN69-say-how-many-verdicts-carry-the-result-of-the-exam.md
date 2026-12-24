---
trdd-id: MHB0MN69
title: Say how many verdicts carry the result of the exam
column: todo
status: tasked
created: 2026-12-24T00:51:07+0100
updated: 2026-12-24T00:51:07+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T00:51:07+0100
priority: 1
---

# Say how many verdicts carry the result of the exam

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

The SQLite trial passed with "gain +16%, interval +0% to +29%: gain shown". Behind it stand five questions won and none lost. With one win less, or one loss, the interval starts below zero and the result is "not decided". Neither the score nor the audit says so.

## Design
`exam-score` counts wins and losses and prints how many changed verdicts would turn the result. The audit repeats it beside the score. Consider asking for a margin of at least two verdicts before the result counts as shown.

## Acceptance
- [ ] Score and audit give wins, losses and the number of verdicts that would turn the result
- [ ] The trial above is a test case with the answer one
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T00:51:07+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
