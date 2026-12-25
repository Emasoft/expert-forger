---
trdd-id: JN25MDP3
title: Close the lead-in exception in merged topics
column: complete
status: archived
created: 2026-12-23T14:05:39+0100
updated: 2026-12-25T09:44:05+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T14:05:39+0100
priority: 1
implementation-commits: [d74b26c]
---

# Close the lead-in exception in merged topics

## Problem
Found in review of 7738366. `check-merge` accepts an unmarked line of up to 25 words that ends in a colon or is bold. Its numbers are checked, its meaning is not: a bold order such as 'Restart the server often' passes above a cited block. forge-merger names only the colon case.

## Design
Bold labels: at most 6 words. Lead-ins with an order or an absolute word need a mark. State both exceptions in forge-merger.

## Acceptance
- [x] The bold order above fails
- [x] forge-merger and the check name the same exceptions

## Approval log

- 2026-12-23T14:05:39+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T04:34:40+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T04:35:32+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T09:44:05+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

d74b26c: a line with a colon may have 12 words and a bold one 6. Neither may hold a word such as not, never, only or often that its block and statements lack, and a bold label must share a word with its block. Headings are compared with the statements of the file for the same words. A test compares the two limits with the text of forge-merger.
Measured on the merged topics of the trials: 4 of 32 such lines are refused, and none of 143 headings. Three are too long and make claims of their own; the fourth, 'Count connections in each state:', is harmless and falls for the word each. The message of d74b26c says three, which is wrong. Not seen by the rule: a plain order with a colon, such as 'Restart the server:'. No model has merged a topic under the new rule yet.
Also not seen: a bold order of two content words, such as '**Restart the server**', a bold line that shares one word with its block, a heading whose strong word stands in any statement of the file, and a heading without a strong word. The limits of 12 and 6 words were chosen from the same 32 lines on which the rule was measured, so on another subject more harmless lines may be refused.
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.
