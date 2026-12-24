---
trdd-id: HREVJ5F2
title: Do not take the text behind an unclosed heading into the title
column: complete
status: archived
created: 2026-12-24T19:08:11+0100
updated: 2026-12-24T20:03:43+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T19:08:11+0100
implementation-commits: [fb0d0a5]
---

# Do not take the text behind an unclosed heading into the title

## Problem
Found by the review of 9c923c6, which made a title one line. A page with <h2>Open<div>one</div><div>two</div> gives the title 'Open one two': the text behind a heading that is never closed becomes part of it until the next paragraph, list or table.

## Design
Tell from the page whether a heading is closed before the next one begins. Only then does what stands in it belong to the title.

## Acceptance
- [x] The text behind an unclosed heading stands below it
- [x] The study pages read as before, or better
- [x] A regression test fails without the fix and passes with it

## Approval log

- 2026-12-24T19:08:11+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T19:47:14+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T19:47:32+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T20:03:43+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

fb0d0a5: a heading that is not closed before the next one ends before the block behind it. A paragraph inside a closed heading belongs to the title. None of 3044 study pages reads differently, so none of them has such a heading; the evidence is the test.
Closed after the review, which asked for no change here.
