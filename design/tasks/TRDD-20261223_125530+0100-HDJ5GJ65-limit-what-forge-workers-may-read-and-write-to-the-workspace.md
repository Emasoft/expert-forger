---
trdd-id: HDJ5GJ65
title: Limit what forge workers may read and write to the workspace
column: todo
status: tasked
created: 2026-12-23T12:55:30+0100
updated: 2026-12-23T12:55:30+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:30+0100
priority: 2
---

# Limit what forge workers may read and write to the workspace

## Problem
Severity medium. Finding G-10 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

READ-ONLY. Guard covers Bash only; workers have unscoped Read/Write
hooks/hooks.json:6; agents/forge-digester.md, forge-verifier.md, forge-merger.md (`Read, Write`), forge-examiner.md (`Read, Grep, Glob, Write`), expert-forger-agent.md (`Read, Write, Edit, ..., Bash, WebFetch, Agent`).
The workers that read raw untrusted packets may read or write any path the session permission mode allows; no hook matches Write/Edit (or other command-running tools such as Monitor).
Consequence: an injection that passes the gate (I-03) could write a hook, plugin file or settings in an auto-accept session. Under default permissions the user is asked.

## Design
a PreToolUse hook on Write|Edit limiting forge workers to the workspace; add Monitor to the matcher.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:30+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
