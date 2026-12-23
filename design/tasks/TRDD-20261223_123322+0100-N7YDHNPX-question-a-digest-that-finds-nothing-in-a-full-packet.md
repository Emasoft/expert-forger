---
trdd-id: N7YDHNPX
title: Question a digest that finds nothing in a full packet
column: todo
status: tasked
created: 2026-12-23T12:33:22+0100
updated: 2026-12-23T12:33:22+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:33:22+0100
priority: 2
---

# Question a digest that finds nothing in a full packet

## Problem
Severity medium. Finding F24 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. All-`none` digest passes. digest.py:206
`{"chunk":C,"none":"x"}` only -> `atoms 0 ... packets needing work 0`, exit 0.

## Design
fail when a non-trivial packet yields zero atoms, or yield is below a floor.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:22+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
