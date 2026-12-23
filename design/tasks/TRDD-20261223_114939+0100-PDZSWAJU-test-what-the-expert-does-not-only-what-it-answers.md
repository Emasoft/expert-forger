---
trdd-id: PDZSWAJU
title: Test what the expert does, not only what it answers
column: todo
status: tasked
created: 2026-12-23T11:49:39+0100
updated: 2026-12-23T11:49:39+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:39+0100
priority: 2
---

# Test what the expert does, not only what it answers

## Problem
Way B gives the expert a written instruction to read its files. It does not load the plugin, so it does not test whether the agent is chosen, whether its skills trigger, or whether its tools work. All questions ask for text; no case lets the expert do a task. The baseline is the bare model, so the exam cannot tell whether digestion beats installing the source skill itself.

## Design
Add trigger cases (phrases that must and must not start the agent and each skill) and task cases with a fixture and a checkable result to the official evals. Add an optional third arm: the same model with the raw sources. Way B is labelled "knowledge only".

## Acceptance
- [ ] Trigger cases exist for each skill, with near misses
- [ ] At least one task case per core topic where the field allows a fixture
- [ ] The third arm can be run and is reported

## Approval log

- 2026-12-23T11:49:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
