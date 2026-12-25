---
trdd-id: Y9U1EQZ4
title: Name every topic whose confirmation was abandoned
column: complete
status: archived
created: 2026-12-23T17:05:49+0100
updated: 2026-12-25T09:44:16+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T17:05:49+0100
priority: 1
implementation-commits: [97a1a56, 883990e]
---

# Name every topic whose confirmation was abandoned

## Problem
Found in review of fb07aad. After three `bump CONFIRM` the request for official pages stops, although nothing shows that anyone searched, and AUDIT.md gives a reason only for topics accepted by hand. The rule that a verdict may name any firm statement of the topic has no test.

## Design
When the rounds are spent, `status` asks for `accept TOPIC 0 REASON` for each topic that is left. AUDIT.md lists every topic left unconfirmed.

## Acceptance
- [x] Three bare bumps do not reach MERGE without a reason per topic
- [x] AUDIT.md names each topic with its reason
- [x] Tests for a verdict outside the listed eight and for one from another topic

## Approval log

- 2026-12-23T17:05:49+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T04:34:45+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T04:35:38+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T09:44:16+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

97a1a56: after three rounds the stage stays open until each topic that is left has a reason, accept refuses an empty one, and the audit names a topic without one. A script cannot tell whether the reason is true. The two tests on verdicts pass on the old code as well, as expected; each fails when its condition is taken out of the code.
883990e: three bare 'bump SOURCES' no longer end the request for a firm source on a core topic either. Open questions of the map still rest after three rounds without a reason; the audit prints each with what is missing.
Closed on 2026-12-25: the review of its last change named nothing in the code that is still open; the limits above stand.
