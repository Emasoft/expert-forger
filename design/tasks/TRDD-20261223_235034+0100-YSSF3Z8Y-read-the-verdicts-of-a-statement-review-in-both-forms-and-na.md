---
trdd-id: YSSF3Z8Y
title: Read the verdicts of a statement review in both forms and name lines that do not count
column: todo
status: tasked
created: 2026-12-23T23:50:34+0100
updated: 2026-12-23T23:50:34+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T23:50:34+0100
priority: 1
---

# Read the verdicts of a statement review in both forms and name lines that do not count

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

Both readers of statement sheets in the second session wrote `{"atom": id, "verdict": "drop"}`, the form of the packet review, and not `{"block": id, "verdict": "wrong"}`. The ids on a sheet are statement ids, so the mistake is natural. `check-atoms` ignored the lines without a word and asked again for a reader of a sheet that already had an answer beside it. The forger had to find out by reading the files, deleted them and started another reader.

## Design
Take `atom` for `block` and `drop` for `wrong`. Put the exact form of the answer on each sheet, below the heading. When a verdict file leaves blocks of its sheet without a verdict, or holds lines that do not count, say so with the file, the number and the first line. The same for the draft review and the key review.

## Acceptance
- [ ] A sheet answered with atom and drop counts
- [ ] A verdict file that does not count is named with the reason, and never leads to a silent second request
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T23:50:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
