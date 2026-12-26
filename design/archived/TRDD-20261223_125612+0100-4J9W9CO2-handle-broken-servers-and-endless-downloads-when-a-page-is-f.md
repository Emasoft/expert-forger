---
trdd-id: 4J9W9CO2
title: Handle broken servers and endless downloads when a page is fetched
column: complete
status: archived
created: 2026-12-23T12:56:12+0100
updated: 2026-12-26T04:04:25+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:12+0100
priority: 3
implementation-commits: [2e7fce2]
---

# Handle broken servers and endless downloads when a page is fetched

## Problem
Severity low. Finding F-01 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Fetch robustness
sources.py:205-227.
- uncaught: `BadStatusLine` (garbage status), `OSError ENAMETOOLONG` (300-char URL suffix), `ValueError` for `http://h:99999/`.
- body of 3 bytes with `Content-Length: 1000` accepted as a source (`OK ... files=1`).
- no total deadline: a 1 B/s-style drip ran to completion (12 s tested); the 60 s is per socket read (READ-ONLY for the unbounded case).
- READ-ONLY: `git clone` `TimeoutExpired` (:347-349) is not caught either; clone size is unbounded.

## Design
catch `http.client.HTTPException` and `ValueError`, check length, add a deadline, truncate the suffix.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:56:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:19:19+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:19:30+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:04:25+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Before: a garbage status line, port 99999 and a git clone timeout ended in tracebacks; a body shorter than Content-Length was accepted; a slow drip ran to its end. Now each ends in a ForgeError with a reason, and a page has 600 s as a whole. test_fetch.BrokenServers: five of its tests failed before the fix. The long URL ending was already solved; its test passed before the change.
It left open: Clone size is still unbounded. A gh call that times out (60 s) is still not caught.
Correction: a gh call that times out is caught since 3c6ad36.
