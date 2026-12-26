---
trdd-id: GD2SA9S4
title: Record which arm was the expert
column: complete
status: archived
created: 2026-12-23T12:37:02+0100
updated: 2026-12-26T04:02:16+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:37:02+0100
priority: 3
implementation-commits: [0ca4f4a]
---

# Record which arm was the expert

## Problem
Severity low. Finding F46 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

low, READ-ONLY. `--expert` letter is free and not recorded in the log or AUDIT; the other letter swaps expert and baseline. exam.py:103-112, cli.py.

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:37:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:36:02+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:36:07+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:16+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: `exam.score` with expert `b` raised nothing, so the plugin and the baseline swapped silently. `exam-sheet` now records expert `a` and baseline `b` in the hand-out row of history.jsonl. The score refuses another `--expert`, or `--sources b`, and the AUDIT conditions say "The plugin's arm was answers-a." A hand-out without a recorded letter adds "as stated by the forger". Two tests in test_arms.Arms failed before and pass now. forge-verify says this.
It left open: The `--expert` help text in cli.py is stale (see docs).
Correction: the help text of --expert was corrected in 38303f9.
