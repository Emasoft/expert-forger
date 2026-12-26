---
trdd-id: D0WFA2RN
title: Read the document formats that users will bring
column: complete
status: archived
created: 2026-12-23T12:56:34+0100
updated: 2026-12-26T04:05:12+0100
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
implementation-commits: [e461b24]
---

# Read the document formats that users will bring

## Problem
Not read: xlsx, doc, ppt, mobi, azw3, AsciiDoc structure, org structure, TeX sections. Licence files are digested as knowledge. A long table that is split loses its header row. Hyphenated words at a line end are joined wrongly (`well-` + `known` gives `wellknown`).
From TRDD-BEEO804N: reStructuredText in files named .txt or without ending (an old README) is still read as plain text; a title above ~~~~ opens a code block there, for ingest and for the gate. .rst and .rst.txt are done.

## Design
Add xlsx with the standard library. Use `textutil` or LibreOffice for old Office files and Calibre for mobi and azw3 when present. Read the headings of the three text formats. Leave licence files out. Repeat table headers. Keep the hyphen when the joined word does not occur elsewhere in the document.

## Acceptance
- [x] Each format has a fixture or a clear gap message that names the missing tool
- [x] Licence files give no chunks
- [x] Split tables repeat their header

## Approval log

- 2026-12-23T12:56:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:30:23+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:30:29+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:05:12+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Added: xlsx (stdlib), doc/ppt/xls through LibreOffice (doc also textutil), mobi/azw3 through Calibre with messages naming the tool, AsciiDoc/org/TeX headings and blocks, RST detection in .txt and files without ending, licence files left out, table headers repeated on split, hyphens kept (pdftotext -remove-hyphens none, needed because poppler joined the words itself). test_read.Formats failed before and passes.
It left open: LibreOffice and Calibre are not installed here, so no real .ppt, .xls, .mobi or .azw3 was converted (doc was, with textutil); the xlsx fixture is hand-built. Poppler without -remove-hyphens still joins compounds. test_ingest.Licences.test_a_source_of_an_earlier_version_is_judged_when_it_is_read now FAILS because LICENSE gives no chunk (change in docs).
Repaired after an independent review: Hyphenation. Reproduced: PDF text came out as 'configura-tion', 'adminis-trator', 'appli-cation', 'environ-ment'. join_broken_words now joins by default and keeps the hyphen only if the joined word stands nowhere and the document shows a compound (the hyphenated form elsewhere, or both halves alone). The extended test_a_hyphen_at_a_line_end_stays_in_a_compound failed on the pre-fix state and passes now. Licence names. Reproduced: all six guide names matched TERMS. A licence file name must now consist only of licence words and versions. The summary names up to five of the files left out. (shortened)
Correction: the old tests named above were corrected in e461b24; all tests pass.
