---
trdd-id: 83YABV86
title: Keep status and checks working after a source is removed
column: complete
status: archived
created: 2026-12-23T12:31:43+0100
updated: 2026-12-23T14:59:43+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:43+0100
priority: 1
implementation-commits: [829ba88]
---

# Keep status and checks working after a source is removed

## Problem
Severity high. Finding F09 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. Crash after `remove` + `ingest`. digest.py:210, 330
`CLI remove <sid>`; `CLI ingest`; `CLI status` -> traceback `KeyError: c73239b1e6`; same for `check-atoms`, `topics`. `check-merge` and `check-plugin` still pass. Running `packets` recovers, but nothing says so.
Consequence: the router entry point (status) tracebacks on a documented flow.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
skip/report packet chunks absent from chunks.jsonl ("run packets"); filter atoms by known chunk in topics.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:43+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:52:05+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T14:59:43+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
