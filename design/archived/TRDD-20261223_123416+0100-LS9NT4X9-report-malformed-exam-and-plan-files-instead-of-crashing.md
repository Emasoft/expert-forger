---
trdd-id: LS9NT4X9
title: Report malformed exam and plan files instead of crashing
column: complete
status: archived
created: 2026-12-23T12:34:16+0100
updated: 2026-12-24T23:15:18+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:34:16+0100
priority: 2
implementation-commits: [29ef866, 79b1c7a]
---

# Report malformed exam and plan files instead of crashing

## Problem
Severity medium. Finding F28 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Malformed exam or plan input crashes. exam.py, draft.py:89-117
grades row without id -> KeyError `id`; row as list -> AttributeError; question without topic -> KeyError in exam-score and exam-export; plan.json `[]` -> AttributeError `get`; `"tools":["Skill","Read"]` -> AttributeError `split`.

## Design
schema-check rows and plan, raise ForgeError.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:34:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T22:24:58+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T22:25:17+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T23:15:18+0100 — COMPLETE by main-agent@expert-forger. The review of 79b1c7a had no finding.

## Result

29ef866: the form of plan.json, questions.jsonl, field.jsonl, practice.jsonl and the graders' files is checked where they are read. No document had to change: they describe the right form already. The result files of claude plugin eval are only checked to hold an object.
79b1c7a, after the review: 'map' and 'key' of field questions are checked where they are read, and a practice prompt in Chinese has a test.
