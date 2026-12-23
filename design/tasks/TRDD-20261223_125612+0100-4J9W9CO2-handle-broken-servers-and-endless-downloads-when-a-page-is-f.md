---
trdd-id: 4J9W9CO2
title: Handle broken servers and endless downloads when a page is fetched
column: todo
status: tasked
created: 2026-12-23T12:56:12+0100
updated: 2026-12-23T12:56:12+0100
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
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:56:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
