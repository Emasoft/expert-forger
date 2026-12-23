---
trdd-id: PB120Z63
title: Refuse to score an exam that failed its own check
column: complete
status: archived
created: 2026-12-23T12:32:02+0100
updated: 2026-12-23T14:46:30+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:02+0100
priority: 1
implementation-commits: [7438092, 2376804, e0414da]
---

# Refuse to score an exam that failed its own check

## Problem
Severity high. Finding F12 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. exam-score does not require exam-check. exam.py:142-175
questions.jsonl = one row `Is water wet?`, no evidence. `exam-check` exit 1 (3 problems); `exam-sheet`; `exam-score` -> `expert 100% of 1 questions`, exit 0, AUDIT row exit 0, no gap. exam-check is also never logged (cli.py:103).
Consequence: exam score inflated with an exam the checker refuses.

## Design
run check() inside score() (and in lock()); log exam-check.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:28:06+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T14:46:30+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
