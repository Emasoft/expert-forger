---
trdd-id: N7YDHNPX
title: Question a digest that finds nothing in a full packet
column: complete
status: archived
created: 2026-12-23T12:33:22+0100
updated: 2026-12-24T21:38:57+0100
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
implementation-commits: [84e8d38]
---

# Question a digest that finds nothing in a full packet

## Problem
Severity medium. Finding F24 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. All-`none` digest passes. digest.py:206
`{"chunk":C,"none":"x"}` only -> `atoms 0 ... packets needing work 0`, exit 0.

## Design
fail when a non-trivial packet yields zero atoms, or yield is below a floor.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:33:22+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T21:20:18+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T21:20:31+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T21:38:57+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

84e8d38: a packet of 500 tokens or more with less than one statement for 2000 tokens needs a second reader. That is a floor by judgement: the trial gave 15 to 27.
Closed after the review, which asked for no change here.
