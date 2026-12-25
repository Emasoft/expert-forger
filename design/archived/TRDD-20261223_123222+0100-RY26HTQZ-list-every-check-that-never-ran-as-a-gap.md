---
trdd-id: RY26HTQZ
title: List every check that never ran as a gap
column: complete
status: archived
created: 2026-12-23T12:32:22+0100
updated: 2026-12-25T01:07:26+0100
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
implementation-commits: [15ef4c7, 850db59]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:22+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:04:13+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:04:32+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:26+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

15ef4c7: a fixed list of seven checks; each one that never ran is a gap. A plugin examined from outside has a list of its own.
