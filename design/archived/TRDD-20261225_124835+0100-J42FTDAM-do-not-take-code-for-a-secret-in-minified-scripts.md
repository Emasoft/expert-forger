---
trdd-id: J42FTDAM
title: Do not take code for a secret in minified scripts
column: complete
status: archived
created: 2026-12-25T12:48:35+0100
updated: 2026-12-26T04:10:05+0100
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
implementation-commits: [e461b24]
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
- [x] The two examples give no finding, and a real password in an address and a real token still do
- [x] A regression test fails without the fix and passes with it
- [x] The changes in the study documents were counted and looked at

## Approval log

- 2026-12-25T12:48:35+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:44:03+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:44:09+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:10:05+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): A password in a URL may hold no quote, bracket, backslash or comma; an unquoted dotted property path is code. test_read.MinifiedCode failed before (url-password on code) and passes. Old and new compared on installed plugins (3321 files, the scan hit its time limit): one finding lost, a regular expression.
It left open: The first J42FTDAM snapshot holds a test literal that validate flags as a secret; the second J42FTDAM snapshot splits it, so a secret hook may refuse the first state on its own.
Repaired after an independent review: url-password. Reproduced: the old code found all five passwords (comma, parentheses, braces, ', brackets), the uncommitted code found none. Changed in gate.py: the password may hold those signs again. The code false positives are now stopped at the user name (no quote or bracket there) and by refusing a password that is digits followed by ' (a port ending a string). A value that is only {name} is a placeholder, because validate then flagged a template slot in my own test file. (shortened)
The gate of before and of now were run on all 7,076 study documents: 38 give another text. The 14 largest changes were looked at, all of them hidden comments that are left out now (AZG9155E). The other 24 were only counted.
Correction: all 38 changed study documents have been looked at now. Each lost only comments that no reader sees.
