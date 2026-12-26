---
trdd-id: YNAHMXVD
title: Let classifier models take over small decisions of the forge
column: todo
status: tasked
created: 2026-12-26T22:23:36+0100
updated: 2026-12-26T22:23:36+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-26T22:23:36+0100
---

# Let classifier models take over small decisions of the forge

## Problem
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models."
Workers with a language model make many small yes/no and choice decisions: second reading of statements, topics of sections, conflicts between statements, reasons for a drop, support of a drafted block. They are the largest part of the digest cost after the first reading.

## Design
A classifier is reached through `llm-ext classify` only: no model id and no key in the plugin (rule use-llm-externalizer). It is optional: without it, or without an answer, everything goes on as today, and a missing answer is never a yes. It sends text of the corpus to an outside service unless the profile is local, so it is off until the user of the plugin says yes, and never gets a source that is marked private.
Before anything is built, each candidate step is measured on pairs whose labels were read and frozen before the first call (note ATOM-K9UP-EICI: a whole line against a long document did not separate inverted lines from true ones; a short statement against its short quoted section is untried). A step is automated only if the measured errors are no worse than those of the worker it replaces, or if the classifier only puts work in order and removes no reading.

## Acceptance
- [ ] The candidate steps are listed with their share of the tokens of a run
- [ ] For each candidate there is a labelled set, frozen before the calls, and a table of right and wrong answers
- [ ] A step that passes is built in as an option, with tests for no tool, no answer and a wrong answer
- [ ] A step that does not pass is named with its numbers, and is not built
- [ ] The README says what is sent where, and that it is off by default

## Approval log

- 2026-12-26T22:23:36+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
