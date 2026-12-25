---
trdd-id: 637CTNLD
title: Check all text files for copied passages
column: complete
status: archived
created: 2026-12-23T12:36:08+0100
updated: 2026-12-25T15:49:55+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:36:08+0100
priority: 2
implementation-commits: [d31db0f, 472ffb6, af6adda]
---

# Check all text files for copied passages

## Problem
Severity medium. Finding F39 of the second audit (digest-output.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

medium. Licence check skips files. draft.py:224
60 copied words in .sql, .js, .yaml and references/SOURCES.md -> `copied passages: 0` (control in .md: 1). Nested LICENSE excluded too.

## Design
scan all text files; exclude only root LICENSE and SOURCES.md.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:36:08+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T13:19:42+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T13:20:10+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T13:26:26+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T13:54:24+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T15:49:55+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

d31db0f: every text file of the plugin is compared; only LICENSE and SOURCES.md at the top are left out. Seven places from the reproduction and its neighbours fail on the old code. The two trial plugins on SQLite give the same result as before (0 and 1 passages). Files that are no text are named, not compared; text in a JSON file is compared as it stands there, with its escapes.
Found in review of d31db0f on 2026-12-25: one zero byte in the first 8,192 bytes of a SKILL.md, script or JSON file makes the check skip that file and pass; the code before read such files. And a passage copied into a JSON text is broken up by the escapes for line breaks and quotes.
472ffb6: a file with a text ending is always read, any other unless its bytes say that it is no text; zero bytes are taken out before the comparison, and such a file fails the check with the reason. af6adda: the text is also compared as its reader sees it, with escapes and tags resolved. Before, a page copied into JSON, a string of a script or HTML in lines of a few words gave no finding.
Reviewed on 2026-12-25 after its last code change: nothing found in the code.
