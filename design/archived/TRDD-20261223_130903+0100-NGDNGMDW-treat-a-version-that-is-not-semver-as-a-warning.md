---
trdd-id: NGDNGMDW
title: Treat a version that is not semver as a warning
column: complete
status: archived
created: 2026-12-23T13:09:03+0100
updated: 2026-12-26T04:09:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:09:03+0100
priority: 3
implementation-commits: [8317630]
---

# Treat a version that is not semver as a warning

## Problem
Severity low. Finding L8 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

plugin-validator semver rule
- plugin-validator.md:67 `version` must be X.Y.Z. manifest-reference.md (bundled) says recommended, not checked.

## Design
warn only.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:09:03+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:51:24+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:51:29+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:09:02+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): plugin-validator demanded `version` as X.Y.Z. It now calls that recommended and unchecked by Claude Code, warn only. test_guides_b.PluginValidator failed before and passes now.
