---
trdd-id: JN25MDP3
title: Close the lead-in exception in merged topics
column: todo
status: tasked
created: 2026-12-23T14:05:39+0100
updated: 2026-12-23T14:05:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T14:05:39+0100
priority: 1
---

# Close the lead-in exception in merged topics

## Problem
Found in review of 7738366. `check-merge` accepts an unmarked line of up to 25 words that ends in a colon or is bold. Its numbers are checked, its meaning is not: a bold order such as 'Restart the server often' passes above a cited block. forge-merger names only the colon case.

## Design
Bold labels: at most 6 words. Lead-ins with an order or an absolute word need a mark. State both exceptions in forge-merger.

## Acceptance
- [ ] The bold order above fails
- [ ] forge-merger and the check name the same exceptions

## Approval log

- 2026-12-23T14:05:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
