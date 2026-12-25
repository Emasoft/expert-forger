---
trdd-id: 14FQRB1Y
title: Mark old check results as stale in AUDIT.md
column: complete
status: archived
created: 2026-12-23T12:32:16+0100
updated: 2026-12-25T01:07:21+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:32:16+0100
priority: 1
npt: []
implementation-commits: [ad8ad43, 184ecad]
---

# Mark old check results as stale in AUDIT.md

## Problem
Severity high. Finding F15 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. AUDIT.md reports stale check results as current. audit.py:161
(a) After check-plugin, overwrite a reference with a fake AWS key + `TODO-FORGE`; `audit` -> `validate --strict | 0 | PASS`. (b) Replace merged/vacuum.md with unknown atom id and `0.77`, `assemble`, `audit` -> `check-merge (nothing lost) | 0 | ... ok` although status shows `[ ] MERGE`. Only gap: "changed after its exam". forge-verify/SKILL.md step 4 also runs `audit` before the last `check-plugin`.
Consequence: AUDIT.md claims checks passed on content they never saw.

## Design
store a content hash of checked inputs with each check; audit prints STALE and a gap (or reruns the checks).

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:02:25+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:02:42+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:21+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

ad8ad43, by TRDD-H3DMLHDZ: a result whose files differ now is shown as STALE with the reason, and is a gap.
184ecad, after the review: exam-check, check-atoms, check-merge and check-draft did not name all the files they read, so their old results could still pass for current ones.
