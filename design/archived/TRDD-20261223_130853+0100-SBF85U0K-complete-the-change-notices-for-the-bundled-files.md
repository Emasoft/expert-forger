---
trdd-id: SBF85U0K
title: Complete the change notices for the bundled files
column: complete
status: archived
created: 2026-12-23T13:08:53+0100
updated: 2026-12-26T04:08:48+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:08:53+0100
priority: 3
implementation-commits: [8317630]
---

# Complete the change notices for the bundled files

## Problem
Severity low. Finding L6 of the second audit (bundled-skills.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

NOTICE gaps (third_party/plugin-dev/NOTICE)
- LICENSE:98-99 (Apache 4(b)) asks modified files to carry notices; the files carry none, only NOTICE does.
- First bullet "System prompt text is otherwise unchanged" is contradicted by the later bullet and the diff: agent prompts changed (colors, tools/Skill note, validator steps).
- Word-limit removal is listed for skill-development only; skill-reviewer.md had it too.
- Upstream checked against marketplaces/claude-plugins-official (commit c9308d8, matches).
- Limit: only 7 of the 46 differing files were content-diffed; the other 39 were not compared against NOTICE.
-

## Design
add one notice line per modified file or an explicit file list; correct the two sentences.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T13:08:53+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:55:46+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:55:49+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:08:48+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): NOTICE said the system prompts were otherwise unchanged and named the word-count removal for one of two places. Both sentences are corrected and a list of removed, added, unchanged and modified files was added, taken from a comparison with the upstream checkout at c9308d8. test_guides_b.Notice failed before; it also caught skill-development/SKILL.md missing from the first list, and passes now. At the end test_guides_b (14 tests) passes and `expert-forge validate --strict` passes with 0 errors and 0 warnings.
It left open: The list for the four other skills is this worktree's state: files another stream adds or deletes must be folded in after the merge, and the test covers only this stream's three skills and three agents. The snapshot log has follow-up rows for SBF85U0K, LUATYOWB and 2EQBB34Q; the first SBF85U0K row (tree 65f0273) holds a failing Notice test. The final tree is 7d4c2b7ab2384bd9bf8ee5d24693a553a761714b.
Checked after the merge: every bundled file that was added, deleted or changed since the start of this work is in the list of NOTICE.
