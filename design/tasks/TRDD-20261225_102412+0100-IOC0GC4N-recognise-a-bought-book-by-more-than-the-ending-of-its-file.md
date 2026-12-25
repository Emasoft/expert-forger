---
trdd-id: IOC0GC4N
title: Recognise a bought book by more than the ending of its file
column: todo
status: tasked
created: 2026-12-25T10:24:12+0100
updated: 2026-12-25T10:24:12+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-25T10:24:12+0100
---

# Recognise a bought book by more than the ending of its file

## Problem
Severity medium. Left open by TRDD-9TUYD5EN. What counts as a book is decided by the ending of the file. A bought book as .txt, .html or .rtf in a folder with an open licence may be quoted, and a project's own manual as .docx, .pptx or .odt may not.

## Design
Look for signs in the text: an ISBN, 'All rights reserved', a copyright line of a publisher near the start. A file with such signs takes no licence from its folder. For the user's own manuals the output could name the files that lost the licence of the folder and how to give it back.

## Acceptance
- [ ] A text file with an ISBN and 'All rights reserved' in an MIT folder is not quotable
- [ ] The figures for false alarms on the study corpus stand on this card
- [ ] The output says how to allow quoting for a manual of one's own

## Approval log

- 2026-12-25T10:24:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
