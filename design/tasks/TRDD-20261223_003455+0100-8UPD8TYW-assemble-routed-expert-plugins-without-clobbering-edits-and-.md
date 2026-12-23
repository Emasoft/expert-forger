---
trdd-id: 8UPD8TYW
title: Assemble routed expert plugins without clobbering edits and with licence enforcement
column: testing
status: tasked
created: 2026-12-23T00:34:55+0100
updated: 2026-12-23T03:02:39+0100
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
- [ ] Edited files survive a second run, by test
- [ ] Unsafe names are refused, by test
- [ ] Verbatim copying from a restricted source fails, by test

## Approval log

- 2026-12-23T00:34:55+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:36:59+0100 — column → dev by user.
- 2026-12-23T03:02:39+0100 — column → testing by main-agent@expert-forger. implemented; acceptance not yet checked
