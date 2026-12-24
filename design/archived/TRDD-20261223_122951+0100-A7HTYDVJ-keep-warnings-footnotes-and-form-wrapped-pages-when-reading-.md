---
trdd-id: A7HTYDVJ
title: Keep warnings, footnotes and form-wrapped pages when reading HTML
column: complete
status: archived
created: 2026-12-23T12:29:51+0100
updated: 2026-12-24T17:31:10+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:51+0100
priority: 1
implementation-commits: [ea6cfff, 901b0c4]
---

# Keep warnings, footnotes and form-wrapped pages when reading HTML

## Problem
Severity high. Finding H14 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:31,84-94,141 - HTML/epub content dropped
- page wrapped in `<form>` (ASP.NET) with >200 chars outside: 4337 chars in, 332 out, main text gone.
- unclosed `<nav>` after >200 chars: rest of page gone.
- `<aside class="admonition warning">NEVER run this on production.</aside>` -> removed.
- epub `<aside epub:type="footnote">` -> removed.
No note in any case.

## Design
do not DROP form/aside (or only nav-like ones); compare output with scripts-only text ratio instead of the 200-char rule.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:51+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T17:00:49+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T17:00:52+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T17:31:10+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

ea6cfff: all four cases of the card keep their text. An aside goes only when its class, id or role says sidebar, navigation, menu or the like. Tags that are never closed are found by their stack instead of the 200-character rule. Compared with the old reader on 6093 pages (Homebrew manuals, study repositories, 47 epubs): 22006 words won, 1034 lost, which are menu choices and note numbers glued to words.
All five tests fail on the old code. No document describes these details, so none was changed. Choices of a select are dropped on purpose.
901b0c4, after the review, with corrections. The numbers above are wrong in two ways: list numbers written by the reader counted as won words, and among the lost ones were also Mrs, 1st and powers. Counted again without list numbers on 3044 pages, manuals and study repositories but no epubs, whose samples were deleted: 3810 words won, part of them descriptions of pictures, 906 lost, nearly all choices of menus, the rest numbers that were glued to a word. An open sidebar no longer hides a page, and boxes called sidebar stay in books. On web pages an aside of that name is still left out without a note.
2026-12-24, last check: 28000 random pages of shuffled and unclosed tags. No crash, no word lost, doubled or out of order; 5 of 20000 leave a code mark open, each with three nested code tags that are never closed.
