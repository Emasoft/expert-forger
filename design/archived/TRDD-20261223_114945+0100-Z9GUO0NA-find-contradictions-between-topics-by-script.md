---
trdd-id: Z9GUO0NA
title: Find contradictions between topics by script
column: complete
status: archived
created: 2026-12-23T11:49:45+0100
updated: 2026-12-24T02:34:15+0100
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
implementation-commits: [ae03ffb]
---

# Find contradictions between topics by script

## Problem
`conflicts()` compares statements inside one topic. Contradictions across topics are left to the forging model, which must read all merged files (forge-digest, step 5). That does not scale to 25 topics, and nothing records that it was done.

## Design
Run the same comparison across topics on identifiers with values, list the pairs, and require a decision for each (different context, or overruled). Record the decisions.

## Acceptance
- [x] Two topics that give different values for the same setting are listed
- [x] check-merge fails while a pair has no decision
- [x] Test with a planted contradiction

## Approval log

- 2026-12-23T11:49:45+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T02:26:58+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T02:34:15+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- Measured: SQLite trial 6 settings, about 2,400 tokens to read; PostgreSQL trial 2 settings (created_at, a column of examples, and max_connections). The second is a real find: the finished expert says 100 connections for a server of 4 GB in one topic, and in another a formula (RAM / 5 MB) that gives about 800 there. Limits: only settings are compared (an underscore, backticks or a value after =), not commands, locks or limits named in words; the check asks for a reason of four words and cannot judge it, so the audit prints every reason. Finished workspaces of older versions go back to MERGE until the decisions are written.
