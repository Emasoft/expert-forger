---
trdd-id: 9XPRTE9C
title: Connect only to the address that was checked
column: todo
status: tasked
created: 2026-12-23T12:56:15+0100
updated: 2026-12-23T12:56:15+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:15+0100
priority: 3
---

# Connect only to the address that was checked

## Problem
Severity low. Finding F-02 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED (address check) / READ-ONLY (rest). SSRF check residuals
sources.py:185-196. `check_public` passes `http://[64:ff9b::7f00:1]/` and `[64:ff9b::a9fe:a9fe]` (NAT64 forms of 127.0.0.1 and 169.254.169.254; reachable only on a NAT64 network). READ-ONLY: the name is resolved again at connect time (DNS rebinding), and with `HTTP(S)_PROXY` set the proxy does its own resolution.

## Design
connect to the validated address; refuse 64:ff9b::/96.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:56:15+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
