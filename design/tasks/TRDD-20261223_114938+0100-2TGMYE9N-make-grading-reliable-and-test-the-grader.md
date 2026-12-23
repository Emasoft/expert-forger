---
trdd-id: 2TGMYE9N
title: Make grading reliable and test the grader
column: dev
status: tasked
created: 2026-12-23T11:49:38+0100
updated: 2026-12-23T20:01:33+0100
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
Refined 2026-12-23. The graders get single answers in mixed order, without arm letters, with control answers of known verdict among them. Two graders judge independently; only disagreements go to a third, stronger one. A failed control voids that grader's sheet. AUDIT.md gets the agreement. Every answer is then read at least twice, so grading costs at least double.
Measurement: 98 blocks (40 real trial answers; 58 controls built from the key: 20 complete, 20 with one point missing, 18 with a mistake added) graded by two Haiku and one Sonnet stand-in (fast-worker, sonnet-worker, not forge-grader). Weak points: one field; one judge (the main agent, who knew which arm was the plugin and the old scores); some plugin answers give themselves away ('my sources'); the controls repeat the key's words, so they test attention, not understanding. Report real answers and controls apart.
Reference verdicts by the written rule (a point that is only implied is not stated), fixed before any grader file was opened. Changed from the first pass: A15 from pass to fail (never says work_mem is too low); the six left open are fails: A14, A18, B4, B6, B10, B15. All fails: A14, A15, A18, B1, B3, B4, B6, B10, B12, B15, B20. The other 29 pass.
Decision rule, fixed before the results: Haiku stays if both Haiku runs make at most 2 more errors than Sonnet on the 40 real answers and at most 2 more on the 58 controls. Otherwise the plugin's graders run on Sonnet. A control kind on which the Sonnet run errs more than once is not used to void a grading.

## Acceptance
- [ ] Agreement between gradings is recorded in AUDIT.md
- [ ] A failed control answer voids the grading
- [ ] The chosen model is justified by a measurement on graded samples

## Approval log

- 2026-12-23T11:49:38+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T19:39:05+0100 — column → dev by main-agent@expert-forger.
