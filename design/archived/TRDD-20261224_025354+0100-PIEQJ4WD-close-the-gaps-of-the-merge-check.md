---
trdd-id: PIEQJ4WD
title: Close the gaps of the merge check
column: complete
status: archived
created: 2026-12-24T02:53:54+0100
updated: 2026-12-24T02:58:10+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T02:53:54+0100
priority: 1
implementation-commits: [3e67d94]
---

# Close the gaps of the merge check

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

Follow-up of TRDD-SXB62QZI and TRDD-Z9GUO0NA, found in review. One sentence with the usual words of a topic can carry many ids. A duplicate may point at a statement that only another topic cites, so a reference can lack it. A drop as doubtful is invisible in the audit when its value is not high.
Correction to TRDD-Z9GUO0NA: the pair on max_connections in the PostgreSQL trial is no contradiction. The same topic says to keep the number at 100-200 and not at the theoretical maximum, which the formula gives. It needs a reason, no more. Correction to commit de97d19: not "at most two" of five statements were overruled, a reader found three reasons defensible.

## Design
At least 4 words for each statement in a passage that cites three or more: the lowest of 110 honest passages has 5.8. A duplicate must be cited in the same topic. The audit names every doubtful drop.

## Acceptance
- [x] One topical sentence with ten ids is refused
- [x] A duplicate of a statement of another topic is refused
- [x] A doubtful drop of medium value stands in the audit
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T02:53:54+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T02:58:10+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column todo).
