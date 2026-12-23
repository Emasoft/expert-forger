---
trdd-id: U1V2D25E
title: Cut worker cost and state the real price of a forge
column: todo
status: tasked
created: 2026-12-23T11:49:42+0100
updated: 2026-12-23T18:41:54+0100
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
From the reader test of TRDD-6I0QCQYO (2026-12-23, one packet, Haiku stand-ins that load the user's rules): second reading of the packet 148,025 tokens, including one review round; sheet with 27 blocks 100,206. The gate also leaves work for a further reading: 32 statements of that packet, on sheets of 46,269 bytes against a packet of 39,030. That reader had the instructions before c932ad6. Corrections to that card: 14 of the reader's 15 lines were kept, the lost one is an addition with an inexact quote, so 5 additions and 9 corrections remain. The script refuses about two thirds of changed small numbers (55 of 83); the others stand somewhere else in the section and only a doubt sends them to a reader. No reader has worked with the final instructions yet: measure that here.
Corrected after 9421759: the 32 waiting statements now fill sheets of 38,072 bytes, about the size of the packet (39,030). Test of the shipped check on 85 changed small numbers: 56 refused, 25 sent to a reader as a doubt, 1 read because its value is high, 3 reach nobody.

## Design
Set `omitClaudeMd: true` on the five workers, measure one packet with the plugin's own digester before and after, and correct README and forge-router from the measurement. `packets` prints the expected total, not only the input text. Add a token ceiling to the brief that stops new workers.

## Acceptance
- [ ] Measured tokens per packet with and without the field are in this card
- [ ] README, forge-router and `packets` give an estimate within 30% of the measurement
- [ ] A ceiling exists and stops the run with a clear message
- [ ] A reader with the final instructions finished the second reading of one packet: share of high-value and doubtful statements with a line of their own, and planted errors found, are in this card

## Approval log

- 2026-12-23T11:49:42+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
