---
trdd-id: YJGRWWLG
title: Cut the bundled reference files that add no knowledge
column: ai_review
status: tasked
created: 2026-12-23T13:09:08+0100
updated: 2026-12-26T11:03:05+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:09:08+0100
priority: 2
implementation-commits: [8317630, d7bfdcd, 8c82d8b]
---

# Cut the bundled reference files that add no knowledge

## Problem
The bundled skills are the largest text of the plugin. The second audit (bundled-skills.md, table Token savings) marks 12,208 bytes as removable (hook-development `migration.md` and `scripts/README.md`) and 54,169 bytes in further files as candidates that the auditor did not read in full. Files are paid for only when they are read, so the gain is in fewer wrong turns and less to maintain, not in every session.

## Design
Confirm for each file that no unique fact is lost, move unique facts to the owning SKILL.md, then delete or merge the file. Record each change in NOTICE.

## Acceptance
- [x] Every file in the table was read whole and is gone, merged, or kept for a named fact
- [x] No SKILL.md points to a missing file
- [x] NOTICE lists every deletion

## Approval log

- 2026-12-23T13:09:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T10:07:51+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T11:03:05+0100 — column → ai_review by main-agent@expert-forger.

## Result

By the report of the worker (2026-12-25): For the rows in this stream's folders: deleted agent-creation-system-prompt.md, agent-creation-prompt.md (its request tips moved into agent-development) and plugin-structure/README.md. Cut the invented `tools.*` calls, the Kubernetes guide and the general advice from advanced-plugin.md, the generic style guide from standard-plugin.md and the Best Practices list from component-patterns.md. manifest-reference.md and minimal-plugin.md are kept. Both test_guides_b.NoRedundantFiles tests failed before and pass now; the guide checks of test_bundled still pass, and NOTICE lists the deletions.
It left open: The hook-development and command-development rows of the table were not touched. If another stream deletes hook migration.md or scripts/README.md, the file counts for hook-development in skills/skill-development/references/mistakes-and-layouts.md and the NOTICE list need updating. Audit finding M7 (the Stop hook and prompt hook in standard-plugin.md) is not in these cards and is unchanged.
Not done: the reference files of hook-development and command-development in the table were not read whole for this purpose.
Completed on 2026-12-26 (d7bfdcd). The main agent read the 11 remaining files of the table whole, and frontmatter-reference.md, patterns.md and both SKILL.md files beside them. Removed: hook-development migration.md (which kind of hook to choose stands in SKILL.md; the example of a pattern that misses a variant moved there) and scripts/README.md (its options moved to the two links); command-development README.md (a copy of SKILL.md), documentation-patterns.md (general advice, and shell conditions in a command body that nothing runs), marketplace-considerations.md (five rules moved to SKILL.md), testing-strategies.md (general advice and small scripts that look at the frontmatter markers, the model name and the length of the description: these were dropped, not replaced; the ways to call a command on trial and the text of a refused command moved to SKILL.md), examples/plugin-commands.md (the patterns of plugin-features-reference.md a second time). Kept for a named use and written again, shorter: plugin-features-reference.md (path variables, exact grants, conditional steps), advanced-workflows.md (state, resume, lock), interactive-commands.md (limits of AskUserQuestion, checked against the documentation; the old text showed questions with five and six options), simple-commands.md (six commands, each with another mechanism). The rows of the other folders were done on 2026-12-25. The two guides together went from 209,639 to 90,379 bytes. Beside the table: frontmatter-reference.md called sonnet the default model and showed a YAML error that was none; both corrected.
