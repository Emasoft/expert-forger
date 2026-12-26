---
trdd-id: AG1JTAC6
title: Measure what each converter loses on real files
column: todo
status: tasked
created: 2026-12-26T22:23:32+0100
updated: 2026-12-26T22:23:32+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: audit
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-26T22:23:32+0100
---

# Measure what each converter loses on real files

## Problem
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models."
The converters are covered by unit tests with small files made by the tests. How much of a real file reaches the corpus was measured for a few PDFs only. The README says that of ppt, xls, mobi and azw3 no real file has been tried.

## Design
Real public files for each format that `convert.py` reads, fetched into `_corpus_dev/extract/`, never run. For each file a second program reads the same file, and the words are compared both ways: which words are lost, which are added, how many headings, tables, lists and code blocks come through. Where there is no second program, a document with known content is written in that format. LibreOffice and Calibre are missing on this Mac: they run from a temporary copy and are deleted afterwards. Each loss is looked at in the file. A fault becomes a test that fails first and a fix.

## Acceptance
- [ ] Every ending in READABLE has been read from at least one real or generated file, and the result is in a table: files, words lost, words added, structure
- [ ] Each loss above 1% of the words is explained by its cause or fixed with a test
- [ ] ppt, xls, doc, mobi and azw3 were read from real files, and the README says what was tried
- [ ] The measuring script is kept, so that the table can be made again

## Approval log

- 2026-12-26T22:23:32+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
