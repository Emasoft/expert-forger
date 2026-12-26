---
trdd-id: IG9350Z6
title: Run one complete live exam of a plugin that was not forged here
column: todo
status: tasked
created: 2026-12-24T10:36:04+0100
updated: 2026-12-26T22:23:46+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: spike
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T10:36:04+0100
unblock-when: []
pre-block-column: todo
review-after: 
blocked-by: []
---

# Run one complete live exam of a plugin that was not forged here

## Problem
TRDD-RCZG2VPV made `init --examine` possible. A live session ran only its checks. Hand-out, grading, scoring and audit of such an exam ran in tests with stand-in answers, never with real agents.

## Design
Take one plugin from elsewhere, map with 25 or more core questions, official key pages that its SOURCES.md does not name, field exam by the plugin's own agents, audit. The one measured exam cost about 0.7 million tokens: ask the user before the start.

## Acceptance
- [ ] The user has agreed to the cost
- [ ] One exam from outside runs from init to AUDIT.md, and the examined plugin is unchanged
- [ ] What went wrong on the way is fixed or on a card

## Approval log

- 2026-12-24T10:36:04+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T19:03:51+0100 — column → blocked by main-agent@expert-forger. offered to the user on 2026-12-26 with its token cost and not chosen
- 2026-12-26T22:23:46+0100 — column → todo by main-agent@expert-forger. the goal of the user names all cards

## Notes

USER, 2026-12-26: this exam (about 0.7M tokens) was offered in the same dialog as the guard try and not chosen. It waits.
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models." The main agent takes this as the yes to this card, within the size it was offered at.
