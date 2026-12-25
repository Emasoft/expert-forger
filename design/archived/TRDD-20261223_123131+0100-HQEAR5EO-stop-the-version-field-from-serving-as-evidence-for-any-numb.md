---
trdd-id: HQEAR5EO
title: Stop the version field from serving as evidence for any number
column: complete
status: archived
created: 2026-12-23T12:31:31+0100
updated: 2026-12-25T02:51:21+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:31:31+0100
priority: 1
implementation-commits: [eba5849, c662eb8, e6ac01d, 55ff403]
---

# Stop the version field from serving as evidence for any number

## Problem
Severity high. Finding F06 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

high. `version` field is free text and counts as number evidence in merge. digest.py:220, 404
Atom with `"version":"99 and 500ms and 7777"` -> kept; merged `On version 99 set the timeout to 500ms and the cost limit to 7777. <!-- a:.. -->` -> `check-merge` exit 0.
Consequence: any number can be laundered into a reference.

## Design
validate version format and require it to appear in the chunk or source metadata; exclude it from evidence unless the number is used as a version.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:31:31+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T00:01:59+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T00:02:21+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T02:51:21+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the review of 2026-12-25.

## Result

eba5849: the numbers of a version must stand in the section, or in the title, version or date of its source, and they prove only numbers without a unit. The version that the plan covers follows the same rule. Limit: a number without a unit still passes when the version has it, since no script can tell 'version 17' from 'set it to 17' for sure.
With the new rule the 260 statements of the SQLite run (8 with a version) and the 88 of the Chinese run (none with one) were judged again: no version is refused.
c662eb8, after the review: until then nothing compared version_covered of the plan with the run; only its use as evidence for a number with a unit was stopped. Its numbers must now stand in the title, version or date of a source, in the version of a statement, or in the brief.
e6ac01d, after the review: only the year of a date counts as a version, not its month and day. forge-draft and forge-source tell the rule; the third box was ticked before they did.
55ff403, after the review: of the brief only the subject counts, not the audience and the tasks, where numbers such as '500 rows' stand.
The review of 55ff403 had no finding on the code. In short: a number counts as a version when the title, the version or the year of a source, the version of a statement, or the subject gives it.
