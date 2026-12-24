---
trdd-id: FVP6KLJF
title: Report a registered source whose files are gone
column: ai_review
status: tasked
created: 2026-12-23T12:30:27+0100
updated: 2026-12-24T20:26:03+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:27+0100
priority: 2
implementation-commits: [7d53efb]
---

# Report a registered source whose files are gone

## Problem
Severity medium. Finding M11 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:154-156 - missing source copy not reported
Delete sources/<sid>, ingest -> `files read 1/1`, no GAP; its knowledge silently gone.

## Design
GAP when a registered source has no files.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T20:25:39+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T20:26:03+0100 — column → ai_review by main-agent@expert-forger.

## Result

7d53efb: a source without files is a GAP line, counts as not read, and is listed in the audit.
