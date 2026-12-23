---
trdd-id: G0RBMVCK
title: Remove the quadratic patterns for headings and comments
column: todo
status: tasked
created: 2026-12-23T12:30:46+0100
updated: 2026-12-23T12:56:55+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:46+0100
priority: 3
---

# Remove the quadratic patterns for headings and comments

## Problem
Severity low. Finding L2 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:11 quadratic-or-worse: heading line with N spaces: 10k 4.1 s, 20k 35.5 s, 40k 245.5 s. gate.py:6 unclosed `<!--` x2000/4000/8000: 1.0/3.0/12.8 s. (40 MB plain text: 10.4 s, fine.)
Finding C-01 of the security audit adds: 100 KB of open comment signs take 134 s, 100 KB of repeated curl on one line 181 s, 80 KB of spaces in a pre block 106 s, 80 KB of < signs 18 s (gate.py:6 and :19, convert.py:91 and :198-203). There is no time or size limit per file below 200 MB. Wanted: linear scans and a size limit for text files.

## Design
See the problem.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:46+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
