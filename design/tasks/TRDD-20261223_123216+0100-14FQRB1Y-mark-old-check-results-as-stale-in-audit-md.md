---
trdd-id: 14FQRB1Y
title: Mark old check results as stale in AUDIT.md
column: todo
status: tasked
created: 2026-12-23T12:32:16+0100
updated: 2026-12-23T12:32:16+0100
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
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:32:16+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
