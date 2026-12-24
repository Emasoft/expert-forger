---
trdd-id: YWCIRUX6
title: Report malformed worker lines instead of crashing
column: complete
status: archived
created: 2026-12-23T12:34:00+0100
updated: 2026-12-24T21:38:30+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:34:00+0100
priority: 2
implementation-commits: [976f765]
---

# Report malformed worker lines instead of crashing

## Problem
Severity medium. Finding F27 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Malformed atom lines crash (traceback, exit 1 = "check failed", contract says 2). digest.py:203, 199; core.py:109, 78
`"chunk":["x"]` -> TypeError unhashable; drop with `"atom":["x"]` -> TypeError; `\ud800` in text -> UnicodeEncodeError; non-UTF-8 atoms file -> UnicodeDecodeError. The last and the chunk list also crash `status`.

## Design
type-check chunk/atom as str, reject surrogates, catch decode errors per file.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:34:00+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T21:18:51+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T21:19:08+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T21:38:30+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

976f765: lists for ids, half characters and bytes that are no UTF-8 are refused lines.
Closed after the review, which asked for no change here.
