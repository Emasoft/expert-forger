---
trdd-id: CRLBX6TB
title: Give one rule for agent descriptions
column: todo
status: tasked
created: 2026-12-23T13:07:31+0100
updated: 2026-12-23T13:07:31+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:31+0100
priority: 2
---

# Give one rule for agent descriptions

## Problem
Severity medium. Finding M4 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

agent description format contradicts itself
- agent-development/SKILL.md:16,241,265-267 require examples in the description; the same file and triggering-examples.md require flat prose with scenarios in the body.
- agents/plugin-validator.md:100 requires `<example>` blocks; agent-creator.md:119 writes them.
- validate-agent.sh warns "should start with Use this agent when": fires on 6 of the 9 agents here (five forge-* and expert-forger-agent); four forge-* also warned for second person. All rc=0.
-

## Design
one rule (prose); drop both warnings to notes.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
