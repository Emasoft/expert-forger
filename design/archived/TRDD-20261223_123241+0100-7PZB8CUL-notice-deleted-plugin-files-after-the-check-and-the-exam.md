---
trdd-id: 7PZB8CUL
title: Notice deleted plugin files after the check and the exam
column: complete
status: archived
created: 2026-12-23T12:32:41+0100
updated: 2026-12-25T01:07:45+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:41+0100
priority: 1
npt: []
implementation-commits: [ad8ad43]
---

# Notice deleted plugin files after the check and the exam

## Problem
Severity high. Finding F19 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Deleting a plugin file keeps check and exam valid. audit.py:84-92
Delete references/vacuum.md and skills/pick-index/SKILL.md; `status` -> COMPLETE; `audit` has no "changed after its exam".
Consequence: score and PASS claimed for an expert missing half its knowledge.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
compare a manifest hash (names + contents) taken at lock/check time, not mtimes.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:41+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:02:45+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:03:00+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:45+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

ad8ad43, by TRDD-H3DMLHDZ: names and contents of the plugin files are compared, so a deleted file opens CHECK, EXAM and AUDIT again.
