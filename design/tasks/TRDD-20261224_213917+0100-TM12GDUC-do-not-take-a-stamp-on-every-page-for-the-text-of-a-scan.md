---
trdd-id: TM12GDUC
title: Do not take a stamp on every page for the text of a scan
column: todo
status: tasked
created: 2026-12-24T21:39:17+0100
updated: 2026-12-24T21:39:17+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T21:39:17+0100
---

# Do not take a stamp on every page for the text of a scan

## Problem
Known since TRDD-LTZB0FAW. A scanner writes a line such as 'Scanned by some app' into the text layer of every page. With three words or more such a page counts as text: OCR still tries it, because it holds less than 40 characters, but without OCR the file counts as read.

## Design
Take lines that stand on most pages out before a page is judged.

## Acceptance
- [ ] A scan with the same line of three words or more on each page is a gap without OCR, and is read by OCR
- [ ] A regression test fails without the fix and passes with it

## Approval log

- 2026-12-24T21:39:17+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
