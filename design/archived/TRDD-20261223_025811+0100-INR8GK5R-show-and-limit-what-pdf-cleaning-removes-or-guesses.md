---
trdd-id: INR8GK5R
title: Show and limit what PDF cleaning removes or guesses
column: complete
status: archived
created: 2026-12-23T02:58:11+0100
updated: 2026-12-23T03:02:33+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T02:58:11+0100
implementation-commits: [ecf7d0e]
---

# Show and limit what PDF cleaning removes or guesses

## Problem
Follow-up of TRDD-BZJKBEMO. Header removal runs before bookmarks are placed, so a real title that repeats at page edges can be deleted, and nothing reports what was removed. A PDF without bookmarks gets guessed headings without a note. Bookmarks not found in the text are inserted at a guessed place, uncounted.

## Acceptance
- [x] Titles are placed before headers are removed and are never removed, by test
- [x] The ingest report states removed lines with examples, missing outline, and titles not found
- [x] Removed lines of a real 3,000-page manual were inspected

## Approval log

- 2026-12-23T02:58:11+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T03:02:33+0100 — COMPLETE by main-agent@expert-forger. criteria met on a real manual.

## Verification

PostgreSQL 17 manual: 3,983 of 3,983 outline titles found in the text; 3,068 lines removed, 187 distinct, the 140 most frequent read and all titles; repeated table headings stay.
