---
trdd-id: XQP8UEZ9
title: Check the platform facts against the current documentation
column: todo
status: tasked
created: 2026-12-23T13:09:20+0100
updated: 2026-12-23T13:09:20+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:09:20+0100
priority: 2
---

# Check the platform facts against the current documentation

## Problem
`validate.py` and the bundled skills hold facts about Claude Code that were read once, in December 2026. Nothing notices when they become outdated, and a forged plugin inherits the error.

## Design
Give each fact its documentation page and date. A maintenance command compares the lists of fields, events, tools and colors with the current pages and reports differences. The validator warns when its facts are older than a set age.

## Acceptance
- [ ] The command reports a planted difference
- [ ] The validator prints the age of its facts

## Approval log

- 2026-12-23T13:09:20+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
