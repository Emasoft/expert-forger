---
trdd-id: RY26HTQZ
title: List every check that never ran as a gap
column: todo
status: tasked
created: 2026-12-23T12:32:22+0100
updated: 2026-12-23T12:32:22+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:22+0100
priority: 1
---

# List every check that never ran as a gap

## Problem
Severity high. Finding F16 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. AUDIT.md says nothing when checks never ran. audit.py:177
Delete checks.jsonl, `audit` -> empty Checks table; gaps only topic + exam. No mention that validate, licence, scanner, check-merge never ran; still states `Statements kept 2, each tied to a verbatim quote`.
Consequence: unchecked plugin reads as having no check gaps.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
fixed list of required checks; each absent one is a gap.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:22+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
