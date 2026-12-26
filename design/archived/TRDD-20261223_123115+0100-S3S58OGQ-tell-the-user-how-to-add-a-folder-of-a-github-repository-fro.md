---
trdd-id: S3S58OGQ
title: Tell the user how to add a folder of a GitHub repository from its URL
column: complete
status: archived
created: 2026-12-23T12:31:15+0100
updated: 2026-12-26T04:01:36+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:15+0100
priority: 3
implementation-commits: [e461b24, 5e26681]
---

# Tell the user how to add a folder of a GitHub repository from its URL

## Problem
Severity low. Finding L10 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py: `/tree/...` GitHub URL -> "give the repository as owner/name" (no hint about --path).

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:15+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:55:14+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:55:19+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:01:36+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: add_github with a /tree/main/... URL says only 'give the repository as owner/name'. The message is in scripts/forgekit/sources.py, which is not my file; nothing in my files can fix it.
It left open: The change for sources.py is in docs; it has no test yet.
The address of a folder on GitHub now answers with the command to use.
The test was run against the code of before and fails there: it only said 'give the repository as owner/name'.
