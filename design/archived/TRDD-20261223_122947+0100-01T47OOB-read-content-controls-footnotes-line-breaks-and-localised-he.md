---
trdd-id: 01T47OOB
title: Read content controls, footnotes, line breaks and localised headings in docx
column: complete
status: archived
created: 2026-12-23T12:29:47+0100
updated: 2026-12-24T17:53:07+0100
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
implementation-commits: [27f9921, 21951c5]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:29:47+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T17:30:45+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T17:31:06+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T17:53:07+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

27f9921: all six cases of the card give their text once and unglued. Headings come from the outline level of the style. Compared with pandoc on its 96 test files (2883 words): missing before 192, now 45, of which 32 are descriptions of pictures that are read but left out of the count. All seven tests fail on the old code.
Beyond the card: numbers and letters of steps, code styles, formulas with powers and fractions, drop caps, picture descriptions, hidden text for the gate, main parts with another name. Left: page headers and footers, comments of reviewers, readings above Japanese characters, roman numerals of lists (written as numbers), embedded files. README names docx as readable already; no document describes details.
21951c5, after the review: paragraphs of a note stand apart, signs of symbol fonts are read or counted, steps show all levels, roman numerals and new starts, and hidden passages are counted in a note. Two long real forms were compared with pandoc: FedRAMP plan 10669 words on both sides, 2 differ; NIST plan 4222 words, none missing, 255 numbers more on our side. Left: numbers of headings, readings above Japanese characters, and what the first note lists except roman numerals. No whole book in Word format has been read.
Last check, 2026-12-24: a whole book, Pride and Prejudice, written as a Word file by pandoc from the epub. 131709 words, none missing except five of a title line.
