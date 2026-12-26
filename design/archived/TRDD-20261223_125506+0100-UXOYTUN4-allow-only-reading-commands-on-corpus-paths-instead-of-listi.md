---
trdd-id: UXOYTUN4
title: Allow only reading commands on corpus paths instead of listing forbidden ones
column: complete
status: archived
created: 2026-12-23T12:55:06+0100
updated: 2026-12-26T04:02:31+0100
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
implementation-commits: [1ad5b99, 79df3ff]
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
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:06+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T02:59:04+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T02:59:09+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-26T04:02:31+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

By the report of the worker (2026-12-25): Reproduced: 42 of the new cases in tests/test_guard.py OnlyLookingIsAllowed failed on the old code (wrapper values, loops, find -exec, copies, redirects, unlisted runners, links, letter case, globs). hooks/scripts/guard_exec.py is rewritten: its own one-pass reader follows the command as the shell does. A corpus path is allowed only for commands known to only look, for a program of the user's own given as a script, and for the data part of `npm run X`, `go test X` and similar. The docstring no longer claims 'any spelling'. The whole code change is in this snapshot; most later snapshots add only the proof. All 29 tests pass on Python 3.15 and passed on 3.9.6 before two test inputs were made smaller. A fuzz of 20,000 random commands raised no exception; three small changes to the guard came after it.
It left open: It stays a seat belt. `python3 -c` or a script of the user's own can still open and run a corpus file. A program unknown to the guard is refused on corpus paths even if it only reads (for example `open` or `prettier --check`).
Repaired after an independent review: Reproduced: `npm run build --prefix S`, `go run -tags dev S/main.go` and `docker run --name n -v S:/d img ...` were allowed. New method run_from in hooks/scripts/guard_exec.py looks at every word up to `--`, treats a word after an option only as its value, checks docker everywhere, and for go also checks every .go file and further test packages. Attached forms (`-CDIR`, `-v/path:/d`) are seen too. The test test_guard.Runners had 14 failing cases before and passes now; the reviewer's c6.py gives deny on all lines. All listed forms were allowed. (shortened)
A second attack with over 150 commands found no crash and nothing refused in a project without a run. What it found is fixed in 79df3ff, but for three rare ways: cd into a computed folder, a corpus script sent to a remote shell, and programs that walk a whole project (jest, go test, npm test), which the README names.
