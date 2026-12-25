---
trdd-id: H3DMLHDZ
title: Track every stage by the content of its inputs
column: complete
status: archived
created: 2026-12-23T12:56:20+0100
updated: 2026-12-25T02:07:04+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:56:20+0100
priority: 1
implementation-commits: [ad8ad43, 184ecad, 95138ad, 4050115]
---

# Track every stage by the content of its inputs

## Problem
Stage status, check results, exam validity and audit age are all judged by file times or by nothing. This one weakness causes findings F03, F15, F19, F20, F26 and F34 of the second audit.

## Design
Write one manifest per stage with the hashes of its inputs and its result. `status`, `audit` and `exam-score` compare hashes. The six cards for these findings become test cases of this one.
Finish this card before TRDD-VCA1AXOK, TRDD-14FQRB1Y, TRDD-7PZB8CUL, TRDD-OOA1EYA0, TRDD-DVBDN7CL and TRDD-FO5ECHR5: their fixes follow from it.

## Acceptance
- [x] No stage decision uses a file time
- [x] The reproductions of F03, F15, F19, F20, F26 and F34 give the right status

## Approval log

- 2026-12-23T12:56:20+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:05:24+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:05:37+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T02:07:04+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the review of 2026-12-25.

## Result

ad8ad43: state.py stores a hash of what each check looked at in checks.jsonl, and made.json what INGEST, TOPICS, EXAM, PRACTICE and AUDIT were made from. F03 and F26 were fixed before (829ba88) and their tests still pass; F15, F19, F20 and F34 have tests in the class Record, which fail on the code before. One file time is left, outside the stages: exam-score refuses a result file of 'claude plugin eval' that is older than the hand-out, because that file comes from outside.
Runs of earlier versions have no such record: their stages from INGEST on open again, and the audit says that the earlier version did not record what a check looked at. Seen on a copy of the finished SQLite run.
184ecad, after the review: the list of files in ad8ad43 was incomplete, so an old pass could still outlive a change, for example that of exam-check after a change of the statements. All tests now record which files a check opens and fail when the list lacks one. As a trial four names were taken out of the list, one at a time, and the tests failed each time. What the tests do not make a check open, or what it only looks for without opening, is not seen.
Correction: the first case of F20 (merged text changed, a skill file touched) already gave the right status before ad8ad43, because check-draft compares the plugin with merged/. The tests that fail on the code before are those of F15, F19, F34 and the second case of F20, the plan: a new description was noticed before, in the agent file, but nothing compared plugin.json, README.md and SOURCES.md. AUDIT.md and the exam cases, which audit writes last, open no check again; forge-verify runs check-plugin once more after it.
95138ad and 4050115, after the review: the test of the list compares whole names, and AUDIT stays open while the result of a check does not count. Not watched by that test: validate, the skill scanner and the steering check, which look at the plugin only. A later change of answers or grades, or of the statements and pages behind the keys, does not end a score; a change of a key does.
4050115 also changed the stage that the closed card TRDD-FO5ECHR5 is about: AUDIT now stays open while a check is out of date. The review of 2026-12-25 looked at it here.
