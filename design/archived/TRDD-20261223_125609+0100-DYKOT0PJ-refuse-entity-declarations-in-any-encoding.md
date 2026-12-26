---
trdd-id: DYKOT0PJ
title: Refuse entity declarations in any encoding
column: complete
status: archived
created: 2026-12-23T12:56:09+0100
updated: 2026-12-26T04:04:17+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:09+0100
priority: 3
implementation-commits: [e461b24]
---

# Refuse entity declarations in any encoding

## Problem
Severity low. Finding C-03 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. `<!ENTITY` byte check misses UTF-16
convert.py:110. UTF-16 XML with `<!ENTITY a "LOL">` was parsed (`LOL`). Expat 2.7.4 still refused a billion-laughs file (amplification limit), so no working attack here; an older system expat would be exposed.

## Design
use an expat `EntityDeclHandler` that raises.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:56:09+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:32:33+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:32:37+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:04:17+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Seen: UTF-16 XML with an entity declaration was accepted, and a comment naming <!ENTITY was refused. An expat EntityDeclHandler replaces the byte search. test_read.Entities failed before and passes.
