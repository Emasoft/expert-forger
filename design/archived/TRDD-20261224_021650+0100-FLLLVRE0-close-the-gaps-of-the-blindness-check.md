---
trdd-id: FLLLVRE0
title: Close the gaps of the blindness check
column: complete
status: archived
created: 2026-12-24T02:16:50+0100
updated: 2026-12-24T02:45:12+0100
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
implementation-commits: [318990f, 7aa7501]
---

# Close the gaps of the blindness check

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

Follow-up of TRDD-CYR2GFBI, found in review. A word that a third arm uses counts as field language although the bare model never uses it. One or two telling answers pass without a word. A refusal leaves no trace, so an arm can answer several times unseen. The agent file tells the expert to name unconfirmed and disagreeing sources, the exam tells it not to. Examinees are general-purpose agents, which load the user's rules.

## Design
Only words of every arm belong to the field. Name answers below the threshold in the summary. Log each refusal once and show it in the audit. A `forge-examinee` agent without the user's rules holds the words on how to answer, for every arm.

## Acceptance
- [x] With three arms, a word of two of them is still a tell
- [x] Answers below the threshold are named
- [x] Each refusal stands in the audit, and so does a reason given with --not-blind
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T02:16:50+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T02:45:12+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column todo).

## Notes

- 2026-12-24, live runs with the expert of the SQLite trial (Haiku, 34 questions): first wording 7 answers with such words, refused; wording with examples and a last look 0 and 0 in two runs. Those two runs had examples from the same field; the committed examples come from baking and have not been run. No grading was done, so nothing is known about the quality of these answers.
