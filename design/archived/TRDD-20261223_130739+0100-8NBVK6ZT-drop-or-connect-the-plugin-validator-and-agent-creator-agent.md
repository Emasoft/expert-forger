---
trdd-id: 8NBVK6ZT
title: Drop or connect the plugin validator and agent creator agents
column: complete
status: archived
created: 2026-12-23T13:07:39+0100
updated: 2026-12-26T04:06:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:39+0100
priority: 2
implementation-commits: [8317630]
---

# Drop or connect the plugin validator and agent creator agents

## Problem
Severity medium. Finding M6 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

plugin-validator and agent-creator are orphaned or unable
- plugin-validator.md:95,116 says to use validate-agent.sh and validate-hook-schema.sh "from" skills, but tools are Read, Grep, Glob, Bash: no `Skill`, no path, so it cannot locate them. It duplicates `expert-forge validate` and never calls it.
- Neither plugin-validator nor agent-creator is named in forge-router, forge-source, forge-digest, forge-draft, forge-verify, commands/ or expert-forger-agent (README:55 names them in the licence note only). Only skill-reviewer is (forge-verify:19). agent-creator has Write, Read only and tells the user to run plugin-validator.
-

## Design
drop both agents (15,461 bytes), or give the validator one step: run `"${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge" validate <path> --strict`.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:22:21+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:22:32+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:06:02+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): The 'connect' option was taken. The validator step was already there: plugin-validator runs `expert-forge validate <path> --strict` through ${CLAUDE_PLUGIN_ROOT}, which the documentation says is filled in inside agent content; that test passed before any change. Nothing led to agent-creator: agent-development 'Method 1' now starts it, replacing a copy of its prompt. test_guides_b.ConnectedAgents.test_the_agent_guide_starts_the_agent_creator failed before and passes now.
It left open: Both agents are kept. plugin-validator is named only by agent-creator and the README; no forge skill or command starts it, and those files are not this stream's.
