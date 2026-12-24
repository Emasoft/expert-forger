---
trdd-id: 5GPP4NDB
title: Do not lose a fully scanned book when a few pages time out
column: todo
status: tasked
created: 2026-12-24T14:33:14+0100
updated: 2026-12-24T14:33:14+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T14:33:14+0100
---

# Do not lose a fully scanned book when a few pages time out

## Problem
Left open by TRDD-ZDL2LA3Q. OCR stops after three pages in a row that fail. In a book with a text layer that costs a few blank pages. In a scan without text the whole book counts as unreadable, and on a busy machine three slow pages are likely: one page of Planck took 90 of the 120 seconds allowed. What was read before is thrown away too, since ingest keeps no page, so a second run starts from the first page.

## Design
Keep each page that OCR has read in the workspace, by hash of the file, page and language, so that a second ingest goes on where the first stopped. Allow more time per page, and try a page that ran out of time once more at the end. Say how many pages are read and how many wait, and keep the text of a book of which only a part is read.

## Acceptance
- [ ] A scan of which three pages in a row time out keeps the pages that were read, and says which are missing
- [ ] A second ingest reads only the missing pages
- [ ] A regression test fails without the fix and passes with it

## Approval log

- 2026-12-24T14:33:14+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
