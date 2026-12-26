---
trdd-id: GODQIL7Z
title: Give clear messages for odd notebooks and protected docx files
column: complete
status: archived
created: 2026-12-23T12:31:09+0100
updated: 2026-12-26T04:01:24+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:09+0100
priority: 3
implementation-commits: [e461b24]
---

# Give clear messages for odd notebooks and protected docx files

## Problem
Severity low. Finding L8 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ipynb that is a list -> "AttributeError: 'list' object has no attribute 'get'"; nbformat 3 (worksheets) -> empty. Password-protected .docx -> "damaged archive: File is not a zip file".

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:09+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:36:51+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:36:56+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:01:24+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Seen: a list notebook raised AttributeError, and an encrypted-style .docx said 'File is not a zip file'. Notebooks of format 3 or odd shape, and OLE files, now get their own message. test_read.OddFiles failed before and passes.
It left open: Tried with the file header only, not with a really encrypted file.
Repaired after an independent review: Raw exceptions reproduced (AttributeError and TypeError). metadata or kernelspec of an odd shape now falls back to python, and a cell source that is no text gives 'damaged notebook: the source of a cell is no text'. The extended odd-notebook test and the new test_a_notebook_without_a_usable_language_is_read errored on the pre-fix state and pass now. Refuted the sub-claim that one such file stops the whole run: on the pre-fix state, ingest of the bad notebook plus a good file reported 'GAP ... a.ipynb: unreadable AttributeError' and made 1 chunk.
