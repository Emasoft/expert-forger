---
trdd-id: 8RA9B4H9
title: Compare the shipped references with the merged topics
column: todo
status: tasked
created: 2026-12-23T12:56:23+0100
updated: 2026-12-23T12:56:23+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:23+0100
priority: 1
---

# Compare the shipped references with the merged topics

## Problem
Hand edits in `out/` bypass every evidence check, and `assemble` keeps them.

## Design
`check-plugin` compares each shipped reference with its merged topic without marks. A difference must be moved to the merged file or accepted with a recorded reason.

## Acceptance
- [ ] An edited reference fails check-plugin
- [ ] AUDIT.md lists accepted differences

## Approval log

- 2026-12-23T12:56:23+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
