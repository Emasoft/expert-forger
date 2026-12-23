---
trdd-id: 0B525L5L
title: Tell the user what ingestion guessed and never delete unconfirmed PDF lines
column: complete
status: archived
created: 2026-12-23T03:07:51+0100
updated: 2026-12-23T03:13:13+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T03:07:51+0100
implementation-commits: [3c6636a]
---

# Tell the user what ingestion guessed and never delete unconfirmed PDF lines

## Problem
Follow-up of TRDD-INR8GK5R (its test was repaired in b17dea5, after the commit it lists; its commit text says all removed lines were titles, but only 140 of 187 were read, and one of them, 'error', was a table heading).
- Notes on files that were read (guessed headings, removed lines) stay in a JSONL file that no output, skill or audit shows.
- Without bookmarks a line on 5 of 13 nearby pages is deleted, so repeated table cells are lost.
- With bookmarks any fragment of a title counts, such as 'error' in 'PostgreSQL error codes'.
- Messages tell the user to run a bare expert-forge, which is not on PATH.

## Acceptance
- [x] Notes of read files appear in the ingest output and in AUDIT.md, by test
- [x] Without bookmarks only page numbers and lines on a third of all pages are removed, by test
- [x] A header must be a whole title, or its start or end of at least two words, by test
- [x] All distinct lines removed from the PostgreSQL manual were read
- [x] Error and NEXT lines name a command that runs as printed

## Approval log

- 2026-12-23T03:07:51+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T03:13:13+0100 — COMPLETE by main-agent@expert-forger. criteria met.

## Verification

PostgreSQL 17 manual: 186 distinct lines removed (3,060 in all); every one was read and is a title or the name of the document.
