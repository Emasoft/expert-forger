---
trdd-id: 2ZC9Y07L
title: Decode non-Western text files correctly or say that the encoding was guessed
column: ai_review
status: tasked
created: 2026-12-23T12:30:07+0100
updated: 2026-12-24T18:56:23+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:07+0100
priority: 2
implementation-commits: [2d86519]
---

# Decode non-Western text files correctly or say that the encoding was guessed

## Problem
Severity medium. Finding M5 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:439-446 - non-Western encodings become mojibake silently
Shift-JIS txt/html (even with `<meta charset=shift_jis>`) and cp1251 -> cp1252 garbage, flags [].

## Design
honour meta charset; note "decoded as cp1252".

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:07+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T18:55:05+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T18:56:23+0100 — column → ai_review by main-agent@expert-forger.

## Result

2d86519: an encoding that the page, the file or the server names is used. Without one, text in letters that are clearly not Western is a gap that asks for a copy in UTF-8, and a Western guess is noted. Tried with 7077 study documents written in 16 encodings: no Western file was taken for another, 3693 of 3697 others were found, nearly all of them Chinese. Undeclared Polish, Baltic, Turkish or Vietnamese files are read as Western with the note, so some letters are wrong. No encoding is guessed from the letters.
