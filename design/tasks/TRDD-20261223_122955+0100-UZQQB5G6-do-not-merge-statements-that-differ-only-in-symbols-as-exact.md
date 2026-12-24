---
trdd-id: UZQQB5G6
title: Do not merge statements that differ only in symbols as exact duplicates
column: ai_review
status: tasked
created: 2026-12-23T12:29:55+0100
updated: 2026-12-24T21:17:58+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:55+0100
priority: 2
implementation-commits: [fcef6cb, ce11ef8]
---

# Do not merge statements that differ only in symbols as exact duplicates

## Problem
Severity medium. Finding M1 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:175-182, core.py:123-126 - "exact" duplicates ignore symbols
"lag > 10 and retries != 0" and "lag < 10 and retries == 0" -> `exact duplicates merged 1`, second dropped. norm equal also: "-1"/"1", "C++"/"C#".
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
dedup key = whitespace-collapsed raw text.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:55+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T20:25:08+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T20:25:30+0100 — column → ai_review by main-agent@expert-forger.

## Result

fcef6cb: sections and statements are told apart by their text with its signs. Two such statements on one section had lost the first in silence. Most ids change, so a run from before must be digested again.
ce11ef8, after the review: a run from before keeps the ids of all that has not changed. On the finished SQLite run 53 of 53 unchanged sections and their 193 statements kept them; the other 22 sections read differently since then for other reasons. The sentence above, that such a run must be digested again, no longer holds.
