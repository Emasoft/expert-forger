---
trdd-id: P1S3DY3M
title: Give the forge command the same rules as the forger agent
column: todo
status: tasked
created: 2026-12-23T11:49:48+0100
updated: 2026-12-23T11:49:48+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:48+0100
priority: 2
---

# Give the forge command the same rules as the forger agent

## Problem
`/forge` runs in the main conversation and loads only `forge-router`. The rules in `expert-forger-agent` (what the result is judged on, never read corpus files or packets, decide without the user when running as a subagent) do not apply there. In the trial the main model opened 22 lines of a packet, and the acceptance item "main model never reads raw corpus" of HI85RPPQ was ticked all the same.

## Design
Move the rules that hold for every run into `forge-router`; keep in the agent only what is specific to it. Let the guard hook refuse reading of `packets/` and `sources/` text outside the workers if the hook input identifies the agent.

## Acceptance
- [ ] Router text alone carries every rule
- [ ] No rule is stated twice
- [ ] Reading a packet from the main conversation is refused or recorded

## Approval log

- 2026-12-23T11:49:48+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
