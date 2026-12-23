---
trdd-id: HQEAR5EO
title: Stop the version field from serving as evidence for any number
column: todo
status: tasked
created: 2026-12-23T12:31:31+0100
updated: 2026-12-23T12:31:31+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:31+0100
priority: 1
---

# Stop the version field from serving as evidence for any number

## Problem
Severity high. Finding F06 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. `version` field is free text and counts as number evidence in merge. digest.py:220, 404
Atom with `"version":"99 and 500ms and 7777"` -> kept; merged `On version 99 set the timeout to 500ms and the cost limit to 7777. <!-- a:.. -->` -> `check-merge` exit 0.
Consequence: any number can be laundered into a reference.

## Design
validate version format and require it to appear in the chunk or source metadata; exclude it from evidence unless the number is used as a version.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
