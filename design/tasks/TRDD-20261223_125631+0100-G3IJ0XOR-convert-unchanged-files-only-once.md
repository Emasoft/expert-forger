---
trdd-id: G3IJ0XOR
title: Convert unchanged files only once
column: todo
status: tasked
created: 2026-12-23T12:56:31+0100
updated: 2026-12-23T12:56:31+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:31+0100
priority: 2
---

# Convert unchanged files only once

## Problem
Every `ingest` converts all sources again, OCR included. OCR runs page by page without progress or page limit, and one page that times out fails the whole PDF.

## Design
Cache the converted text by file hash and converter version. Run OCR pages in parallel within a limit, report progress, and record a failed page as a gap.

## Acceptance
- [ ] A second ingest without changes converts nothing
- [ ] A page that fails leaves the other pages readable

## Approval log

- 2026-12-23T12:56:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
