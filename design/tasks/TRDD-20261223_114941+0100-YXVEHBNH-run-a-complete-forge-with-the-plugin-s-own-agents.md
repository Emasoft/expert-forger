---
trdd-id: YXVEHBNH
title: Run a complete forge with the plugin's own agents
column: dev
status: tasked
created: 2026-12-23T11:49:41+0100
updated: 2026-12-23T21:06:31+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: spike
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:41+0100
priority: 1
---

# Run a complete forge with the plugin's own agents

## Problem
The trial used stand-in agents. The plugin's own agents were only started in small live tests. Worker behaviour, retries, cost, the hand-over between stages and the way of working of `expert-forger-agent` as a whole are unproven. No audit covers this.
Goal in the user's words (2026-12-23): "the plugin must read and digest books or any other source material as input, but the output must be an agent with skills packed in a plugin."

## Design
Forge one small field end to end through `/expert-forger:forge` with the plugin loaded, with a token ceiling agreed with the user first. Record per stage: workers, tokens, retries, manual interventions. Open a card for each defect.
Decided by the user on 2026-12-23, by choosing from offered answers: token limit "Up to 4 million", field "SQLite performance". Offered with: 'I would stop at the limit and report how far it got.'
How the limit is counted: new input + output + a tenth of the cache re-reads, at most 4 million; a guard stops the session there. The estimate shown to the user before the choice used final context sizes, so a plain count including cache re-reads will be several times higher; both are reported. Workspace /tmp/ef-sqlite, to be copied into scripts_dev/ when the run ends.

## Acceptance
- [ ] A run reaches COMPLETE using only the plugin's agents
- [ ] Tokens and interventions per stage are recorded in reports/
- [ ] The README cost section uses these numbers

## Approval log

- 2026-12-23T11:49:41+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T20:52:39+0100 — column → dev by main-agent@expert-forger.
