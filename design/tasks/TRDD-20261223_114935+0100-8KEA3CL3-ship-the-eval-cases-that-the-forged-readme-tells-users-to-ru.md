---
trdd-id: 8KEA3CL3
title: Ship the eval cases that the forged README tells users to run
column: todo
status: tasked
created: 2026-12-23T11:49:35+0100
updated: 2026-12-23T11:49:35+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:35+0100
priority: 2
---

# Ship the eval cases that the forged README tells users to run

## Problem
The README template (draft.py:75-79) always prints `claude plugin eval ./<name>`. Cases are written only by `exam-export`. With exam way B (`exam-sheet`), which the trial used, the plugin has no `evals/` folder, so the command has nothing to run.
Evidence: `find out/pg-tuning-expert` shows no evals folder.

## Design
Write the cases into the plugin in both ways without touching the lock of a running exam, or print the Test section only when cases exist.

## Acceptance
- [ ] A plugin examined by way B has loadable eval cases, or no Test section
- [ ] Writing the cases does not void a passed exam
- [ ] A test covers both ways

## Approval log

- 2026-12-23T11:49:35+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
