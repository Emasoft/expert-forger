---
trdd-id: JSH99K8G
title: Add the platform features that a forger needs
column: todo
status: tasked
created: 2026-12-23T13:07:48+0100
updated: 2026-12-23T13:07:48+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:48+0100
priority: 2
---

# Add the platform features that a forger needs

## Problem
Severity medium. Finding M8 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

platform features a forger needs are missing
- Hooks: exec form `args` (hooks:475), `statusMessage` (445), `once` (446), `asyncRewake` (477), `shell` (478). The 8-block Stop cap (2702) appears only in real-world-examples, not hook-development.
- Skills: `${CLAUDE_SKILL_DIR}` (skills:491); compaction keeps first 5,000 tokens per skill, 25,000 shared (skills:611).
- Agents: background agents get a reduced tool set (agents:455); `AskUserQuestion` is removed from every subagent (agents:447), not said in interactive-commands.md.
- Evals: no development skill mentions `claude plugin eval` (skills:947; manifest:177 `experimental.evals`). Only forge-verify and a key list do.
- MCP: `url` without `type` is an error (mcp:112); per-server `timeout` in ms (mcp:446), while server-types.md:288,299 says set timeouts with no field; characters outside A-Z a-z 0-9 _ - become _ in tool names (mcp:542).
-

## Design
one line each in the owning SKILL.md.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:48+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
