---
trdd-id: VBQ4PUZ3
title: Apply the copy limit to statements of type constant
column: complete
status: archived
created: 2026-12-23T12:33:04+0100
updated: 2026-12-24T22:25:36+0100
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
implementation-commits: [fa094a2, 3e012d2, d805a6f]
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
- 2026-12-24T22:25:36+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

fa094a2: a constant with 15 percent small words or more counts as prose and is held to the copy limit. The words are English, so prose in another language passes as before.
d805a6f changed the rule: a text is prose with 15 percent English small words, or when 70 percent of its words are letters only and not all capitals, in any language. Tried on the 19 constants of the finished run: 18 are sentences and count as prose, the bare command does not. A list of 14 or more plain lower-case names would count as prose too.
Closed after the review, whose points on this card are answered above.
