---
trdd-id: TSOGSWPC
title: Make the guard tolerate unexpected input types
column: todo
status: tasked
created: 2026-12-23T12:55:27+0100
updated: 2026-12-23T12:55:27+0100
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
---

# Make the guard tolerate unexpected input types

## Problem
Severity low. Finding G-09 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Traceback on wrong types
guard_exec.py:120-126. `command` null/int/list or `cwd` int/list: exit 1 with TypeError and no deny (READ-ONLY: the platform treats that exit as non-blocking, so the call runs). Empty/invalid JSON, list, null, missing keys: exit 0, allowed. Real harness input should not have these types.

## Design
check `isinstance(command, str)` and `isinstance(cwd, str)`.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
