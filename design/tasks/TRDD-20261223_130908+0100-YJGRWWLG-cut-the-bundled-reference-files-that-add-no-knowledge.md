---
trdd-id: YJGRWWLG
title: Cut the bundled reference files that add no knowledge
column: dev
status: tasked
created: 2026-12-23T13:09:08+0100
updated: 2026-12-26T10:07:51+0100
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
implementation-commits: [8317630]
---

# Cut the bundled reference files that add no knowledge

## Problem
The bundled skills are the largest text of the plugin. The second audit (bundled-skills.md, table Token savings) marks 12,208 bytes as removable (hook-development `migration.md` and `scripts/README.md`) and 54,169 bytes in further files as candidates that the auditor did not read in full. Files are paid for only when they are read, so the gain is in fewer wrong turns and less to maintain, not in every session.

## Design
Confirm for each file that no unique fact is lost, move unique facts to the owning SKILL.md, then delete or merge the file. Record each change in NOTICE.

## Acceptance
- [ ] Every file in the table was read whole and is gone, merged, or kept for a named fact
- [ ] No SKILL.md points to a missing file
- [ ] NOTICE lists every deletion

## Approval log

- 2026-12-23T13:09:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T10:07:51+0100 — column → dev by main-agent@expert-forger.

## Result

By the report of the worker (2026-12-25): For the rows in this stream's folders: deleted agent-creation-system-prompt.md, agent-creation-prompt.md (its request tips moved into agent-development) and plugin-structure/README.md. Cut the invented `tools.*` calls, the Kubernetes guide and the general advice from advanced-plugin.md, the generic style guide from standard-plugin.md and the Best Practices list from component-patterns.md. manifest-reference.md and minimal-plugin.md are kept. Both test_guides_b.NoRedundantFiles tests failed before and pass now; the guide checks of test_bundled still pass, and NOTICE lists the deletions.
It left open: The hook-development and command-development rows of the table were not touched. If another stream deletes hook migration.md or scripts/README.md, the file counts for hook-development in skills/skill-development/references/mistakes-and-layouts.md and the NOTICE list need updating. Audit finding M7 (the Stop hook and prompt hook in standard-plugin.md) is not in these cards and is unchanged.
Not done: the reference files of hook-development and command-development in the table were not read whole for this purpose.
