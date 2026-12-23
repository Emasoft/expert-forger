---
trdd-id: U1V2D25E
title: Cut worker cost and state the real price of a forge
column: todo
status: tasked
created: 2026-12-23T11:49:42+0100
updated: 2026-12-23T15:56:00+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:42+0100
priority: 0
---

# Cut worker cost and state the real price of a forge

## Problem
README and forge-router say digestion costs about the packet tokens. Stand-in digest workers used 136k to 163k tokens for a packet of about 9k tokens. None of the five workers sets `omitClaudeMd`, so each loads the user's CLAUDE.md files and rules, which it does not need. The field needs Claude Code 2.1.271 or later (sub-agents documentation).
Measured 2026-12-23 with stand-in workers that load the user's rules: one 9,451-token packet cost 226,561 subagent tokens in the digest (review rounds included); two topic merges cost 98,866 and 109,910.

## Design
Set `omitClaudeMd: true` on the five workers, measure one packet with the plugin's own digester before and after, and correct README and forge-router from the measurement. `packets` prints the expected total, not only the input text. Add a token ceiling to the brief that stops new workers.

## Acceptance
- [ ] Measured tokens per packet with and without the field are in this card
- [ ] README, forge-router and `packets` give an estimate within 30% of the measurement
- [ ] A ceiling exists and stops the run with a clear message

## Approval log

- 2026-12-23T11:49:42+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
