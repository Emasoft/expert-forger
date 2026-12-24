---
trdd-id: LM4RMNK5
title: Finish the gate rules that the first repair left open
column: todo
status: tasked
created: 2026-12-23T14:05:28+0100
updated: 2026-12-24T15:41:35+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T14:05:28+0100
priority: 1
---

# Finish the gate rules that the first repair left open

## Problem
Found in review of 75a8953. (1) A stray `<!--` in prose, followed by plain paragraphs and a later `-->`, still deletes the text between them, and no finding reports it. (2) An unclosed code fence turns withholding off for the rest of a source. (3) A quoted password without a digit is kept. (4) The pattern for assigned secrets has unbounded lookaheads.
Security, from TRDD-BEEO804N: in .txt files and files without ending a title above ~~~~ still counts as the start of code, so the gate only labels an attack behind it. Only .rst and .rst.txt are repaired. The format side is in TRDD-D0WFA2RN.

## Design
Comments end at a blank line or 2,000 characters; removed length is reported. An unclosed fence is prose for the injection check. Quoted values need no digit. Lookaheads get a limit.

## Acceptance
- [ ] A regression test for each of the four cases fails on 75a8953

## Approval log

- 2026-12-23T14:05:28+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
