---
trdd-id: TVABJAEA
title: Show in outline what scope left out and which name caused a warning
column: todo
status: tasked
created: 2026-12-23T22:07:56+0100
updated: 2026-12-23T22:07:56+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T22:07:56+0100
priority: 2
---

# Show in outline what scope left out and which name caused a warning

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

After `scope`, `outline` lists excluded sections like all others and gives no total of what remains, so nobody can plan by tokens. The warning of `scope` names the topic that a pattern touches but not the excluded name that matched, so it cannot be acted on. It compares the first four letters of words, which also gives false warnings.

## Design
Mark excluded sections in `outline`, add the total in scope per source and for the corpus, and name the matching words in the warning.

## Acceptance
- [ ] outline shows excluded sections as such and the total in scope
- [ ] The warning names the excluded section and the word that matched
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T22:07:56+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
