---
trdd-id: 6RXK7UJ2
title: Cover the untested branches
column: todo
status: tasked
created: 2026-12-23T12:56:37+0100
updated: 2026-12-23T12:56:37+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:37+0100
priority: 2
---

# Cover the untested branches

## Problem
No test exists for: skipped paid graders, the skill scanner, hook checks, topic packets in several parts, tilde fences, the fetch path of `add <url>`, OCR failure, and all scenarios of the critical findings.

## Design
Add tests with small fixtures and fake executables for the external tools.

## Acceptance
- [ ] Each named branch has a test that fails when the branch is broken

## Approval log

- 2026-12-23T12:56:37+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
