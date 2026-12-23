---
trdd-id: GPNUBANV
title: Isolate the two exam arms
column: todo
status: tasked
created: 2026-12-23T12:56:41+0100
updated: 2026-12-23T12:56:41+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:41+0100
priority: 2
---

# Isolate the two exam arms

## Problem
In way B nothing stops the expert from reading `exam/questions.jsonl`, which holds the answers, or the baseline from reading the plugin. Only the prompt forbids it.

## Design
Hand each arm a separate folder that holds only the sheet and, for the expert, a copy of the plugin. Keep the key outside. Search the transcripts for other paths where they are available.

## Acceptance
- [ ] Neither arm gets a path to the key
- [ ] forge-verify describes the new hand-out

## Approval log

- 2026-12-23T12:56:41+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
