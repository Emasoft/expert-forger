---
trdd-id: FTLWU9ZY
title: Replace the shell validators that pass broken hooks and agents
column: complete
status: archived
created: 2026-12-23T13:07:12+0100
updated: 2026-12-25T03:54:56+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:12+0100
priority: 1
implementation-commits: [092ab11, 02733cd, a0f32f6]
---

# Replace the shell validators that pass broken hooks and agents

## Problem
Severity high. Finding H4 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

validators pass broken input
- Where: skills/hook-development/scripts/validate-hook-schema.sh:47,66; skills/agent-development/scripts/validate-agent.sh.
- Run (schema, rc=0 "All checks passed"): unknown event `PreTool` with unquoted `$CLAUDE_PLUGIN_ROOT` to a missing script; no `hooks` wrapper; `{"hooks":{"Stop":{}}}`. Crash rc=5 (jq error): `"hooks":"x"` in a group; a hooks file holding only `modules` (form described in plugin-structure/SKILL.md). Also rejects `timeout: 7.5` (no doc checked on fractions).
- Run (agent): frontmatter that strict YAML rejects passes; block-scalar description counted as 1 character ("too short"); `model: sonnet[1m]` "Unknown model".
- Contradicts: manifest:280 (event map without wrapper fails to load); validate.py:167 (unknown event is an error); validate.py:13 (accepts `[1m]`).
- Consequence: forger and plugin-validator report a plugin valid when it will not load.
-
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
make unknown event, missing wrapper and non-array errors, or drop the script and use `expert-forge validate`.
- Own files: hooks/hooks.json passes (correct).

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T02:06:22+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T02:06:50+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T03:54:56+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

092ab11: both shell validators are gone, and expert-forge validate checks every group and hook. 02733cd: it also warns of frontmatter that a strict YAML reader refuses or cuts, which claude plugin validate accepts. Tried on 72 different hook files and 1839 different component files of installed plugins: no false alarm on the hooks; for the frontmatter it agrees with PyYAML. Single files outside a plugin have no validator here now; the guides name claude plugin validate.
a0f32f6, after the review: 092ab11 had dropped checks that worked. Back are agent names with a colon or over 256 characters, http hooks on SessionStart and Setup, and commands with a fixed path. Dropped on purpose, as opinions: timeouts under 5 or over 600 seconds, generic names, the wording of a description, second person and length of a prompt. The comparison with PyYAML on installed files proved little, because only one of them was broken; on 24,000 random values the pattern misses 6 of 15,844 that PyYAML refuses. Whether Claude Code itself loads an agent with such frontmatter is not known; claude plugin validate accepts it.
The review of a0f32f6 found nothing in its code. Closed.
