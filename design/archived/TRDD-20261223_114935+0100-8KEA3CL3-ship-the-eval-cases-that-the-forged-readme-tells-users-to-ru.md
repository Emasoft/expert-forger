---
trdd-id: 8KEA3CL3
title: Ship the eval cases that the forged README tells users to run
column: complete
status: archived
created: 2026-12-23T11:49:35+0100
updated: 2026-12-23T17:27:01+0100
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
implementation-commits: [0c64661]
---

# Ship the eval cases that the forged README tells users to run

## Problem
The README template (draft.py:75-79) always prints `claude plugin eval ./<name>`. Cases are written only by `exam-export`. With exam way B (`exam-sheet`), which the trial used, the plugin has no `evals/` folder, so the command has nothing to run.
Evidence: `find out/pg-tuning-expert` shows no evals folder.

## Design
Write the cases into the plugin in both ways without touching the lock of a running exam, or print the Test section only when cases exist.

## Acceptance
- [x] A plugin examined by way B has loadable eval cases, or no Test section
- [x] Writing the cases does not void a passed exam
- [x] A test covers both ways

## Approval log

- 2026-12-23T11:49:35+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23 — Verified: four new tests fail on bbb987b and pass on 0c64661. The official loader read the shipped cases with a cost ceiling of 0 (nothing reported, no model run); a control case without a grader was reported.
- 2026-12-23T17:26:59+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T17:27:01+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
