---
trdd-id: LR1V05AQ
title: Write exam keys that ask for substance and not for a phrase
column: dev
status: tasked
created: 2026-12-24T00:51:09+0100
updated: 2026-12-24T11:18:24+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T00:51:09+0100
priority: 1
---

# Write exam keys that ask for substance and not for a phrase

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

In the SQLite trial the graders split on three answers of the baseline. Two failed for lack of a phrase. One said that the text of a query plan is no stable interface and that tests must not compare it, and failed because it did not say that the output is meant for interactive debugging. One said why OR cannot use the second column of an index and gave the right new index, and failed because it did not say that such an index serves only terms connected by AND. Both failures count as wins of the plugin, two of five in all. Keys written from the statements of the corpus favour whoever has read the corpus.

## Design
The examiner writes a `must` point only for what changes the advice or the action, not for a reason or a wording of the source. The key review asks for each point: would a correct expert who never read this source say it? Points that fail this become optional and are not graded.

## Acceptance
- [ ] The agent files for examiner and key review hold this rule with an example
- [ ] The two keys above are rewritten by the rule, and an answer like the ones above passes
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T00:51:09+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T10:50:55+0100 — column → dev by main-agent@expert-forger.

## Notes

- 2026-12-24: first design failed. A field `without` (what the user does wrong if the point is missing) was committed in 714504f; two key readers accepted both phrase keys all the same, and the examiner wrote both phrase points again with invented costs. Second design: a reader sees no source, but the question and an answer that holds all points but one, and judges what the gap does to the user. First run on 26 points: two haiku readers agreed on all, caught the phrases (3 points, but only 2 different ones, and the text described their kind) and refused 2 of 15 points expected as needed; sonnet refused 10 of 15. A second run on another field with a neutral text decides.
- 2026-12-24: pass mark for the second run, set before its verdicts were opened: each reader catches at least 3 of the 4 natural phrase points and refuses at most 3 of the 20 needed ones. The 5 planted points are easy and reported apart; 16 points can be argued and do not count.
- 2026-12-24: second run missed its mark. Both readers caught 4 of 4 natural phrase points and 5 of 5 plants, but each refused 4 of 20 needed ones: alternatives (COPY beside batched inserts), and it called 13 of 16 arguable points extra, among them causes that the user had asked for.
- 2026-12-24: third and last run, marks set before the start. A point falls only if both readers call it extra; the text says that a cause the person asked for is needed. Passed if all 3 original phrase points fall, at least 2 of 3 other natural reasons fall, and at most 2 needed points fall. Otherwise the method is dropped.
