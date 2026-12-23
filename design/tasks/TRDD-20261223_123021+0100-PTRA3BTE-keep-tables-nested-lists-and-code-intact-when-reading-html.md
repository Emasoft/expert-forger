---
trdd-id: PTRA3BTE
title: Keep tables, nested lists and code intact when reading HTML
column: todo
status: tasked
created: 2026-12-23T12:30:21+0100
updated: 2026-12-23T12:30:21+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:21+0100
priority: 2
---

# Keep tables, nested lists and code intact when reading HTML

## Problem
Severity medium. Finding M9 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:29-81 - HTML tables, lists, alt, pre
Table with `<p>` cells -> "|\n\nName\n\n |\n\nDefault\n\n |..." (rows broken, chunkable apart); nested list flattened and numbering lost; img alt dropped; `<pre>` containing ``` yields unbalanced fences.

## Design
inline mode inside cells, indent lists, longer fence for pre.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:21+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
