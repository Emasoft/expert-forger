---
trdd-id: SXB62QZI
title: Refuse an empty merge and undocumented drop reasons
column: todo
status: tasked
created: 2026-12-23T12:31:39+0100
updated: 2026-12-24T01:11:29+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:39+0100
priority: 1
---

# Refuse an empty merge and undocumented drop reasons

## Problem
Severity high. Finding F08 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Empty merge passes. digest.py:381-426
(a) merged = only `<!-- a:A -->` -> `ok cited 1/1 tokens 6`. (b) empty file + dropped.tsv `A<TAB>.` -> exit 0 with note `1 high-value atoms dropped`. (c) reason `duplicate` (no id) -> exit 0, no note. (d) `Duplicate of a00000000` (capital) -> exit 0, the duplicate-target check is skipped.
Consequence: a lazy merger loses all knowledge and passes "nothing lost".

## Design
accept only the documented reason grammar (forge-merger.md), case-insensitive; a mark needs a non-empty body; fail above a drop share for high-value atoms.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

## Notes

- 2026-12-23, trial forge of TRDD-YXVEHBNH: the documented reasons have none for a community claim that is false while no firm statement says so. The merger wrote "overruled by" with an id that does not contradict the claim (CREATE INDEX with an INCLUDE clause). Add a reason for this case, or require that the named statement concerns the same matter.
- 2026-12-24, same trial: the true rule "a composite index helps only when the query filters on a leading prefix of its columns" was dropped as overruled by a statement on partial sorting that does not contradict it. The check accepted it because the named id exists. This one is high-value knowledge that the expert now lacks.
