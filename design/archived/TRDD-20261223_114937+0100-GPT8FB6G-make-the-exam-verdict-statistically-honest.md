---
trdd-id: GPT8FB6G
title: Make the exam verdict statistically honest
column: complete
status: archived
created: 2026-12-23T11:49:37+0100
updated: 2026-12-23T19:23:33+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:37+0100
priority: 1
implementation-commits: [1ddf964]
---

# Make the exam verdict statistically honest

## Problem
A gain above zero passes (exam.py:175). On 19 questions with one run per arm, one lucky answer is enough. The trial gain was 17 against 15. `exam-export` prints `--runs 1`.

## Design
Run each arm at least three times, report the paired result per question with an interval, and use three verdicts: gain shown, no gain shown, not decided. Only "gain shown" reads as success. Prefer more questions to more runs when the budget is limited.

## Acceptance
- [x] The verdict 'not decided' exists and the trial numbers give it
- [x] Way A and way B accept several runs per arm
- [x] The interval is in AUDIT.md

## Approval log

- 2026-12-23T11:49:37+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T19:09:45+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23 — Trial grades through the shipped functions: 4 wins, 2 losses, 13 equal; gain +11%, interval -17% to +36%, not decided. Way A was tested with a made-up result file only; no official run with several runs was made.
- 2026-12-23T19:23:33+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
