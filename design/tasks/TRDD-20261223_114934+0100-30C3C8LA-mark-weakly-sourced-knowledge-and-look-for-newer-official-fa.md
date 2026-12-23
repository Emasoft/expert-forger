---
trdd-id: 30C3C8LA
title: Mark weakly sourced knowledge and look for newer official facts
column: dev
status: tasked
created: 2026-12-23T11:49:34+0100
updated: 2026-12-23T14:51:06+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:34+0100
priority: 1
---

# Mark weakly sourced knowledge and look for newer official facts

## Problem
Only core topics are advised to have an official source, and only a human reading of the `topics` table shows a miss. Statements from a single skill are printed in the references with the same certainty as official ones. The merger adds "(community source, not confirmed officially)" only to version-specific claims.
Evidence: `configuration`, `connections`, `data-access` and `locking` of the trial rest on two community skills. The expert lists four remedies for prepared statements behind PgBouncer and misses `max_prepared_statements`, which the features page of PgBouncer documents as the setting that enables support in transaction mode (fetched 2026-12-23).

## Design
`topics` computes the best source rank per topic and per high-value statement. Values, limits and rules that rest only on skill, agent, repo, tutorial, notes or qa are printed as unconfirmed in the reference. A CONFIRM step lists the high-value unconfirmed statements and asks for one official page per topic; statements that contradict it are overruled. A topic without an official source is a gap in AUDIT.md.

## Acceptance
- [ ] AUDIT.md lists topics and high-value rules without official confirmation
- [ ] References show the mark on unconfirmed values and rules
- [ ] The trial run repeated with the official pages drops the work_mem formula error and names max_prepared_statements

## Approval log

- 2026-12-23T11:49:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:51:06+0100 — column → dev by main-agent@expert-forger.
