---
trdd-id: 01T47OOB
title: Read content controls, footnotes, line breaks and localised headings in docx
column: todo
status: tasked
created: 2026-12-23T12:29:47+0100
updated: 2026-12-23T12:29:47+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:29:47+0100
priority: 1
---

# Read content controls, footnotes, line breaks and localised headings in docx

## Problem
Severity high. Finding H13 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED convert.py:145-168 - docx silent loss/corruption
- body-level `w:sdt` (content controls, TOC, forms) skipped: "before","after" only.
- `w:br` -> "line oneline two".
- two paragraphs in one cell -> "| firstsecond |".
- footnotes.xml never read: -> 'claim'.
- AlternateContent textbox -> "BOXEDBOXED".
- headings by style "Ttulo1" (Spanish) or "1" (CJK Word) -> plain text.

## Design
recurse into sdt, map br to newline, join cell paragraphs with space, read foot/endnotes, drop mc:Fallback, resolve heading level via styles.xml outlineLvl.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:47+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
