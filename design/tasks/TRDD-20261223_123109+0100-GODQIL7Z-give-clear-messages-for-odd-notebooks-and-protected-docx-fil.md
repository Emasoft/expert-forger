---
trdd-id: GODQIL7Z
title: Give clear messages for odd notebooks and protected docx files
column: todo
status: tasked
created: 2026-12-23T12:31:09+0100
updated: 2026-12-23T12:31:09+0100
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
---

# Give clear messages for odd notebooks and protected docx files

## Problem
Severity low. Finding L8 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ipynb that is a list -> "AttributeError: 'list' object has no attribute 'get'"; nbformat 3 (worksheets) -> empty. Password-protected .docx -> "damaged archive: File is not a zip file".

## Design
See the problem.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:09+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
