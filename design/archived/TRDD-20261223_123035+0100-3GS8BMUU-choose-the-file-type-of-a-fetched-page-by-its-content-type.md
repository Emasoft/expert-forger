---
trdd-id: 3GS8BMUU
title: Choose the file type of a fetched page by its content type
column: complete
status: archived
created: 2026-12-23T12:30:35+0100
updated: 2026-12-24T21:17:50+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:35+0100
priority: 2
implementation-commits: [385306d]
---

# Choose the file type of a fetched page by its content type

## Problem
Severity medium. Finding M13 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:218-222 - URL extension guessing
text/plain at /docs/release-17.2 -> saved with suffix ".2" -> `unreadable no reader for .2 files` (add said success). application/xhtml+xml at /page -> saved .txt, raw markup ingested.

## Design
map xhtml to .html; unknown text/* -> .txt.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:35+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T20:26:13+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T20:26:40+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T21:17:50+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

385306d: the type comes from the server, the end of the address counts only when it names a readable format. The test is in the commit after it.
Closed after the review. To be exact: a type that the plugin knows wins; for others, text/plain among them, a readable end of the address counts, else .txt. 385306d holds no test; it stands in a43dc5a.
