---
trdd-id: PN3QJA4B
title: Remove the unsafe caching and SQL patterns from the hook guide
column: todo
status: tasked
created: 2026-12-23T13:07:16+0100
updated: 2026-12-23T13:07:16+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:16+0100
priority: 1
---

# Remove the unsafe caching and SQL patterns from the hook guide

## Problem
Severity high. Finding H5 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

unsafe hook patterns in advanced.md
- Where: skills/hook-development/references/advanced.md:185-196 and 301.
- Text: caches `permissionDecision: "allow"` keyed only on file path; `psql` INSERT with the raw hook input `$input` inside single quotes.
- Doc: hooks:1928, "allow" skips the permission prompt.
- Consequence: any later content written to the same path is auto-approved; SQL injection from tool input.
-

## Design
cut both, or emit no decision on success and pass input as a bound variable.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
