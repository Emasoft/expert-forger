---
trdd-id: 8NBVK6ZT
title: Drop or connect the plugin validator and agent creator agents
column: todo
status: tasked
created: 2026-12-23T13:07:39+0100
updated: 2026-12-23T13:07:39+0100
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
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
