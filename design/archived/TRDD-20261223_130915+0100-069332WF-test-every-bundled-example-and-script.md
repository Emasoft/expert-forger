---
trdd-id: 069332WF
title: Test every bundled example and script
column: complete
status: archived
created: 2026-12-23T13:09:15+0100
updated: 2026-12-25T09:43:30+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T13:09:15+0100
priority: 1
implementation-commits: [be4e0e2, 56ae47f]
---

# Test every bundled example and script

## Problem
The bundled scripts and examples had wrong verdicts, unparseable templates and invented syntax, and no test covers them. The earlier refresh changed them without running them all.

## Design
Add tests that run each script on one good and one bad input, parse the frontmatter of each template, and send each example hook a real input.

## Acceptance
- [x] Each script and each example hook runs in the tests
- [x] A template with invalid YAML fails the tests

## Approval log

- 2026-12-23T13:09:15+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T02:51:47+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T02:52:11+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T09:43:30+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

be4e0e2: the tests run the eight bundled scripts and example hooks on good and bad input, and parse 206 frontmatter templates, the JSON examples and 50 script examples. The snippets of a few lines in the guides are parsed at most, not run. One run of the tests with bash 3.2 on a very busy machine gave no result within 150 s; three later runs passed in 11 s, and the cause is not known.
56ae47f, after the review: the test now fails for a bundled script that is not in its table, and each row runs its script. The message of be4e0e2 is wrong where it says what was tested before: 6 of the 8 scripts had no test. bash 3.2 ran these tests only, not the whole suite. The check for unquoted variables in hook-linter.sh needs shellcheck and is left out without it.
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.
