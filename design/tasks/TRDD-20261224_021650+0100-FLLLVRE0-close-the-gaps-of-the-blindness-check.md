---
trdd-id: FLLLVRE0
title: Close the gaps of the blindness check
column: todo
status: tasked
created: 2026-12-24T02:16:50+0100
updated: 2026-12-24T02:16:50+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T02:16:50+0100
priority: 1
---

# Close the gaps of the blindness check

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

Follow-up of TRDD-CYR2GFBI, found in review. A word that a third arm uses counts as field language although the bare model never uses it. One or two telling answers pass without a word. A refusal leaves no trace, so an arm can answer several times unseen. The agent file tells the expert to name unconfirmed and disagreeing sources, the exam tells it not to. Examinees are general-purpose agents, which load the user's rules.

## Design
Only words of every arm belong to the field. Name answers below the threshold in the summary. Log each refusal once and show it in the audit. A `forge-examinee` agent without the user's rules holds the words on how to answer, for every arm.

## Acceptance
- [ ] With three arms, a word of two of them is still a tell
- [ ] Answers below the threshold are named
- [ ] Each refusal stands in the audit, and so does a reason given with --not-blind
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T02:16:50+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
