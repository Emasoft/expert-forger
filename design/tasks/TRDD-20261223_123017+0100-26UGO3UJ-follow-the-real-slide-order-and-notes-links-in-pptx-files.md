---
trdd-id: 26UGO3UJ
title: Follow the real slide order and notes links in pptx files
column: todo
status: tasked
created: 2026-12-23T12:30:17+0100
updated: 2026-12-23T12:30:17+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:17+0100
priority: 2
---

# Follow the real slide order and notes links in pptx files

## Problem
Severity medium. Finding M8 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:171-181 - pptx notes and order wrong
notesSlide1 belonging to slide 2 (per rels) -> printed as "Notes 1" after slide 1. sldIdLst order slide2,slide1 ignored (file numbers used).

## Design
follow presentation.xml and notes rels.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:17+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
