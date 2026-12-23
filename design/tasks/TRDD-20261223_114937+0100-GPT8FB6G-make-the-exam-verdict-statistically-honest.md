---
trdd-id: GPT8FB6G
title: Make the exam verdict statistically honest
column: todo
status: tasked
created: 2026-12-23T11:49:37+0100
updated: 2026-12-23T11:49:37+0100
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
---

# Make the exam verdict statistically honest

## Problem
A gain above zero passes (exam.py:175). On 19 questions with one run per arm, one lucky answer is enough. The trial gain was 17 against 15. `exam-export` prints `--runs 1`.

## Design
Run each arm at least three times, report the paired result per question with an interval, and use three verdicts: gain shown, no gain shown, not decided. Only "gain shown" reads as success. Prefer more questions to more runs when the budget is limited.

## Acceptance
- [ ] The verdict 'not decided' exists and the trial numbers give it
- [ ] Way A and way B accept several runs per arm
- [ ] The interval is in AUDIT.md

## Approval log

- 2026-12-23T11:49:37+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
