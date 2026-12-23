---
trdd-id: V9JUBF11
title: Stop one key header in prose from deleting the rest of a book
column: complete
status: archived
created: 2026-12-23T12:27:34+0100
updated: 2026-12-23T13:52:32+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:27:34+0100
priority: 0
implementation-commits: [ae00588]
---

# Stop one key header in prose from deleting the rest of a book

## Problem
Severity critical. Finding C3 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

critical CONFIRMED gate.py:30 - one PEM header in prose deletes the rest of the file
Repro: F gate.clean("PEM files start with [PEM BEGIN header] as the first line.\n\n# Chapter 2\n\n...\n\n# Chapter 3\n\nMore knowledge.") -> `'PEM files start with [REDACTED:private-key]'`, finding `secret redacted: 1 values`.
Consequence: a TLS/SSH/security book loses everything after the first mention.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
require a base64 body after the header and stop at the first non-base64 line instead of `\Z`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:27:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:43:49+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:52:32+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
