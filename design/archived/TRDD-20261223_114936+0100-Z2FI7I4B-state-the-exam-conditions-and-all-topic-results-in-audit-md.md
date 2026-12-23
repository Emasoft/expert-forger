---
trdd-id: Z2FI7I4B
title: State the exam conditions and all topic results in AUDIT.md
column: complete
status: archived
created: 2026-12-23T11:49:36+0100
updated: 2026-12-23T18:56:47+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:36+0100
priority: 1
implementation-commits: [e0fad7c]
---

# State the exam conditions and all topic results in AUDIT.md

## Problem
`AUDIT.md` gives "expert 90%; gain +11%" with no model, number of runs, way (A or B), grader, voided runs or changed keys. The trial had one run per arm, a stand-in grader, one voided run and three keys rewritten after the first run: a reader cannot know. The `check-merge` row shows only the first topic ("configuration: ok cited 9/9"), because the first output line is logged.

## Design
Record with each score: way, models of both arms and grader, runs, hand-outs so far, keys changed between hand-outs. Log a summary line for `check-merge`: topics ok of all, statements cited, dropped, high-value dropped. List high-value drops with their reasons under Gaps.

## Acceptance
- [x] AUDIT.md names way, models, runs, voided runs and changed keys
- [x] The check-merge row covers all topics
- [x] Tests assert both

## Approval log

- 2026-12-23T11:49:36+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T18:56:29+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T18:56:47+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
