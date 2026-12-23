---
trdd-id: 6M9H6YAR
title: Examine what the expert should know, not only what was digested
column: dev
status: tasked
created: 2026-12-23T11:49:33+0100
updated: 2026-12-23T14:09:05+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:33+0100
priority: 1
---

# Examine what the expert should know, not only what was digested

## Problem
`exam.check` (exam.py:42-44) requires each question to cite digested statements. A map question without knowledge therefore cannot be asked, and a wrong statement becomes the answer key.
Evidence: the key of `report-sort-spills-to-disk` demands "work_mem times the number of connections stays within a limited share of RAM". That is a community formula; an answer that repeats the error passes. The 90% score of the trial says nothing about missing or wrong knowledge.

## Design
Add a second question set written from the map and the brief alone, by a worker that sees neither statements nor plugin. Its keys come from official or standard sources fetched for the exam and kept out of the corpus. Report the two scores apart: "uses its corpus" and "knows the field". Keys that rest only on community sources are refused, not only their numbers.

## Acceptance
- [ ] The exam contains questions derived from the map alone, with keys from sources outside the corpus
- [ ] A corpus error does not decide its own key
- [ ] AUDIT.md shows both scores

## Approval log

- 2026-12-23T11:49:33+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T14:09:05+0100 — column → dev by main-agent@expert-forger.
