---
trdd-id: M65LOZY0
title: Match licences exactly instead of by a word inside the text
column: complete
status: archived
created: 2026-12-23T12:28:01+0100
updated: 2026-12-23T13:53:54+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:28:01+0100
priority: 1
implementation-commits: [ae00588]
---

# Match licences exactly instead of by a word inside the text

## Problem
Severity high. Finding H5 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:64,78-85 - other false "verbatim"
- reuse_mode: "Not public domain. All rights reserved." -> verbatim; "All rights reserved; each file has its own terms" -> verbatim; "Proprietary - nur mit Genehmigung" -> verbatim; "Apache 2.0 with Commons Clause, non-commercial only" -> verbatim.
- books/a/x.pdf under a project with MIT LICENSE -> ('MIT','verbatim'): a purchased book inherits a parent folder's licence.
- LICENSE "All rights reserved. Proprietary.\nBundled parts are under the Apache License." -> ('Apache-2.0','verbatim').
- SKILL.md with BOM and `license: Proprietary` under MIT root -> ('MIT','verbatim') (frontmatter() needs startswith("---"); line 74 reads utf-8, not utf-8-sig).
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
match whole SPDX-like ids, not substrings; "all rights reserved/proprietary" wins; never inherit a parent LICENSE for pdf/epub/docx; read utf-8-sig.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:28:01+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T13:53:51+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T13:53:54+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
