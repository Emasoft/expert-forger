---
trdd-id: Z5DA2MQU
title: Refuse answers changed after grading
column: dev
status: tasked
created: 2026-12-23T12:35:08+0100
updated: 2026-12-23T14:28:19+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:35:08+0100
priority: 2
---

# Refuse answers changed after grading

## Problem
Severity medium. Finding F32 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Answers newer than grades accepted. exam.py:146
Rewrite answers-a.md to `I do not know.` after grading; `exam-score` -> 100%, exit 0.

## Design
grades.jsonl must be newer than every answers file.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:35:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:28:19+0100 — column → dev by main-agent@expert-forger.
