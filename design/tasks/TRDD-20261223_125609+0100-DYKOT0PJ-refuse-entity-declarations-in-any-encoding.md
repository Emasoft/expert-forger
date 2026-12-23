---
trdd-id: DYKOT0PJ
title: Refuse entity declarations in any encoding
column: todo
status: tasked
created: 2026-12-23T12:56:09+0100
updated: 2026-12-23T12:56:09+0100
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
---

# Refuse entity declarations in any encoding

## Problem
Severity low. Finding C-03 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. `<!ENTITY` byte check misses UTF-16
convert.py:110. UTF-16 XML with `<!ENTITY a "LOL">` was parsed (`LOL`). Expat 2.7.4 still refused a billion-laughs file (amplification limit), so no working attack here; an older system expat would be exposed.

## Design
use an expat `EntityDeclHandler` that raises.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:56:09+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
