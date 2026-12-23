---
trdd-id: I575PTHN
title: Reject verifier lines that are wrong or incomplete
column: todo
status: tasked
created: 2026-12-23T12:33:33+0100
updated: 2026-12-23T12:33:33+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:33:33+0100
priority: 2
---

# Reject verifier lines that are wrong or incomplete

## Problem
Severity medium. Finding F25 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Bad verdict lines are silently ignored or miscounted. digest.py:197-200
`{"atom":A,"verdict":"remove",...}`, `{"atom":A,"verdict":"drop"}` (no reason), `{"atom":"a00000000","verdict":"drop",...}` -> exit 0, A kept, output says `dropped by verifiers 1` (the nonexistent id).
Consequence: verifier rejections lost.

## Design
reject unknown verdict, missing reason, unknown atom id; count only real removals.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:33+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
