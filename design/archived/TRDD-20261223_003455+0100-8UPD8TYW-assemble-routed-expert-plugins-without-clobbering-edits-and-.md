---
trdd-id: 8UPD8TYW
title: Assemble routed expert plugins without clobbering edits and with licence enforcement
column: complete
status: archived
created: 2026-12-23T00:34:55+0100
updated: 2026-12-23T03:30:57+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:34:55+0100
implementation-commits: [2638cec, 9bcf083, 330284c]
---

# Assemble routed expert plugins without clobbering edits and with licence enforcement

## Problem
- Re-running `assemble.py` overwrote finished hand edits without warning.
- Targets were not validated: a decision could write outside the skill folder.
- Licence rules existed only as prose: all-rights-reserved text could be copied verbatim into the plugin.
- The agent body held raw knowledge, paid again on every spawn, and no statement of how an expert works.

## Design
`plan.json` maps skills to topics. `assemble` writes references from merged topics, skeletons for the hand-written parts, SOURCES.md, README and LICENSE; it never overwrites a file edited since the last run. `check-overlap` fails when a long word run from a summarize-only source appears in the output. The agent template holds scope, working method, non-negotiable rules, routing and refusal to guess; detail stays in references.

## Acceptance
- [x] Edited files survive a second run, by test
- [x] Unsafe names are refused, by test
- [x] Verbatim copying from a restricted source fails, by test

## Approval log

- 2026-12-23T00:34:55+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:36:59+0100 — column → dev by user.
- 2026-12-23T03:02:39+0100 — column → testing by main-agent@expert-forger. implemented; acceptance not yet checked
- 2026-12-23T03:30:57+0100 — COMPLETE by main-agent@expert-forger. criteria met, see Verification.

## Verification

Tests: edits_survive_and_references_are_refreshed, bad_plans_are_refused, copied_text_from_a_restricted_source_fails, assembling_again_without_changes_touches_nothing. The PostgreSQL trial plugin was assembled with it.
