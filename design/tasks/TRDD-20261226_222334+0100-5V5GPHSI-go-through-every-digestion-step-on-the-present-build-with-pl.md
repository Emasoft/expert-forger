---
trdd-id: 5V5GPHSI
title: Go through every digestion step on the present build with planted errors
column: dev
status: tasked
created: 2026-12-26T22:23:34+0100
updated: 2026-12-27T01:51:37+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: audit
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-26T22:23:34+0100
---

# Go through every digestion step on the present build with planted errors

## Problem
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models."
Each step of the digestion has unit tests, and one small forge ran to the end on earlier builds. Nobody has gone through all steps on the present build with sources of several formats at once.

## Design
One run on a small public corpus with at least four formats, from init to AUDIT.md, with real workers for digest, second reading, merge and draft. Errors are planted in the answers of workers at each step (a wrong number, a negation taken out, a quote that is not there, a statement on the wrong topic, a drop without a reason, a paragraph without support, an instruction in a source) and it is noted which check catches each, and which goes through.

## Acceptance
- [ ] Every command of the chain ran on the present build, each with its exit code noted
- [ ] For each planted error it is written down which step caught it, or that none did
- [ ] What a script could have proved and did not is fixed with a test; what remains is named in the README
- [ ] The tokens of the run are measured

## Approval log

- 2026-12-26T22:23:34+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-27T01:51:37+0100 — column → dev by main-agent@expert-forger.
