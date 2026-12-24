---
trdd-id: HSTAX4W4
title: Find skills outside the usual folders with lokii when it is there
column: complete
status: archived
created: 2026-12-24T19:17:46+0100
updated: 2026-12-24T21:38:43+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T19:17:46+0100
implementation-commits: [b1cf936, 5ea0155, c3d0072, 38810cb]
---

# Find skills outside the usual folders with lokii when it is there

## Problem
User, 2026-12-24 (verbatim): "to find the skill.md files installed in the system, you can use a faster method than the find command. i installed this lokii fast file searcher. it is very fast and should not be heavy like the find command. use it instead of find if detected. look the instructions for the cli usage here: https://github.com/huangy7/lokii"

discover-local walks seven known folders and calls no find. Skills anywhere else on the disk are not found.

## Design
If lokii is on PATH, ask it for each search word together with SKILL.md in the path. Never search the whole disk in another way. Measured on 2026-12-24: 0.05 to 0.4 s for one question; it gives 500 files at most and does not say so, whatever the limit; without its app it exits with 2. So the output says when an answer was cut or missing. The usual folders are still walked: an index can lack a folder, and 3803 skills there are more than one answer holds.

## Acceptance
- [x] A skill outside the usual folders is found, a copy of a known one is not listed twice
- [x] Without lokii, or without an answer, the usual folders are searched and the output says so
- [x] An answer that was cut is named
- [x] A regression test fails without the change and passes with it
- [x] README and skill say what the code now does

## Approval log

- 2026-12-24T19:17:46+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T19:47:39+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T19:48:06+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-24T21:38:43+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

b1cf936, 5ea0155: lokii is asked for each word when it is installed and no folder is named. All of 132 skills known to be on disk were in its index. The first try took 7 minutes, because the licence of 211 hits was searched in a folder with 316538 names; now 15 s with a load of about 200 on the machine, most of it the walk through the usual folders. A skill whose path holds none of the words is not found outside them.
c3d0072, after the review: installed skills first, at least ten others below a line of their own, each name once; words without an answer are named; the question is in lower case, because one capital makes lokii look at the case of every letter. Tried with the question of the plugin on 120 known skills outside the usual folders: 117 found, one answer cut at 500, two test fixtures of a repository not in the index. A new skill was in the index after half a second. One search on 2026-12-24 hit a limit of 60 s after its output was complete, at a load of 300; the cause is unknown, ten others took 11 to 22 s.
38810cb, after the review: only a listed skill hides one of the same name, and the paths of the hidden ones are given. The sample was repeated in four folder trees without anything from the usual folders: 98 of 99 known skills found, one answer cut at 500.
Closed after the review. Of the four folder trees of the last sample three were new and one was used before.
