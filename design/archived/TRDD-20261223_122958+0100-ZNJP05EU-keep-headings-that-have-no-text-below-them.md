---
trdd-id: ZNJP05EU
title: Keep headings that have no text below them
column: complete
status: archived
created: 2026-12-23T12:29:58+0100
updated: 2026-12-24T18:54:37+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:58+0100
priority: 2
implementation-commits: [a4085bf]
---

# Keep headings that have no text below them

## Problem
Severity medium. Finding M2 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:95-102,194-195 - heading-only content vanishes, file reported "read"
"# Changelog\n\n## 17.0\n\n### Removed old_snapshot_threshold\n" -> `files read 1/1; chunks 0`, status read, notes []. Same for a file holding just "# Ch1 book text here.". Trailing headings lost likewise.

## Design
emit remaining headings as a chunk; flag 0-chunk files.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:58+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T17:52:03+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T17:52:24+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T18:54:37+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

a4085bf: headings at the end stay with the text before them, a file of headings only is a chunk, and a file without any chunk is reported as empty.
Closed after the review of a4085bf. The reproduction and trailing headings were run again on 2026-12-24: nothing is lost.
