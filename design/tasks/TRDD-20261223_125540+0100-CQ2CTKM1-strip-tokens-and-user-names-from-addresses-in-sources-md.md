---
trdd-id: CQ2CTKM1
title: Strip tokens and user names from addresses in SOURCES.md
column: todo
status: tasked
created: 2026-12-23T12:55:40+0100
updated: 2026-12-23T12:55:40+0100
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
---

# Strip tokens and user names from addresses in SOURCES.md

## Problem
Severity low. Finding S-04 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. URL query tokens are published in SOURCES.md
draft.py:206. An `origin` of `https://docs.example.org/p?access_token=Zk9...&user=bob` is written whole into the shipped SOURCES.md (row set directly in sources.jsonl; `add` stores the URL as given).

## Design
strip userinfo and query (or known token parameters) before writing.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:40+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
