---
trdd-id: IOC0GC4N
title: Recognise a bought book by more than the ending of its file
column: complete
status: archived
created: 2026-12-25T10:24:12+0100
updated: 2026-12-26T04:09:57+0100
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
implementation-commits: [2e7fce2, 3c6ad36]
---

# Recognise a bought book by more than the ending of its file

## Problem
Severity medium. Left open by TRDD-9TUYD5EN. What counts as a book is decided by the ending of the file. A bought book as .txt, .html or .rtf in a folder with an open licence may be quoted, and a project's own manual as .docx, .pptx or .odt may not.

## Design
Look for signs in the text: an ISBN, 'All rights reserved', a copyright line of a publisher near the start. A file with such signs takes no licence from its folder. For the user's own manuals the output could name the files that lost the licence of the folder and how to give it back.

## Acceptance
- [x] A text file with an ISBN and 'All rights reserved' in an MIT folder is not quotable
- [x] The figures for false alarms on the study corpus stand on this card
- [x] The output says how to allow quoting for a manual of one's own

## Approval log

- 2026-12-25T10:24:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:41:36+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:41:43+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:09:57+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Before: a .txt with an ISBN in an MIT folder was quotable. Now a text with a valid ISBN, 'All rights reserved' with no grant beside it, or a publisher's copyright line in its first 10,000 characters takes no folder licence, and add says to use --license own for a text of one's own. test_fetch.BoughtBooks failed before. Study corpus: 1 of 7248 text files flagged (SkillForge-AI app/templates/base.html, a footer with 'All rights reserved').
It left open: The false-alarm figure still has to be written on the card. Misses were not measured. A book with none of these signs near its start still takes the folder licence.
Repaired after an independent review: Openly licensed files lost their folder's licence: reproduced with p1.py cases B, B2 and B3. A named MIT, ISC, BSD or Mozilla licence now counts as a grant, a grant also excuses the publisher line, and a licence file is never taken for a book. An ISBN is still not excused. test_a_text_with_the_signs_of_a_book_takes_no_licence_from_its_folder failed before (LICENSE.md, README.md, footer.md and header.md were flagged) and passes now; a new fixture with a publisher line, MIT License and an ISBN stays flagged. p1.py B, B2 and B3 now give parts None. (shortened)
Another reader ran the check on the study corpus: 0 of 7,076 text files are taken for a book. How many books are missed was not measured. Found then and fixed in 3c6ad36: the pattern for the number took seconds on a file of 1 KB.
