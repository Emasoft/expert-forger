---
trdd-id: MZYOFI2O
title: Resolve encoded and relative chapter paths in epub files
column: dev
status: tasked
created: 2026-12-23T12:29:43+0100
updated: 2026-12-24T16:02:46+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:43+0100
priority: 1
---

# Resolve encoded and relative chapter paths in epub files

## Problem
Severity high. Finding H12 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:139-141 - epub chapters silently dropped
Repro: href "ch%C3%A9.xhtml" (file ché.xhtml) -> only the other chapter; href "../Text/a.xhtml" from OEBPS/c.opf -> dropped; spine of only missing item -> ''. No note.

## Design
urllib.parse.unquote + posixpath.normpath; note every unresolved spine item.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:43+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T16:02:46+0100 — column → dev by main-agent@expert-forger.
