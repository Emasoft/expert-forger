---
trdd-id: X7IC7M96
title: Validate against the current Claude Code platform and drop padding rules
column: testing
status: tasked
created: 2026-12-23T00:34:57+0100
updated: 2026-12-23T03:02:41+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: refactor
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:34:57+0100
---

# Validate against the current Claude Code platform and drop padding rules

## Problem
- The validator rejected valid values (colors orange, purple, pink; model fable and full ids; most hook events; http, mcp_tool and agent hooks) and accepted an invalid one (magenta).
- A 1,000-word minimum for skill bodies forced padding: several skills sat a few words above it. That is token waste by rule.
- It never ran `claude plugin validate`, the authority.

## Design
Keep platform facts in one dated table, run the official validator when the CLI exists, remove the minimum length, keep the 500-line maximum, and fail on defects that break behaviour (missing Skill tool with a routing table, 1-based arguments, inline shell, unquoted hook paths).

## Acceptance
- [ ] Valid modern values pass and magenta fails, by test
- [ ] No minimum length
- [ ] This plugin passes its own check and the official one

## Approval log

- 2026-12-23T00:34:57+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:37:02+0100 — column → dev by user.
- 2026-12-23T03:02:41+0100 — column → testing by main-agent@expert-forger. implemented; acceptance not yet checked
