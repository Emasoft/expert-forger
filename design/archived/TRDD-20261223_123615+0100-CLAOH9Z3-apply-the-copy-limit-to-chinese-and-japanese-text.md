---
trdd-id: CLAOH9Z3
title: Apply the copy limit to Chinese and Japanese text
column: complete
status: archived
created: 2026-12-23T12:36:15+0100
updated: 2026-12-24T22:25:44+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:15+0100
priority: 2
implementation-commits: [d805a6f]
---

# Apply the copy limit to Chinese and Japanese text

## Problem
Severity medium. Finding F40 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Licence limits do nothing for CJK text. core.py:123-126
400 CJK characters copied verbatim from restricted source -> `copied passages: 0`. norm() sees one "word"; COPIED_RUN at atoms same (READ-ONLY).

## Design
tokenise CJK per character, with its own threshold.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:15+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T21:54:50+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T21:55:36+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T22:25:44+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

d805a6f: each character of Chinese, Japanese, Thai, Lao, Burmese and Khmer text is compared for itself, and 1.6 of them count as a word. So 23 characters in a row are a copy in a statement, 32 in the plugin. The audit showed a whole restricted sentence as its first eight words; it shows 13 characters now.
Closed after the review, which found nothing against the copy limit itself.
