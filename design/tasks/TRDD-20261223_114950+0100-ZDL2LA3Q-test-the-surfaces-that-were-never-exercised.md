---
trdd-id: ZDL2LA3Q
title: Test the surfaces that were never exercised
column: todo
status: tasked
created: 2026-12-23T11:49:50+0100
updated: 2026-12-23T11:49:50+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: spike
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:50+0100
priority: 2
---

# Test the surfaces that were never exercised

## Problem
Never tested: the `allowed-tools` rules of `/forge-status` and `/forge-scan` outside auto mode; a real PDF without bookmarks (only synthetic pages); a paid run of the official eval with `exam-score --result`.

## Design
Probe the commands in default permission mode. Ingest two real books without bookmarks and read what was removed. Run the official eval on two cases with a cost ceiling the user has approved.

## Acceptance
- [ ] Both commands run without a prompt in default mode, or the rules are corrected
- [ ] Report on two real PDFs without bookmarks
- [ ] One real result file is read by exam-score

## Approval log

- 2026-12-23T11:49:50+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
