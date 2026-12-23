---
trdd-id: XR85XWEQ
title: Keep a rejected high-value statement open until it is corrected or given up
column: complete
status: archived
created: 2026-12-23T22:07:40+0100
updated: 2026-12-23T22:42:08+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T22:07:40+0100
priority: 1
implementation-commits: [f4769db]
---

# Keep a rejected high-value statement open until it is corrected or given up

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

`check_atoms` in scripts/forgekit/digest.py takes a rejected line out of the worker's file and writes it to `atoms/<packet>.rejects.jsonl`. At the next check nothing is rejected any more, every chunk still has another result, the packet passes and the rejects file is deleted. The line survives only in `rejected.jsonl`, which no stage asks about. The same happens to a statement that the second reader calls wrong, although skill forge-digest says to have it corrected.
In the trial the sort order of columns in a multi-column index, a high-value statement with a mismatched quote, was lost this way. The forger noticed it and put it back by hand.

## Design
Keep DIGEST open while a rejected line of high value has neither a corrected statement for the same chunk nor a recorded decision to give it up with a reason. Lines of lower value stay a notice. List given-up lines in the audit.

## Acceptance
- [x] A high-value line that was rejected once keeps the check open at the second run
- [x] A recorded decision with a reason closes it, and the audit lists it
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T22:07:40+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T22:15:08+0100 — column → dev by main-agent@expert-forger.
- 2026-12-23T22:42:08+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).
