---
trdd-id: PTRA3BTE
title: Keep tables, nested lists and code intact when reading HTML
column: complete
status: archived
created: 2026-12-23T12:30:21+0100
updated: 2026-12-24T17:31:15+0100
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
implementation-commits: [ea6cfff, 901b0c4]
---

# Keep tables, nested lists and code intact when reading HTML

## Problem
Severity medium. Finding M9 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:29-81 - HTML tables, lists, alt, pre
Table with `<p>` cells -> "|\n\nName\n\n |\n\nDefault\n\n |..." (rows broken, chunkable apart); nested list flattened and numbering lost; img alt dropped; `<pre>` containing ``` yields unbalanced fences.

## Design
inline mode inside cells, indent lists, longer fence for pre.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:21+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T17:00:57+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T17:01:01+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T17:31:15+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

ea6cfff: done with TRDD-A7HTYDVJ. Cells are one line, | in them is escaped, layout tables are read as their parts, lists keep numbers and depth, code gets a fence longer than any inside, and its language. Descriptions of pictures from three words on are kept.
901b0c4, after the review: code with each line in a tag of its own keeps its lines.
