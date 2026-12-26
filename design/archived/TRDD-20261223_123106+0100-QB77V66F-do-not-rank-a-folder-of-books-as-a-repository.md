---
trdd-id: QB77V66F
title: Do not rank a folder of books as a repository
column: complete
status: archived
created: 2026-12-23T12:31:06+0100
updated: 2026-12-26T04:01:18+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:06+0100
priority: 3
implementation-commits: [2e7fce2]
---

# Do not rank a folder of books as a repository

## Problem
Severity low. Finding L7 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:125-135: folder of books is kind "repo" (rank 4) unless --kind.

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:06+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:53:54+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:53:58+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:01:18+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Before: a folder of PDF and EPUB files was kind repo. Now it is book when every text and program file in it is PDF or EPUB. test_fetch.Kinds failed before. forge-source SKILL.md says it.
It left open: A folder of books with a README or notes stays repo; --kind book is needed there.
Repaired after an independent review: Blocker (code repository with one PDF manual ranked as book): reproduced with p1.py case A. guess_kind now also gets `rest`, the count of files the choice of files left behind, and any such file makes the folder a repo. test_fetch.Kinds.test_code_that_was_not_taken_still_makes_it_a_repository failed before ('book' != 'repo' with everything=False) and passes now; it also covers include=['*.pdf']. p1.py case A now says repo. After the fix, test_fetch (27 tests) and test_ingest.Licences, GitHub and AddAgain (23 tests) passed, and validate --strict passed. (shortened)
