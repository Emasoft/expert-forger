---
trdd-id: QA004ZY6
title: Refuse to record a skip in a workspace that does not exist
column: complete
status: archived
created: 2026-12-23T12:30:54+0100
updated: 2026-12-24T16:43:36+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:54+0100
priority: 3
implementation-commits: [7b26d33]
---

# Refuse to record a skip in a workspace that does not exist

## Problem
Severity low. Finding L4 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:376: `skip` in a non-existent `-w` dir creates it, exit 0 (no brief check, no .gitignore).

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T16:02:31+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T16:02:41+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T16:43:36+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

2026-12-24: done with TRDD-PK1A0GB3. skip asks for an existing workspace first and creates none; test_a_skipped_source_can_be_added_later covers it. No document describes this, so none was changed.
