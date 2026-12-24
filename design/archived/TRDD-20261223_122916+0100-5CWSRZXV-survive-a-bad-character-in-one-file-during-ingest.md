---
trdd-id: 5CWSRZXV
title: Survive a bad character in one file during ingest
column: complete
status: archived
created: 2026-12-23T12:29:16+0100
updated: 2026-12-24T15:33:03+0100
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
implementation-commits: [b33d9ff]
---

# Survive a bad character in one file during ingest

## Problem
Severity high. Finding H8 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:196, core.py:73-81 - one bad notebook crashes the whole ingest
Repro: .ipynb markdown cell containing `\ud800`; CLI ingest -> traceback `UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800'`, exit 1 (means "check failed"); no chunks written; no file name.

## Design
sanitise text after convert (`encode("utf-8","replace")`).

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T15:19:11+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T15:33:03+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Result

2026-12-24: half a character, as a notebook can hold it, is shown as U+FFFD, and the file gets a note; the ingest goes on. Found on the way: one wrong byte made a whole UTF-8 file cp1252, so that every accent and every Chinese character became garbage while the file counted as read. Such files are read as UTF-8 now when more letters beyond ASCII come out right than wrong, and UTF-16 the same way.
The test holds five files and fails on the old code; 6 broken variants are caught. Left: other encodings (TRDD-2ZC9Y07L), worker lines with half a character (TRDD-YWCIRUX6), and file names that are no UTF-8, which Linux allows and this Mac cannot make for a test.
