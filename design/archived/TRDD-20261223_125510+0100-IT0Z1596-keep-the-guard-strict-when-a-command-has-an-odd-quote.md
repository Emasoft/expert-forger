---
trdd-id: IT0Z1596
title: Keep the guard strict when a command has an odd quote
column: complete
status: archived
created: 2026-12-23T12:55:10+0100
updated: 2026-12-26T04:02:37+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:10+0100
priority: 2
implementation-commits: [1ad5b99, 79df3ff]
---

# Keep the guard strict when a command has an odd quote

## Problem
Severity medium. Finding G-04 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Unbalanced-quote fallback is much weaker
guard_exec.py:129-132. One apostrophe in a heredoc or comment sends the whole command to a regex covering only `bash|sh|zsh|python|python3|node|perl|ruby|source` directly followed on the line by `forge/.../sources/`.
Allowed: `cat <<EOF > n.txt` / `it` + apostrophe + `s` / `EOF` / `cd forge/pg/sources/s1 && bash x.sh`; same heredoc then `./forge/pg/sources/s1/x.sh`; `python3.12 forge/pg/sources/s1/x.py # don(apostrophe)t`.
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
strip heredoc bodies and comments before lexing; if lexing still fails, deny any command naming a corpus path.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:10+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:42:12+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:42:16+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:37+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: the card's three commands were allowed, and so was an unknown program with an unclosed quote (4 cases of OddQuotes failed). Here-documents and comments are left out while reading. A quote that is never closed refuses every command that names a corpus path; the weak fallback search is gone.
