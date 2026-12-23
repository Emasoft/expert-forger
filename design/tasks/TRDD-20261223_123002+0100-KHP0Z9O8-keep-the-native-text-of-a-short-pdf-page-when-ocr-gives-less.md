---
trdd-id: KHP0Z9O8
title: Keep the native text of a short PDF page when OCR gives less
column: todo
status: tasked
created: 2026-12-23T12:30:02+0100
updated: 2026-12-23T12:30:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:02+0100
priority: 2
---

# Keep the native text of a short PDF page when OCR gives less

## Problem
Severity medium. Finding M3 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:384-397 - OCR replaces native text of short pages, even with nothing
2-page PDF, page 2 "Never run VACUUM FULL live." (<40 chars). convert(lang="xxx") page 2 = '' (flag "empty:1 of 2 pages"). ocr off keeps it.

## Design
keep the native text unless OCR returns more.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
