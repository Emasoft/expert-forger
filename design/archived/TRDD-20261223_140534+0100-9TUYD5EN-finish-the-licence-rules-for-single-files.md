---
trdd-id: 9TUYD5EN
title: Finish the licence rules for single files
column: complete
status: archived
created: 2026-12-23T14:05:34+0100
updated: 2026-12-25T09:43:56+0100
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
implementation-commits: [9bb2b30, 96fdfc2, fc450ee, 707f803]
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
- 2026-12-25T09:43:56+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

9bb2b30: a book or office file takes no licence from its folder, a Markdown file with a license line speaks for itself, and code or image files state no licence. The tests for the three cases fail on the code before it (462887d); they were not run on 75a8953 itself.
Other than designed: not three exact names. LICENSE-MIT and LICENSE_NOTICE.md exist in the study corpus, and a name that is overlooked loses a restriction. So a text file such as license-gates.md still counts and makes its folder one of unknown licence.
Fixed beside it: a skill that forbids use by AI was read when its source had no known licence, and --license own did not reach the skills inside a folder. Not covered: licence lines inside code files, such as SPDX tags, and names that end in LICENSE, such as MIT-LICENSE. 9bb2b30 left one test broken by a changed signature; 96fdfc2 repairs it.
The new test file cannot be imported on 75a8953, because it needs a module that came later. A script with the same three cases was run on 75a8953 on 2026-12-25, and all three gave the wrong result there.
fc450ee: ingest judges books and license lines by itself, so a source of an earlier version needs only a new ingest. A folder inside it that has its own LICENSE or SKILL.md is still judged only when the source is added again.
The ending of a file decides what a book is. A project's own manual as .docx, .pptx or .odt may not be quoted either, also not with --license MIT; add it by itself for that. A bought book as .txt, .html or .rtf is not recognised.
707f803: a folder that holds one bought book no longer passes for a source of one file, and SOURCES.md names the exceptions that ingest finds in older sources.
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.
