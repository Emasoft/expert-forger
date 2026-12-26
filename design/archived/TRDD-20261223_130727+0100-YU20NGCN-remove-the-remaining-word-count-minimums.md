---
trdd-id: YU20NGCN
title: Remove the remaining word count minimums
column: complete
status: archived
created: 2026-12-23T13:07:27+0100
updated: 2026-12-26T04:05:43+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:07:27+0100
priority: 2
implementation-commits: [8317630]
---

# Remove the remaining word count minimums

## Problem
Severity medium. Finding M3 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

word-count minimums and padding advice remain
- agent-development/references/system-prompt-design.md:338-369 ("~500 words minimum", up to 2,000-5,000).
- agents/agent-creator.md:139 ("comprehensive (500-3,000 words)"), :158 (`[word count]`).
- agent-development/SKILL.md:271-272 (20-10,000 / best 500-3,000 characters), :267 (best 200-1,000); unit contradicts the two above and forge-draft (under 2,500 tokens).
- skill-development/SKILL.md:65,81,325 ("Each reference file can be large (2,000-5,000+ words)"); skill-creator-original.md:65,82.
- plugin-structure/references/component-patterns.md:258 ("1500 words").
- agents/skill-reviewer.md:145 ("total words").
- READMEs: command-development/README.md:21,98-107; plugin-structure/README.md:17,89-91.
- validate-agent.sh:96,178 (minimums 10 / 20 characters; trivial); agents/plugin-validator.md:103 ("substantial (>20 chars)"), :133 ("README.md exists and is comprehensive").
- Padding words: agent-development/SKILL.md:217,265,410 and agent-creator.md:96,139 ("comprehensive"); plugin-structure/references/manifest-reference.md:66 ("50-200 characters recommended").
-
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
cut; keep only platform caps (1,536; 500 lines as ceiling).

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:07:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T03:02:10+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T03:02:19+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:05:43+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Word and character targets and the padding words are removed from agent-development, skill-development, plugin-structure and the three agents. The length section of system-prompt-design.md now gives what `expert-forge validate` checks (under 100 characters fails, about 8,000 tokens warns). test_guides_b.NoLengthToReach failed before and passes now.
It left open: skills/command-development/README.md (lines 21 and 98-107) still holds word counts; see docs.
Correction: the word counts in the README of command-development are gone since 8317630.
