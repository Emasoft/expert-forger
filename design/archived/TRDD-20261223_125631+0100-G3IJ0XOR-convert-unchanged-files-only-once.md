---
trdd-id: G3IJ0XOR
title: Convert unchanged files only once
column: complete
status: archived
created: 2026-12-23T12:56:31+0100
updated: 2026-12-26T04:04:59+0100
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
implementation-commits: [e461b24]
---

# Convert unchanged files only once

## Problem
Every `ingest` converts all sources again, OCR included. OCR runs page by page without progress or page limit, and one page that times out fails the whole PDF.

## Design
Cache the converted text by file hash and converter version. Run OCR pages in parallel within a limit, report progress, and record a failed page as a gap.

## Acceptance
- [x] A second ingest without changes converts nothing
- [x] A page that fails leaves the other pages readable

## Approval log

- 2026-12-23T12:56:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:35:24+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:35:30+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:04:59+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Converted text is kept in sources/.converted, keyed by file, convert.py, tools and language; results with a passing problem are not kept. OCR reads up to 4 pages at once, ramping from 1, and reports progress on stderr. A failed page already left the others readable. test_read.ConvertedOnce and OcrPace failed before and pass.
It left open: Two existing tests now FAIL or flake: AddAgain.test_a_copy_that_fails_leaves_the_old_one (sees .converted) and Formats.test_a_scan_is_read_in_as_many_runs_as_it_takes (call order inside a parallel round varies). Changes in docs. A removed source's converted text stays until the next ingest (sources.py).
Correction: the old tests named above were corrected in e461b24; all tests pass. Converted text of a removed source is deleted with it since 2e7fce2.
