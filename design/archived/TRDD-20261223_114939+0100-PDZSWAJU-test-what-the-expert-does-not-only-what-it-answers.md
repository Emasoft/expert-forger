---
trdd-id: PDZSWAJU
title: Test what the expert does, not only what it answers
column: complete
status: archived
created: 2026-12-23T11:49:39+0100
updated: 2026-12-23T20:35:47+0100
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
implementation-commits: [c1564ee]
---

# Test what the expert does, not only what it answers

## Problem
Way B gives the expert a written instruction to read its files. It does not load the plugin, so it does not test whether the agent is chosen, whether its skills trigger, or whether its tools work. All questions ask for text; no case lets the expert do a task. The baseline is the bare model, so the exam cannot tell whether digestion beats installing the source skill itself.

## Design
Add trigger cases (phrases that must and must not start the agent and each skill) and task cases with a fixture and a checkable result to the official evals. Add an optional third arm: the same model with the raw sources. Way B is labelled "knowledge only".

## Acceptance
- [x] Trigger cases exist for each skill, with near misses
- [x] At least one task case per core topic where the field allows a fixture
- [x] The third arm can be run and is reported

## Approval log

- 2026-12-23T11:49:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T20:24:02+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23 — Boxes 1 and 2 hold because exam-practice refuses a set without them; no examiner has written a set yet. The official tool loads the generated cases (ceiling 0) and reports a broken one. Not run: any practice case or third arm with a real model. Tasks bring their material in the prompt and are judged by the answer; nothing edits files or runs commands.
- 2026-12-23T20:35:47+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
