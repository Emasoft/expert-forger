---
trdd-id: LUATYOWB
title: Teach an agent description that is valid YAML
column: complete
status: archived
created: 2026-12-23T13:08:16+0100
updated: 2026-12-26T04:07:35+0100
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
implementation-commits: [8317630]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:47:38+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:47:44+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:07:35+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): agent-creator's template had an unquoted `description: [Use this agent when... Examples: <example>...</example>]`. The template is now one quoted line of prose, with the scenarios in a 'When to invoke' body section; step 6, the design step and the quality standards match. test_guides_b.AgentTemplate failed on the old template and passes now.
It left open: Not repeated: the ruby YAML run of the audit and the `claude --debug` probe of how Claude Code loads such a file. The sentence on unparseable frontmatter follows the sub-agents documentation.
Repaired after an independent review: Reproduced the reviewer's proof: ruby YAML raised 'mapping values are not allowed in this context at line 2 column 74' on an unquoted description containing ': '. The new test fills each template placeholder with text containing ': ' and runs validate.loose_yaml. Before the fix it reported ['description'] for the SKILL.md template; it passes now.
