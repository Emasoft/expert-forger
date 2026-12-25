---
trdd-id: 5CC38VVB
title: Refuse a draft whose method sections are empty
column: complete
status: archived
created: 2026-12-23T12:32:55+0100
updated: 2026-12-25T02:06:59+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:55+0100
priority: 1
implementation-commits: [5b754e7]
---

# Refuse a draft whose method sections are empty

## Problem
Severity high. Finding F21 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Lazy draft passes every check: just delete the TODO-FORGE lines. validate.py:71, 109 (body length is all that is checked)
assemble, remove the lines containing TODO-FORGE, add LICENSE; `check-plugin` -> PASS exit 0; status `[x] DRAFT [x] CHECK`.
Consequence: agent with empty "How you work" and skills with no procedure accepted.

## Design
require non-empty text under each templated heading and before `## References`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:55+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T01:01:21+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T01:01:48+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T02:06:59+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the review of 2026-12-25.

## Result

5b754e7: check-draft refuses each part of the agent and the skills in which nothing but marks, comments or headings stands. Whether a short text is a good one is for the second reader.
