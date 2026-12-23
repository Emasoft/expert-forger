---
trdd-id: CXPRF6OS
title: Refresh knowledge that sits inside an edited agent file
column: todo
status: tasked
created: 2026-12-23T12:36:24+0100
updated: 2026-12-23T12:36:24+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:24+0100
priority: 2
---

# Refresh knowledge that sits inside an edited agent file

## Problem
Severity medium. Finding F41 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium, READ-ONLY. agent_topics knowledge is not refreshed once the agent file is edited. draft.py:168-171
inline merged text is part of agents/<name>.md, which put() keeps after TODOs are written. Later merge fixes only yield "kept your edits".

## Design
put inline knowledge between markers and refresh that block.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:24+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
