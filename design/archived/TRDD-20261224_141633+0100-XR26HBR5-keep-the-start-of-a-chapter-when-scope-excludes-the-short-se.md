---
trdd-id: XR26HBR5
title: Keep the start of a chapter when scope excludes the short section before it
column: complete
status: archived
created: 2026-12-24T14:16:33+0100
updated: 2026-12-24T18:54:42+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T14:16:33+0100
implementation-commits: [a4085bf]
---

# Keep the start of a chapter when scope excludes the short section before it

## Problem
Found in TRDD-HN92UDI0 with a real book. `chunk` in ingest.py packs a section below 25% of the limit together with the next one, also over the start of a chapter, and the chunk carries the heading of the first. In the US Army Survival Manual a chunk of 725 tokens is labelled CHAPTER 5 - SHELTERS, and from character 613 on it is chapter 6.

The digest worker sees the heading inside the text. `scope` does not: it works on the label, so `scope "Acknowledg" ...` excludes the first page of chapter 1 with a short acknowledgement before it, and nothing says so. `outline` counts the tokens for the wrong chapter.

## Design
Close a chunk before every heading of the top two levels, or give a chunk all headings that start in it and let scope exclude it only when all of them match.

## Acceptance
- [x] Excluding a short section leaves all text of the next chapter in
- [x] No short section is lost as too small
- [x] A regression test fails without the fix and passes with it

## Approval log

- 2026-12-24T14:16:33+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T17:52:27+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T17:52:59+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T18:54:42+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

a4085bf: chunks keep their borders and ids and list the sections that have text in them; scope takes a chunk only when all are excluded, and says how many stay because of others. outline counts by section. So an excluded short section can stay in: text is kept rather than lost.
Closed after the review of a4085bf, which asked for no change here.
