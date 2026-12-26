---
trdd-id: TSOGSWPC
title: Make the guard tolerate unexpected input types
column: complete
status: archived
created: 2026-12-23T12:55:27+0100
updated: 2026-12-26T04:03:04+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:27+0100
priority: 3
implementation-commits: [1ad5b99, 79df3ff]
---

# Make the guard tolerate unexpected input types

## Problem
Severity low. Finding G-09 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Traceback on wrong types
guard_exec.py:120-126. `command` null/int/list or `cwd` int/list: exit 1 with TypeError and no deny (READ-ONLY: the platform treats that exit as non-blocking, so the call runs). Empty/invalid JSON, list, null, missing keys: exit 0, allowed. Real harness input should not have these types.

## Design
check `isinstance(command, str)` and `isinstance(cwd, str)`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:56:43+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:56:48+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:03:04+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced for a wrong type of cwd: TypeError and no refusal (3 errors in OddInput). Wrong types of command were already quiet on the current code. A wrong cwd now falls back to the real one, and the command is still checked. An error inside the guard falls back to a search for corpus paths, and otherwise lets the user go on.
