---
trdd-id: 5CWSRZXV
title: Survive a bad character in one file during ingest
column: dev
status: tasked
created: 2026-12-23T12:29:16+0100
updated: 2026-12-24T15:19:11+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:16+0100
priority: 1
---

# Survive a bad character in one file during ingest

## Problem
Severity high. Finding H8 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:196, core.py:73-81 - one bad notebook crashes the whole ingest
Repro: .ipynb markdown cell containing `\ud800`; CLI ingest -> traceback `UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800'`, exit 1 (means "check failed"); no chunks written; no file name.

## Design
sanitise text after convert (`encode("utf-8","replace")`).

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T15:19:11+0100 — column → dev by main-agent@expert-forger.
