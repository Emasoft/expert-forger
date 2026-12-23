---
trdd-id: NG6FNCYN
title: Examine the forged expert against a no-plugin baseline
column: complete
status: archived
created: 2026-12-23T00:34:59+0100
updated: 2026-12-23T03:32:12+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:34:59+0100
implementation-commits: [2638cec, 0d8b7a3, bdf82eb, 499870c, f5b4507]
---

# Examine the forged expert against a no-plugin baseline

## Problem
Nothing measured whether the forged agent is an expert. The rubric gave coverage 4 of 5 for merely having skills, and graded the text, not the behaviour.

## Design
- `forge-examiner` writes questions from the source chunks and the knowledge map without seeing the draft: must-have facts, must-not claims, evidence ids.
- `exam-check` verifies evidence ids and that every core topic is examined.
- `exam-export` writes official `evals/` cases, run by `claude plugin eval` with a cost ceiling, or answered by subagents in session.
- `exam-score` reports pass rate per topic and the gain over a no-plugin baseline. Failing topics return to MERGE or DRAFT, at most 3 loops. No gain is reported as no gain.

## Acceptance
- [x] Score, per-topic failures and baseline gain come from result files, not from opinion
- [x] Exported cases load in the official eval tool

## Approval log

- 2026-12-23T00:34:59+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:37:04+0100 — column → dev by user.
- 2026-12-23T03:02:42+0100 — column → testing by main-agent@expert-forger. implemented; acceptance not yet checked
- 2026-12-23T03:32:12+0100 — COMPLETE by main-agent@expert-forger. criteria met, see Verification.

## Verification

Official tool: all 20 exported cases load (2 arms x 20 cases, no budget, no credentials) and a broken case is rejected. Its result file is read by the documented fields and tested with a made-up file; no paid run was made. Trial exam in session: 17 of 19 with the plugin, 15 of 19 without, one run per arm, Haiku, graded by a Sonnet stand-in; the shipped grader is pinned to Haiku and was less consistent.
