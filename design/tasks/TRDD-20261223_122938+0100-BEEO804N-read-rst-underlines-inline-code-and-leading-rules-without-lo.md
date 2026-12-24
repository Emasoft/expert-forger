---
trdd-id: BEEO804N
title: Read RST underlines, inline code and leading rules without losing headings
column: dev
status: tasked
created: 2026-12-23T12:29:38+0100
updated: 2026-12-24T15:00:17+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:38+0100
priority: 1
---

# Read RST underlines, inline code and leading rules without losing headings

## Problem
Severity high. Finding H11 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:10-12,25-58 - heading structure lost
- RST `~~~~~~` underline is read as a code fence: sections Sub/Other/Last disappear, chunks start with inserted `~~~~~~`.
- line "```x``` is inline code." opens a fence never closed: headings B, C lost, fake ``` added.
- file starting with "---" (thematic break, not frontmatter): `# A`, `# B` not headings (heading '').

## Design
backtick fence info may not contain backticks; `~~~` under a text line in .rst is an underline; frontmatter only if a closing --- precedes the first heading and lines look like YAML.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:38+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T15:00:17+0100 — column → dev by main-agent@expert-forger.
