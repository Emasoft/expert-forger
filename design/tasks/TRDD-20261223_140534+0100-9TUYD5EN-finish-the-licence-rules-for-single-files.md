---
trdd-id: 9TUYD5EN
title: Finish the licence rules for single files
column: todo
status: tasked
created: 2026-12-23T14:05:34+0100
updated: 2026-12-23T14:05:34+0100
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
---

# Finish the licence rules for single files

## Problem
Found in review of 75a8953. (1) A purchased PDF inside an added MIT folder is quotable. (2) The `license:` field of one agent file in a repository is ignored. (3) The search for licence files also reads code files such as `licence.py`.

## Design
Ingest asks per file: bought formats are never quotable through a folder, a field in the file decides for the file. Licence files are LICENSE, LICENCE or COPYING with no suffix, .md, .txt or .rst.

## Acceptance
- [ ] A regression test for each of the three cases fails on 75a8953

## Approval log

- 2026-12-23T14:05:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
