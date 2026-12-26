---
trdd-id: G0RBMVCK
title: Remove the quadratic patterns for headings and comments
column: complete
status: archived
created: 2026-12-23T12:30:46+0100
updated: 2026-12-26T03:49:05+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:30:46+0100
priority: 3
implementation-commits: [e461b24, d26c19f]
---

# Remove the quadratic patterns for headings and comments

## Problem
Severity low. Finding L2 of the second audit (ingest.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED ingest.py:11 quadratic-or-worse: heading line with N spaces: 10k 4.1 s, 20k 35.5 s, 40k 245.5 s. gate.py:6 unclosed `<!--` x2000/4000/8000: 1.0/3.0/12.8 s. (40 MB plain text: 10.4 s, fine.)
Finding C-01 of the security audit adds: 100 KB of open comment signs take 134 s, 100 KB of repeated curl on one line 181 s, 80 KB of spaces in a pre block 106 s, 80 KB of < signs 18 s (gate.py:6 and :19, convert.py:91 and :198-203). There is no time or size limit per file below 200 MB. Wanted: linear scans and a size limit for text files.

## Design
See the problem.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:30:46+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:34:40+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:34:46+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T03:49:05+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): The heading-with-spaces, open-comment and curl cases of the card were already fast. Measured still slow: spaces in a pre block (12 s at 80 KB), eyJ- runs, rm -rrr, subtitle '<', long heading lines, comment signs in an epub. All made linear or bounded; text files over 50 MB are a gap. test_read.HostileSizes failed before (48 s and 23 s CPU) and passes.
It left open: 50 MB and the 4000-character bound on the first part of a JWT are my choices.
d26c19f: open comment signs still cost over 10 seconds for 1 MB, because each looked 20,000 characters ahead. The end is looked for once now. 21 kinds of hostile text of 250 KB were tried: each took under 0.8 seconds in gate and chunker. The 7,076 study documents give the same text as before.
Measured again on 2026-12-26 at 250 KB and 1 MB: 25 hostile texts, each through the gate (as Markdown and as other text), the chunker and the HTML reader. All 100 grow by about four times for four times the size; the slowest takes 2.6 seconds of processor time for 1 MB. A quadratic pattern run as a control grew 16 times. The review of the last code change found nothing in the code.
