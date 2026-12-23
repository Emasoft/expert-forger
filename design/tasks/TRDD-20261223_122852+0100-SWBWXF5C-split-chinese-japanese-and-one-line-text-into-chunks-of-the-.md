---
trdd-id: SWBWXF5C
title: Split Chinese, Japanese and one-line text into chunks of the set size
column: todo
status: tasked
created: 2026-12-23T12:28:52+0100
updated: 2026-12-23T12:28:52+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:28:52+0100
priority: 1
---

# Split Chinese, Japanese and one-line text into chunks of the set size

## Problem
Severity high. Finding H7 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:71-73 - CJK text is never split
Repro: F chunk("数据库需要定期清理。"*3000, 800) -> one chunk, 20001 tokens. Same class: text with >3 newlines and one long line: "a\nb\nc\nd\n"+"word "*20000 -> chunks [2, 25000] tokens.
Why: sentence split needs whitespace after 。; line mode never subdivides a long line.
Consequence: oversized packets for digest workers.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
split recursively (lines, sentences incl. `。！？` without space, words, characters).

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:28:52+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
