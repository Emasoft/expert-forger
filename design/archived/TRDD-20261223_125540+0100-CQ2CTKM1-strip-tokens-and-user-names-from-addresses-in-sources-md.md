---
trdd-id: CQ2CTKM1
title: Strip tokens and user names from addresses in SOURCES.md
column: complete
status: archived
created: 2026-12-23T12:55:40+0100
updated: 2026-12-26T04:03:34+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:40+0100
priority: 3
implementation-commits: [1141940, 14671b3]
---

# Strip tokens and user names from addresses in SOURCES.md

## Problem
Severity low. Finding S-04 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. URL query tokens are published in SOURCES.md
draft.py:206. An `origin` of `https://docs.example.org/p?access_token=Zk9...&user=bob` is written whole into the shipped SOURCES.md (row set directly in sources.jsonl; `add` stores the URL as given).

## Design
strip userinfo and query (or known token parameters) before writing.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:40+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:27:53+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:27:59+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:03:34+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: a source address with a password, access_token and user was written whole into SOURCES.md. draft.public() now removes the name and password before the host, and parameters whose names look private, in the query and after '#'. Other parameters such as oldid stay. test_text.Addresses failed on 4 address cases before and passes now; test_output.Assembly passes.
It left open: audit.py still writes the raw address of a skipped source into AUDIT.md (see docs). A secret in the path itself, or under a parameter name the list does not know, stays.
Repaired after an independent review: On a copy of HEAD, test_text.Addresses fails: SOURCES.md shows the user name, password and token of an address as given. The uncommitted change in draft.py removes them, and the test passes in the worktree. I changed nothing in it this round.
A token in the address also stood in the title of a page added without one; fixed in 14671b3.
Correction: AUDIT.md cleans the address too, since 0b5532e.
