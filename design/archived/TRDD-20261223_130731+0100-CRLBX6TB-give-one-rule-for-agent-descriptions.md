---
trdd-id: CRLBX6TB
title: Give one rule for agent descriptions
column: complete
status: archived
created: 2026-12-23T13:07:31+0100
updated: 2026-12-26T04:05:49+0100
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
implementation-commits: [8317630]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:28:32+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:28:36+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:05:49+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): The guides asked for flat prose in one place and for examples in the description in another. agent-development, agent-creator and plugin-validator now state one rule (one line of prose), and the inline <example> is gone from the three bundled agents' descriptions. Both test_guides_b.OneDescriptionRule tests failed before and pass now. The validate-agent.sh warning half was already gone with the script.
It left open: The three bundled agents still open their bodies with <example> dialogue blocks and their descriptions say 'worked examples', a shape step 6 of agent-creator now forbids for new agents. Changing it would also make 'moved verbatim' in NOTICE untrue.
Repaired after an independent review: Confirmed: agent-creator required a quoted description, but the agent-development templates and examples showed it unquoted with inner double quotes and gave no quoting rule. All agent description lines in agent-development (SKILL.md, triggering-examples.md, complete-agent-examples.md) and the agent blocks of plugin-structure (SKILL.md, standard-plugin.md) are now in double quotes, with 'When to invoke' in single quotes. SKILL.md and triggering-examples.md now state the rule. NOTICE now lists triggering-examples.md as Modified, not Unchanged. (shortened)
