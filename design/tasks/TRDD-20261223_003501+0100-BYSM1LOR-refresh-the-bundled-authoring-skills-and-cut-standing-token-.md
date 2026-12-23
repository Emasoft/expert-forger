---
trdd-id: BYSM1LOR
title: Refresh the bundled authoring skills and cut standing token cost
column: testing
status: tasked
created: 2026-12-23T00:35:01+0100
updated: 2026-12-23T03:02:43+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: refactor
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:35:01+0100
---

# Refresh the bundled authoring skills and cut standing token cost

## Problem
- The seven bundled plugin-dev skills state outdated facts: 1-based arguments (about 195 places), colors, hook events and types, commands as a separate mechanism from skills, SSE as a normal transport.
- Forge skills repeat each other: long command lines, checklists and rules restated in the router, the stage skill and the agent.
- Secret-shaped examples block commits.

## Design
Correct facts in place against the current docs, record every change in NOTICE. Replace per-skill scripts by one `expert-forge` command on PATH, so skills name a verb instead of a path. Each rule is stated once, where it is used.

## Acceptance
- [ ] A worker report lists each corrected statement with its documentation source
- [ ] NOTICE records the modifications
- [ ] Forge skill bodies shrink; before and after token counts are recorded

## Approval log

- 2026-12-23T00:35:01+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:37:06+0100 — column → dev by user.
- 2026-12-23T03:02:43+0100 — column → testing by main-agent@expert-forger. implemented; acceptance not yet checked
