---
trdd-id: CYR2GFBI
title: Keep the grading blind when the expert names its sources
column: todo
status: tasked
created: 2026-12-24T00:51:04+0100
updated: 2026-12-24T00:51:04+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T00:51:04+0100
priority: 1
---

# Keep the grading blind when the expert names its sources

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

The sheets hide who wrote an answer, but 26 of the 34 answers of the expert speak of "the references" or name a file of the plugin, and no answer of the baseline does. A grader can tell the arms apart. In the trial only one of the five questions that made the gain has an answer with a plugin file in it, so the effect on the result is unknown, not shown.

## Design
Tell both examinees to answer as if to a user and to name no file, reference or source of theirs. `exam-grade` looks for words that only one arm uses (names of files and skills of the plugin, "the references") and refuses such answers or has them written again before anyone grades. Never rewrite an answer by script.

## Acceptance
- [ ] Answers that name parts of the plugin are refused before grading, with their questions
- [ ] The instructions for both examinees are the same except for the plugin
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T00:51:04+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
