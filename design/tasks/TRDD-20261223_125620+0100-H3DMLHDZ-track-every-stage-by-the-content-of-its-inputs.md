---
trdd-id: H3DMLHDZ
title: Track every stage by the content of its inputs
column: todo
status: tasked
created: 2026-12-23T12:56:20+0100
updated: 2026-12-23T13:01:27+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:20+0100
priority: 1
---

# Track every stage by the content of its inputs

## Problem
Stage status, check results, exam validity and audit age are all judged by file times or by nothing. This one weakness causes findings F03, F15, F19, F20, F26 and F34 of the second audit.

## Design
Write one manifest per stage with the hashes of its inputs and its result. `status`, `audit` and `exam-score` compare hashes. The six cards for these findings become test cases of this one.
Finish this card before TRDD-VCA1AXOK, TRDD-14FQRB1Y, TRDD-7PZB8CUL, TRDD-OOA1EYA0, TRDD-DVBDN7CL and TRDD-FO5ECHR5: their fixes follow from it.

## Acceptance
- [ ] No stage decision uses a file time
- [ ] The reproductions of F03, F15, F19, F20, F26 and F34 give the right status

## Approval log

- 2026-12-23T12:56:20+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
