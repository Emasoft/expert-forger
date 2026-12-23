---
trdd-id: Z9GUO0NA
title: Find contradictions between topics by script
column: todo
status: tasked
created: 2026-12-23T11:49:45+0100
updated: 2026-12-23T11:49:45+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:45+0100
priority: 2
---

# Find contradictions between topics by script

## Problem
`conflicts()` compares statements inside one topic. Contradictions across topics are left to the forging model, which must read all merged files (forge-digest, step 5). That does not scale to 25 topics, and nothing records that it was done.

## Design
Run the same comparison across topics on identifiers with values, list the pairs, and require a decision for each (different context, or overruled). Record the decisions.

## Acceptance
- [ ] Two topics that give different values for the same setting are listed
- [ ] check-merge fails while a pair has no decision
- [ ] Test with a planted contradiction

## Approval log

- 2026-12-23T11:49:45+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
