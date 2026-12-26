---
trdd-id: HG0ZV8PL
title: Complete the rules for failing injected commands
column: complete
status: archived
created: 2026-12-23T13:08:41+0100
updated: 2026-12-26T04:08:22+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:41+0100
priority: 3
implementation-commits: [8317630]
---

# Complete the rules for failing injected commands

## Problem
Severity low. Finding L4 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

injected-command failure rules incomplete
- command-development/SKILL.md:368 section. Omitted: an unapproved command aborts the invocation (skills:774-776); exit 1 from search/compare commands is normal (skills:763).

## Design
add both.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:41+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:39:52+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:39:55+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:08:22+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): SKILL.md lacked both rules. It and plugin-features-reference.md now say that a command not already allowed aborts outside auto mode, and that exit 1 of search and comparison commands is normal (checked against the current skills and tools-reference pages). test_guides_a.Commands.test_the_guide_gives_both_rules_of_a_failing_command failed before and passes now.
It left open: Two snapshots; the second only adds that read-only commands pass without a rule.
