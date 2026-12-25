---
trdd-id: OOA1EYA0
title: Tie the draft stage to the merged text and the plan by content
column: complete
status: archived
created: 2026-12-23T12:32:48+0100
updated: 2026-12-25T01:07:50+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:48+0100
priority: 1
npt: []
implementation-commits: [ad8ad43]
---

# Tie the draft stage to the merged text and the plan by content

## Problem
Severity high. Finding F20 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. A hand edit marks DRAFT done while references are stale. audit.py:124
Change merged/vacuum.md (status `[ ] DRAFT`), then `touch` skills/tune-vacuum/SKILL.md -> `[x] DRAFT`, reference lacks the new text. plan.json changes are not tracked at all (READ-ONLY).
Consequence: merge corrections never reach the plugin; check-plugin would pass the stale reference (READ-ONLY).

## Design
record hashes of merged/*.md and plan.json in assembled.json and compare.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:48+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:03:02+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:03:18+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:50+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

ad8ad43, by TRDD-H3DMLHDZ: check-draft compares the plugin with merged/, draft/ and now also with plan.json; a touched file changes nothing. README.md, SOURCES.md and plugin.json may be edited by hand, but not be out of date.
Correction: the first case of the card, a touched file after a change of the merged text, was already right before ad8ad43. New is that plugin.json, README.md and SOURCES.md are compared with what the plan and the sources give now. The message of ad8ad43 says otherwise in that point.
