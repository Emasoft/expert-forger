---
trdd-id: LUATYOWB
title: Teach an agent description that is valid YAML
column: todo
status: tasked
created: 2026-12-23T13:08:16+0100
updated: 2026-12-23T13:08:16+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:16+0100
priority: 2
---

# Teach an agent description that is valid YAML

## Problem
Severity medium. Finding M14 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

agent-creator template yields frontmatter that strict YAML rejects
- Where: agents/agent-creator.md:119 (also step 6 and the multi-line example block at "Agent Creation Process").
- Text: unquoted `description: [Use this agent when... Examples: <example>...</example>]`, with `user:` lines inside.
- Run: such a file: ruby YAML "mapping values are not allowed in this context at line 3 column 49"; validate-agent.sh "All checks passed"; `claude plugin validate` on a scratch plugin holding it: "Validation passed"; `expert-forge validate`: failed only on the short probe body ("system prompt is nearly empty"), no frontmatter error.
- Doc: agents:356,361, if the YAML does not parse for Claude Code, a plugin agent loads under its filename with no fields.
- Why medium, not high: Claude Code is NOT shown to reject it. If it does, the `tools` limit is lost and this is high; settle by loading the probe agent with `claude --debug`.
-
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
one-line quoted prose description, examples in the body (the form agent-development/SKILL.md teaches).

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
