---
trdd-id: JSH99K8G
title: Add the platform features that a forger needs
column: complete
status: archived
created: 2026-12-23T13:07:48+0100
updated: 2026-12-26T04:06:25+0100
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
implementation-commits: [8317630]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:48+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:44:35+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:44:38+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:06:25+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Added: hook fields and the Stop block cap (hook-development/SKILL.md); skill folder variable, compaction budget and claude plugin eval (command-development/SKILL.md); no AskUserQuestion in subagents (interactive-commands.md); url without type, per-server timeout and tool-name characters (mcp-integration SKILL.md and server-types.md). test_guides_a.Features failed before and passes now.
It left open: The reduced tool set of background agents belongs in agent-development, and skill-development may also want the skill and eval facts; neither is my file. See docs.
Correction: agent-development says since 8317630 which tools a subagent in the background keeps.
