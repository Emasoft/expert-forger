---
trdd-id: J42FTDAM
title: Do not take code for a secret in minified scripts
column: todo
status: tasked
created: 2026-12-25T12:48:35+0100
updated: 2026-12-25T12:48:35+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-25T12:48:35+0100
---

# Do not take code for a secret in minified scripts

## Problem
Found on 2026-12-25 while TRDD-R3O3QTOX was tested on 110 installed plugins. In one file of minified JavaScript (greptile.mjs) the search for secrets named four lines, and none holds a secret.
- `url-password`: a web address or a piece of a pattern, then a colon, then code up to the next @. The "password" holds quotes, brackets or backslashes.
- `assigned`: `accessToken:t.access_token` names a property of an object, not a value.
The same rules redact text of the corpus, so there such a piece of code is replaced in a source.

## Design
A password in a web address holds no quote, bracket, backslash or comma. A value that is a dotted path of names, such as `a.access_token`, is code. Count what changes in the study documents before and after.

## Acceptance
- [ ] The two examples give no finding, and a real password in an address and a real token still do
- [ ] A regression test fails without the fix and passes with it
- [ ] The changes in the study documents were counted and looked at

## Approval log

- 2026-12-25T12:48:35+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
