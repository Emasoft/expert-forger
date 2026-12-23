---
trdd-id: LS9NT4X9
title: Report malformed exam and plan files instead of crashing
column: todo
status: tasked
created: 2026-12-23T12:34:16+0100
updated: 2026-12-23T12:34:16+0100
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
---

# Report malformed exam and plan files instead of crashing

## Problem
Severity medium. Finding F28 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Malformed exam or plan input crashes. exam.py, draft.py:89-117
grades row without id -> KeyError `id`; row as list -> AttributeError; question without topic -> KeyError in exam-score and exam-export; plan.json `[]` -> AttributeError `get`; `"tools":["Skill","Read"]` -> AttributeError `split`.

## Design
schema-check rows and plan, raise ForgeError.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:34:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
