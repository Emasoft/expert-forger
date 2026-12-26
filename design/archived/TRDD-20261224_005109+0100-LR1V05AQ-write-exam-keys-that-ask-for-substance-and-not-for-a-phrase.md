---
trdd-id: LR1V05AQ
title: Write exam keys that ask for substance and not for a phrase
column: complete
status: archived
created: 2026-12-24T00:51:09+0100
updated: 2026-12-26T10:07:44+0100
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
implementation-commits: [0ca4f4a, 1cb95d8, fcc871a, f64e53f]
---

# Write exam keys that ask for substance and not for a phrase

## Problem
Found in the trial forge of TRDD-YXVEHBNH on 2026-12-23 (SQLite performance, plugin's own agents).

In the SQLite trial the graders split on three answers of the baseline. Two failed for lack of a phrase. One said that the text of a query plan is no stable interface and that tests must not compare it, and failed because it did not say that the output is meant for interactive debugging. One said why OR cannot use the second column of an index and gave the right new index, and failed because it did not say that such an index serves only terms connected by AND. Both failures count as wins of the plugin, two of five in all. Keys written from the statements of the corpus favour whoever has read the corpus.

## Design
The examiner writes a `must` point only for what changes the advice or the action, not for a reason or a wording of the source. The key review asks for each point: would a correct expert who never read this source say it? Points that fail this become optional and are not graded.

## Acceptance
- [x] The agent files for examiner and key review hold this rule with an example
- [x] The two keys above are rewritten by the rule, and an answer like the ones above passes
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T00:51:09+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T10:50:55+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T11:27:55+0100 — column → todo by main-agent@expert-forger.
- 2026-12-26T08:19:18+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T09:17:11+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T10:07:44+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Notes

- 2026-12-24: first design failed. A field `without` (what the user does wrong if the point is missing) was committed in 714504f; two key readers accepted both phrase keys all the same, and the examiner wrote both phrase points again with invented costs. Second design: a reader sees no source, but the question and an answer that holds all points but one, and judges what the gap does to the user. First run on 26 points: two haiku readers agreed on all, caught the phrases (3 points, but only 2 different ones, and the text described their kind) and refused 2 of 15 points expected as needed; sonnet refused 10 of 15. A second run on another field with a neutral text decides.
- 2026-12-24: pass mark for the second run, set before its verdicts were opened: each reader catches at least 3 of the 4 natural phrase points and refuses at most 3 of the 20 needed ones. The 5 planted points are easy and reported apart; 16 points can be argued and do not count.
- 2026-12-24: second run missed its mark. Both readers caught 4 of 4 natural phrase points and 5 of 5 plants, but each refused 4 of 20 needed ones: alternatives (COPY beside batched inserts), and it called 13 of 16 arguable points extra, among them causes that the user had asked for.
- 2026-12-24: third and last run, marks set before the start. A point falls only if both readers call it extra; the text says that a cause the person asked for is needed. Passed if all 3 original phrase points fall, at least 2 of 3 other natural reasons fall, and at most 2 needed points fall. Otherwise the method is dropped.
- 2026-12-24: the marks of the second run were written after it had ended and its totals (20 and 19 needed) had been shown, but before single verdicts were read. The 3 original phrase points are 2 different ones, one asked twice. The third text also said that a reader who hesitates answers needed.
- 2026-12-24: third run failed. All 3 original and 3 of 3 other phrase points fell, but also 3 of 27 needed points (2 allowed), or 4 of 29 with the alternatives counted. The method is not used to remove points, and the field `without` is taken out again. With a neutral text both readers caught all 10 natural phrase points of the two runs, so they can find such points but not decide. Open design: grade as before, then let such readers mark the points, and have the score and the audit say how many wins rest on marked points only. Nothing is removed, so a wrong mark costs a remark and no point. Only the writing rule in forge-examiner stands now; its effect is not shown.

## Result

By the report of the worker (2026-12-25): Reproduced: a wrongly shaped `optional` was accepted, the key-review packet did not ask about an outside expert, and the examiner examples had no `optional`; the three tests in test_arms.Substance failed before. Keys now take an `optional` list that is never graded, and a point in both `must` and `optional` is refused. The examiner has the rule with the query-plan example. The key-review packet asks the question, and an `ok` verdict with `reason: extra: ...` shows as a note in `exam-check`; the point is still graded. The two trial questions are in the test with rewritten keys. Leaving the phrase out of the graded block already held before the change, since unknown fields were ignored. Last runs: test_arms with Outside, Platform and Malformed OK (37 tests); before the final `.gitignore` change also Exam, FieldExam and Record OK (99 tests); Practice OK. `validate --strict` exit 0. (shortened)
It left open: The card's Design says failed points become optional, but its later Notes dropped removal by readers after three failed trials, so no reader verdict moves a point. The marks reach `exam-check` only, not the score or the audit. No model ran, so no test shows a grader passing an answer like the two trial ones. agents/forge-verifier.md still needs the rule (see docs).
Not done: no grader has passed an answer like the two of the trial, and marked points do not reach the score or the audit yet. No model was run.
Completed on 2026-12-26 (1cb95d8). The score and the audit now name the questions won whose key holds a point that its reader marked, and what is left of the gain when these wins are taken for draws; no verdict changes. The two keys of the trial, as rewritten in test_arms.TRIAL, were tried with two blind Haiku graders that followed agents/forge-grader.md (started as plain workers, not from the loaded plugin): two answers written in the trial that lack the phrases pass under the new keys and fail under the old ones, for the phrase alone, and two wrong answers fail. Both graders agreed on all six blocks. That is one sample; how often examiners still write such points was not measured. Sheet and verdicts: reports_dev/forge-exam/substance/ (not in git). 650 of 650 tests pass on 1cb95d8 with Python 3.15 and 3.9.
Correction, 2026-12-26: the two answers graded first (reports_dev/forge-exam/substance/) were later answers of the expert, not the disputed ones of the baseline; the file with the expected verdicts also lay beside the sheet, though neither grader opened it. The disputed answers were found in the transcript of the trial (scripts_dev/trial-sqlite-2, agent abe409a23b2af8249: told to open the sheet only, and it did) and graded again. Three blind Haiku graders, each with the rules of agents/forge-grader.md in its prompt. Grader 2 passed both answers under the new keys and failed both under the old ones, for the phrase alone. Grader 1 did the same but for the index answer, which it first failed under the new key too, for the point that stands only in the old key; the review of the harness then told it the right verdict, so its corrected pass does not count. That sheet held two keys for one question, which a sheet of exam-grade never does. Grader 3 decided, on a sheet with the new keys only: both answers pass, both wrong answers fail. Cost of the five graders: about 427,000 tokens as reported by the harness, nearly all of it the fixed context of a worker. A mark never turns a pass into a fail: the score only says what is left of the gain.
