---
trdd-id: D0WFA2RN
title: Read the document formats that users will bring
column: todo
status: tasked
created: 2026-12-23T12:56:34+0100
updated: 2026-12-24T15:19:08+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:34+0100
priority: 2
---

# Read the document formats that users will bring

## Problem
Not read: xlsx, doc, ppt, mobi, azw3, AsciiDoc structure, org structure, TeX sections. Licence files are digested as knowledge. A long table that is split loses its header row. Hyphenated words at a line end are joined wrongly (`well-` + `known` gives `wellknown`).
From TRDD-BEEO804N: reStructuredText in files named .txt or without ending (an old README) is still read as plain text; a title above ~~~~ opens a code block there, for ingest and for the gate. .rst and .rst.txt are done.

## Design
Add xlsx with the standard library. Use `textutil` or LibreOffice for old Office files and Calibre for mobi and azw3 when present. Read the headings of the three text formats. Leave licence files out. Repeat table headers. Keep the hyphen when the joined word does not occur elsewhere in the document.

## Acceptance
- [ ] Each format has a fixture or a clear gap message that names the missing tool
- [ ] Licence files give no chunks
- [ ] Split tables repeat their header

## Approval log

- 2026-12-23T12:56:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
