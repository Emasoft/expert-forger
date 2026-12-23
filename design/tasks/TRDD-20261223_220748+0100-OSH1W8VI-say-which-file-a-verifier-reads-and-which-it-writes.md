---
trdd-id: OSH1W8VI
title: Say which file a verifier reads and which it writes
column: dev
status: tasked
created: 2026-12-23T22:07:48+0100
updated: 2026-12-24T00:05:38+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T22:07:48+0100
priority: 2
implementation-commits: [96b4a58]
---

# Say which file a verifier reads and which it writes

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

A `forge-verifier` started for a statement review gets two paths without labels. In the trial all four such readers first opened the file they had to write. One never wrote it and answered that no output path was given; the forger had to start another. One called a statement wrong because the output file did not exist, and changed that later.

## Design
Label the two paths in the text of the skill and in the agent file (read this, write this, it may not exist yet). Say that a missing output file is normal and says nothing about a statement. The forger labelled them for the draft review.

## Acceptance
- [ ] The skills give the exact words to start each worker with, with both paths labelled
- [ ] Two live readers finish a statement review without asking for a path
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T22:07:48+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T23:15:34+0100 — column → dev by main-agent@expert-forger.

## Notes

- Still to do after the trial run: label the files in the key review message (exam.py) and in the text of forge-digest and forge-verify. Until then the first criterion is open.
- Second session of the trial: two readers got labelled paths. Both found and wrote their file without asking, but both used the wrong form of answer (TRDD-YSSF3Z8Y). Criterion 2 is about the path only, so it is met; the form is another card.
