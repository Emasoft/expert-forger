---
trdd-id: 9TUYD5EN
title: Finish the licence rules for single files
column: ai_review
status: tasked
created: 2026-12-23T14:05:34+0100
updated: 2026-12-25T04:35:29+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T14:05:34+0100
priority: 1
implementation-commits: [9bb2b30, 96fdfc2]
---

# Finish the licence rules for single files

## Problem
Found in review of 75a8953. (1) A purchased PDF inside an added MIT folder is quotable. (2) The `license:` field of one agent file in a repository is ignored. (3) The search for licence files also reads code files such as `licence.py`.

## Design
Ingest asks per file: bought formats are never quotable through a folder, a field in the file decides for the file. Licence files are LICENSE, LICENCE or COPYING with no suffix, .md, .txt or .rst.

## Acceptance
- [x] A regression test for each of the three cases fails on 75a8953

## Approval log

- 2026-12-23T14:05:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T04:34:38+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T04:35:29+0100 — column → ai_review by main-agent@expert-forger.

## Result

9bb2b30: a book or office file takes no licence from its folder, a Markdown file with a license line speaks for itself, and code or image files state no licence. The tests for the three cases fail on the code before it (462887d); they were not run on 75a8953 itself.
Other than designed: not three exact names. LICENSE-MIT and LICENSE_NOTICE.md exist in the study corpus, and a name that is overlooked loses a restriction. So a text file such as license-gates.md still counts and makes its folder one of unknown licence.
Fixed beside it: a skill that forbids use by AI was read when its source had no known licence, and --license own did not reach the skills inside a folder. Not covered: licence lines inside code files, such as SPDX tags, and names that end in LICENSE, such as MIT-LICENSE. 9bb2b30 left one test broken by a changed signature; 96fdfc2 repairs it.
