---
trdd-id: UXOYTUN4
title: Allow only reading commands on corpus paths instead of listing forbidden ones
column: todo
status: tasked
created: 2026-12-23T12:55:06+0100
updated: 2026-12-23T12:55:06+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:06+0100
priority: 2
---

# Allow only reading commands on corpus paths instead of listing forbidden ones

## Problem
Severity medium. Finding G-03 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Other ordinary forms that run corpus code
guard_exec.py:18, :52, :57-90.
All allowed from cwd=W (S = forge/pg/sources/s1):
- wrapper with its own argument: `timeout 30s bash S/x.sh`, `sudo -u me bash S/x.sh`
- variables/loops: `D=S; bash $D/x.sh`, `for f in S/*.sh; do bash "$f"; done`, `find S -name x.sh -exec bash {} \;`, `find S ... | while read f; do bash "$f"; done`
- `if bash S/x.sh; then :; fi`, `while bash S/x.sh; do :; done`, `pushd S && bash x.sh`
- content, not path: `bash -c "$(cat S/x.sh)"`, `eval "$(cat S/x.sh)"`, `source <(cat S/x.sh)`, `bash <(cat S/x.sh)`, `base64 -d S/x.b64 | python3`
- redirects: `python3 - < S/x.py`, `bash - < S/x.sh`, `< S/x.sh bash`
- copy then run: `cp S/x.sh /tmp/x.sh && bash /tmp/x.sh`, `cat S/x.sh > t.sh; bash t.sh`
- runners not listed: `pytest S`, `python3 -m pytest S`, `python3 -m runpy S/x.py`, `uvx pytest S`, `deno run S/x.ts`, `bun run S/x.ts`, `npx tsx S/x.ts`, `just -f S/justfile`, `awk -f S/x.awk`, `composer install -d S`, `xcrun swift S/x.swift`, `open S/x.command`
- `ln -s S link && bash link/x.sh` (hook sees text, not the filesystem), `FORGE/pg/Sources/s1/x.sh` (macOS is case-insensitive), `bash forge/pg/source*/s1/x.sh`
Consequence: an injected or mistaken command runs corpus code. The docstring already says it is a seat belt, but test_guard.py claims "any spelling".
The main agent repeated the reproduction on 2026-12-23 with the same result.

## Design
invert the rule: deny any command that names a corpus path unless every word using it belongs to a read-only allow list (cat, head, grep, rg, wc, ls, diff, expert-forge). Correct the test docstring.

## Acceptance
- [ ] The reproduction above gives the right result
- [ ] A regression test fails without the fix and passes with it
- [ ] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:06+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
