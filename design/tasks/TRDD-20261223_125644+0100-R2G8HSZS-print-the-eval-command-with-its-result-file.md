---
trdd-id: R2G8HSZS
title: Print the eval command with its result file
column: todo
status: tasked
created: 2026-12-23T12:56:44+0100
updated: 2026-12-23T12:56:44+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:44+0100
priority: 3
---

# Print the eval command with its result file

## Problem
`exam-export` prints `claude plugin eval` without `--json`, but `exam-score --result` needs that file, and forge-verify gives a different command.

## Design
Print the full command that forge-verify documents.

## Acceptance
- [ ] The printed command runs as shown and its result file is read by exam-score

## Approval log

- 2026-12-23T12:56:44+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
