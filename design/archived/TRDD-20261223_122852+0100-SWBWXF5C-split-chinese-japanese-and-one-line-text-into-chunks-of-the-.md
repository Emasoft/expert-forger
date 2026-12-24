---
trdd-id: SWBWXF5C
title: Split Chinese, Japanese and one-line text into chunks of the set size
column: complete
status: archived
created: 2026-12-23T12:28:52+0100
updated: 2026-12-24T14:58:56+0100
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
implementation-commits: [8382a5d]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:28:52+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T14:33:17+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T14:58:56+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Result

2026-12-24: every text is cut at lines, sentences, words, and between characters only at last. The reproduction gives 26 chunks of at most 794 tokens (before: 1 of 20001); one long line behind short ones 32 of at most 800; one word of 40000 characters 13; text with spaces 32 instead of 50.
Found on the way and fixed: a page on one line behind a heading mark was dropped without a word (100002 characters in, 0 out); lists of headings had no bound (20725 tokens in one chunk) or were dropped; pieces of code went over the limit by their marks.
Checked on 7077 study documents, old against new: same text in all, 680 with other borders, 34248 of 37433 chunks unchanged, largest chunk 826 instead of 13290 (headings that wait for their text come on top of the limit). Six new tests fail on the old code; 19 broken variants of the new code are caught.
Left: digestion judges such text by words (TRDD-F6G3AALD) and does not see copies (TRDD-CLAOH9Z3); README says so. A rest of headings without text at the end of a document, below half the limit, is dropped as before. No worker has read a Chinese packet yet.
