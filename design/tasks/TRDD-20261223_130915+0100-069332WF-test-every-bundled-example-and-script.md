---
trdd-id: 069332WF
title: Test every bundled example and script
column: todo
status: tasked
created: 2026-12-23T13:09:15+0100
updated: 2026-12-23T13:09:15+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:09:15+0100
priority: 1
---

# Test every bundled example and script

## Problem
The bundled scripts and examples had wrong verdicts, unparseable templates and invented syntax, and no test covers them. The earlier refresh changed them without running them all.

## Design
Add tests that run each script on one good and one bad input, parse the frontmatter of each template, and send each example hook a real input.

## Acceptance
- [ ] Each script and each example hook runs in the tests
- [ ] A template with invalid YAML fails the tests

## Approval log

- 2026-12-23T13:09:15+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
