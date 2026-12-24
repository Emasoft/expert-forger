---
trdd-id: VBQ4PUZ3
title: Apply the copy limit to statements of type constant
column: ai_review
status: tasked
created: 2026-12-23T12:33:04+0100
updated: 2026-12-24T21:39:14+0100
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
implementation-commits: [fa094a2, 3e012d2]
---

# Apply the copy limit to statements of type constant

## Problem
Severity medium. Finding F22 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. `type: constant` bypasses the copy limit. digest.py:162
Restricted-wording rule exempts constant (code read; run used an MIT chunk for A3, so the bypass itself is READ-ONLY). check-overlap still catches runs >=20 words; 14-19 pass.

## Design
exempt constant only when short or mostly non-prose.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:04+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T21:20:00+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T21:20:13+0100 — column → ai_review by main-agent@expert-forger.

## Result

fa094a2: a constant with 15 percent small words or more counts as prose and is held to the copy limit. The words are English, so prose in another language passes as before.
