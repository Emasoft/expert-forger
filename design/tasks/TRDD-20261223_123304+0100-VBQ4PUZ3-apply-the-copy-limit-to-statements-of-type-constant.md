---
trdd-id: VBQ4PUZ3
title: Apply the copy limit to statements of type constant
column: todo
status: tasked
created: 2026-12-23T12:33:04+0100
updated: 2026-12-23T12:33:04+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:33:04+0100
priority: 2
---

# Apply the copy limit to statements of type constant

## Problem
Severity medium. Finding F22 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. `type: constant` bypasses the copy limit. digest.py:162
Restricted-wording rule exempts constant (code read; run used an MIT chunk for A3, so the bypass itself is READ-ONLY). check-overlap still catches runs >=20 words; 14-19 pass.

## Design
exempt constant only when short or mostly non-prose.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:04+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
