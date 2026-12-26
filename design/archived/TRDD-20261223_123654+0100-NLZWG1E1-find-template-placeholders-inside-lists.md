---
trdd-id: NLZWG1E1
title: Find template placeholders inside lists
column: complete
status: archived
created: 2026-12-23T12:36:54+0100
updated: 2026-12-26T04:02:07+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:54+0100
priority: 3
implementation-commits: [0b5532e]
---

# Find template placeholders inside lists

## Problem
Severity low. Finding F45 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

low. validate.py:71. SKILL.md body `- TODO-FORGE write the procedure.`; `CLI validate <plug> --strict` -> `PASS todo-indented: ... errors 0, warnings 0`, exit 0.

## Design
match the marker anywhere in a line.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:52:00+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:52:05+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:07+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: TODO-FORGE in a list item, numbered item, sentence or table cell passed. It is now found anywhere in a line outside code, and still at the head of a line inside code. tests/test_scan.py Placeholders failed (4 failures) before and passes now.
It left open: A marker in the middle of a line inside code is not reported, because the guides mention it that way.
