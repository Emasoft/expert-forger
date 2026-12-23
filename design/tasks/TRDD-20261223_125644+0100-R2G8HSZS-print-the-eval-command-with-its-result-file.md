---
trdd-id: R2G8HSZS
title: Print the eval command with its result file
column: human_review
status: tasked
created: 2026-12-23T12:56:44+0100
updated: 2026-12-23T17:38:40+0100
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
- [ ] The printed command runs as shown and its result file is read by exam-score

## Approval log

- 2026-12-23T12:56:44+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T17:28:19+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23 — Printed commands run as shown with the ceiling set to 0: result file written and read by exam-score, which refused it as incomplete. OPEN: a complete run with real scores was never made, for this card or any other. It costs model calls and waits for the user's yes.
- 2026-12-23T17:30:57+0100 — column → testing by main-agent@expert-forger.
- 2026-12-23 — Waits for the user: one paid run (2 questions, with and without the plugin, Haiku, ceiling 0.50 USD) was proposed twice and not answered. Everything that costs nothing is done and verified.
- 2026-12-23T17:38:40+0100 — column → human_review by main-agent@expert-forger.
