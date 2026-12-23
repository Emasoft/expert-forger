---
trdd-id: NGDNGMDW
title: Treat a version that is not semver as a warning
column: todo
status: tasked
created: 2026-12-23T13:09:03+0100
updated: 2026-12-23T13:09:03+0100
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
---

# Treat a version that is not semver as a warning

## Problem
Severity low. Finding L8 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

plugin-validator semver rule
- plugin-validator.md:67 `version` must be X.Y.Z. manifest-reference.md (bundled) says recommended, not checked.

## Design
warn only.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:09:03+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
