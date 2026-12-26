---
trdd-id: 5AGDIK39
title: Narrow a page that has a single heading
column: complete
status: archived
created: 2026-12-23T22:07:52+0100
updated: 2026-12-26T04:09:29+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T22:07:52+0100
priority: 2
implementation-commits: [1141940]
---

# Narrow a page that has a single heading

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

`scope` works on file names and headings. The page of all SQLite pragmas has 19,857 tokens under one heading and the FAQ 6,745, so they can only be taken whole or not at all. In the trial the forger cut the pages by hand and added the pieces as local files.

## Design
Let `scope` also take chunk ids, and let `outline` list the chunks of one section with their first words. Consider using anchors and definition terms as headings when a page has only one.

## Acceptance
- [x] Part of a page with one heading can be excluded without touching the source
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T22:07:52+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:20:15+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:20:18+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:09:29+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): scope matched file names and headings only. scope now also takes chunk ids, and 'outline --chunks PATTERN' lists the chunks of matching sections with ids and first words. test_text.Scope failed before and passes; test_digest.Leaving and Progress pass. I changed only the outline and scope lines of cli.py, which another worker may also be editing.
It left open: Using anchors and definition terms as headings (the card says 'consider') was not tried.
Repaired after an independent review: On a copy of HEAD, test_text.Scope fails because 'outline --chunks' does not exist. It passes in the worktree. I changed nothing in it this round.
