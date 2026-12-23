---
trdd-id: GPV91G75
title: Remove the invented tool calls from the advanced plugin example
column: todo
status: tasked
created: 2026-12-23T13:07:58+0100
updated: 2026-12-23T13:07:58+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:58+0100
priority: 2
---

# Remove the invented tool calls from the advanced plugin example

## Problem
Severity medium. Finding M10 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

invented tool API in an example
- plugin-structure/examples/advanced-plugin.md:190,578,583,588: `await tools.github_actions_trigger_workflow(...)`, `tools.k8s_list_pods(...)`.
- Doc: mcp:542, plugin MCP tools are `mcp__plugin_<plugin>_<server>__<tool>`.
-

## Design
use the real names in prose.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:58+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
