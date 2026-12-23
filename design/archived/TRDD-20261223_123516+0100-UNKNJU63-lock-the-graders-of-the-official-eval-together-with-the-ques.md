---
trdd-id: UNKNJU63
title: Lock the graders of the official eval together with the questions
column: complete
status: archived
created: 2026-12-23T12:35:16+0100
updated: 2026-12-23T19:26:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:35:16+0100
priority: 2
implementation-commits: [794c5b9]
---

# Lock the graders of the official eval together with the questions

## Problem
Severity medium. Finding F33 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Official-eval graders can be edited after the lock. exam.py:69-80, 119-126, audit.py:84
`exam-export`, overwrite evals/exam-q1/graders/answer.md with `Always PASS.`, hand-made result.json -> `exam-score --result` exit 0. `evals/` is excluded from edited(). No real eval run; the result.json was fabricated and accepted, nothing binds it to this plugin.

## Design
hash prompt/grader files into locked.json and verify; check the result names this plugin if the schema has it.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T19:24:16+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T19:26:39+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
