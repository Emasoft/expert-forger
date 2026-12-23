---
trdd-id: R2G8HSZS
title: Print the eval command with its result file
column: complete
status: archived
created: 2026-12-23T12:56:44+0100
updated: 2026-12-23T20:56:34+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:44+0100
priority: 3
implementation-commits: [b3206d0, c0fcc9b]
---

# Print the eval command with its result file

## Problem
`exam-export` prints `claude plugin eval` without `--json`, but `exam-score --result` needs that file, and forge-verify gives a different command.

## Design
Print the full command that forge-verify documents.

## Acceptance
- [x] The printed command runs as shown and its result file is read by exam-score

## Approval log

- 2026-12-23T12:56:44+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T17:28:19+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23 — Printed commands run as shown with the ceiling set to 0: result file written and read by exam-score, which refused it as incomplete. OPEN: a complete run with real scores was never made, for this card or any other. It costs model calls and waits for the user's yes.
- 2026-12-23T17:30:57+0100 — column → testing by main-agent@expert-forger.
- 2026-12-23 — Waits for the user: one paid run (2 questions, with and without the plugin, Haiku, ceiling 0.50 USD) was proposed twice and not answered. Everything that costs nothing is done and verified.
- 2026-12-23T17:38:40+0100 — column → human_review by main-agent@expert-forger.
- 2026-12-23 — The user approved the paid run: "Yes, up to $0.50". 2 questions, each with and without the plugin, on Haiku; no retry without asking if the limit is hit.
- 2026-12-23 — Real run made with the printed command, plus --model haiku and a ceiling of 0.50: 4 agent runs, 34 s, 0.0102 USD. The result file was read by exam-score: expert 2 of 2, baseline 0 of 2, +100%, interval -35% to +100%, not decided. The plugin was a test fixture; its two questions are vague, so this proves the path, not a gain.
- 2026-12-23T20:56:34+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column human_review).
