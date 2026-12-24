---
trdd-id: ZFWP68AJ
title: Keep the final hash sign in headings such as Programming in C#
column: complete
status: archived
created: 2026-12-23T12:30:43+0100
updated: 2026-12-24T15:18:33+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:43+0100
priority: 3
implementation-commits: [50aa4e5]
---

# Keep the final hash sign in headings such as Programming in C#

## Problem
Severity low. Finding L1 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:11: "# Programming in C#" -> heading "Programming in C".

## Design
trailing #s need preceding space.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:43+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T15:18:33+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column todo).

## Result

2026-12-24: closing signs count only behind a space, so C# and F# stay whole. Fixed with TRDD-BEEO804N; test_signs_that_belong_to_a_title_stay fails on the old code. Three study documents had a section C that is now C#. The documents say nothing on this, so none was changed.
