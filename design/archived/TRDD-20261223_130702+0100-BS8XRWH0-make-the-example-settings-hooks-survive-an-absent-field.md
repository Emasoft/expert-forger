---
trdd-id: BS8XRWH0
title: Make the example settings hooks survive an absent field
column: complete
status: archived
created: 2026-12-23T13:07:02+0100
updated: 2026-12-25T02:06:55+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:02+0100
priority: 1
implementation-commits: [cdb45e0]
---

# Make the example settings hooks survive an absent field

## Problem
Severity high. Finding H1 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

settings parsers die on an absent field
- Where: skills/plugin-settings/examples/read-settings-hook.sh:20-22; SKILL.md:90,104-105; references/parsing-techniques.md:490-512; references/real-world-examples.md:52-69,158-173; scripts/parse-frontmatter.sh:51.
- Text: `set -euo pipefail` plus `X=$(... | grep "^field:" | sed ...)`. grep exit 1 ends the script before any `${X:-default}`.
- Run: read-settings-hook.sh with a file holding only `enabled: true` and `mode: standard` (the shipped basic template): rc=1, 0 bytes. `parse-frontmatter.sh f.md missing`: rc=1, no output (its "not found" message never prints).
- Doc: hooks:804, a non-2 exit is a non-blocking error and the action goes ahead.
- Consequence: a forged guard hook silently enforces nothing.
-
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
`{ grep ... || true; }` in every extraction (validate-agent.sh already does this).

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:02+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T01:02:19+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T01:02:40+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T02:06:55+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the review of 2026-12-25.

## Result

cdb45e0: all examples of the skill plugin-settings read a field with sed alone. A test runs the example hook and the parser, another looks through every example of the skill.
