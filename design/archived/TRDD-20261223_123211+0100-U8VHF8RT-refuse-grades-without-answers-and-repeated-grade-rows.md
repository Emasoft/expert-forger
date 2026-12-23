---
trdd-id: U8VHF8RT
title: Refuse grades without answers and repeated grade rows
column: complete
status: archived
created: 2026-12-23T12:32:11+0100
updated: 2026-12-23T14:46:56+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:11+0100
priority: 1
implementation-commits: [7438092, 2376804, e0414da]
---

# Refuse grades without answers and repeated grade rows

## Problem
Severity high. Finding F14 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Grades need no answers; duplicate rows override. exam.py:103-113, 146
No answers-*.md at all, hand-written grades.jsonl -> pass (case F12). All-false rows for a and b followed by all-true rows for a -> `expert 100%`, exit 0.
Consequence: a lazy grader or main agent can write the score.

## Design
require one answers file per graded arm with a section per question id; reject duplicate (id, arm), unknown ids and more than two arms.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:11+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:28:13+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T14:46:56+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
