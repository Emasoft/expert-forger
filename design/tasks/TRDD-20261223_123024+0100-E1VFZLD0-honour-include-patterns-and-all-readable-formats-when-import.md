---
trdd-id: E1VFZLD0
title: Honour include patterns and all readable formats when importing from GitHub
column: todo
status: tasked
created: 2026-12-23T12:30:24+0100
updated: 2026-12-23T12:30:24+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:24+0100
priority: 2
---

# Honour include patterns and all readable formats when importing from GitHub

## Problem
Severity medium. Finding M10 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED sources.py:90-94,360 - add-github selection
- `--include "*.py"` with `--path skills/closed` -> ignored, 3 md/txt files copied.
- `--include "docs/**/*.md"` -> only docs/deep/b.md, not docs/a.md.
- whole repo: .pptx, .vtt, .xhtml (also .rtf .odt .tex .org .srt per DOC_EXT) dropped with no note, although convert reads them.

## Design
apply include always; document/implement `**`; align DOC_EXT with convert.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:24+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
