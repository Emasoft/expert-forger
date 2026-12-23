---
trdd-id: IT0Z1596
title: Keep the guard strict when a command has an odd quote
column: todo
status: tasked
created: 2026-12-23T12:55:10+0100
updated: 2026-12-23T12:55:10+0100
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
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:10+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
