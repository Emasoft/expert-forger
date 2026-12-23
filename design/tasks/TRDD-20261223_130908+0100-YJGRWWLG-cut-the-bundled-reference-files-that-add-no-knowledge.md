---
trdd-id: YJGRWWLG
title: Cut the bundled reference files that add no knowledge
column: todo
status: tasked
created: 2026-12-23T13:09:08+0100
updated: 2026-12-23T13:09:08+0100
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
