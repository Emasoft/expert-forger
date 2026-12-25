---
trdd-id: R3O3QTOX
title: Close the smaller gaps of the plugin scan
column: complete
status: archived
created: 2026-12-23T12:55:58+0100
updated: 2026-12-25T15:50:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T12:55:58+0100
priority: 3
implementation-commits: [ff4fe87, 7eb98db, 2003e43, 713e101, 472ffb6]
---

# Close the smaller gaps of the plugin scan

## Problem
Severity low. Finding V-03 of the second audit (security.md, 2026-12-23). File names are relative to `scripts/forgekit/` unless a folder is given.

CONFIRMED. Smaller validator gaps
- validate.py:26-33: a scanned plugin with `third_party/x/NOTICE` naming `skills/k` turns its warnings into notes (`ok=True`; control `ok=False`).
- validate.py:205-209: the secret scan skips folders named `forge` or `*_dev` or `.claude` (an AKIA key in `skills/forge/SKILL.md` gave `ok=True`; control flagged) and skips `.txt`/`.env`/extensionless files.
- validate.py:165: `{"hooks": []}` crashes with AttributeError.

## Design
honour NOTICE only for the forger own tree; skip only workspace folders; scan all text files; catch AttributeError.

## Acceptance
- [x] The reproduction above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-23T12:55:58+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T12:47:27+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T12:47:50+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T12:54:16+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T13:19:38+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T13:26:31+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T13:54:46+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T15:50:02+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column ai_review).

## Result

ff4fe87: a NOTICE file turns warnings into notes only in the forger itself. 7eb98db: every text file that ships is searched, whatever its ending; a folder called forge, .claude or *_dev at the top is skipped only in a checkout, and forge anywhere if it holds a run; what was skipped is named. The crash on {"hooks": []} was already gone and gives an error line. (The message of 7eb98db says that eleven endings were read before; it was nine.)
Compared on 110 installed plugins with up to 700 files, old code against new: no verdict changed, 14 new lines, processor time 30.5 to 35.6 seconds. The four secrets among the new lines are false alarms in one file of minified JavaScript.
Left: files that are no text (PDF, pictures, archives) are not searched and not named. In a checkout a file is skipped if .gitignore names it exactly, even if git tracks it; the report names it. The state of a plugin still leaves out a top folder called forge, so a change in it does not ask for a new check.
Found in review of 7eb98db on 2026-12-25. 1: in a checkout a file is skipped if .gitignore holds its bare name, even if git tracks it and it ships, so a cloned plugin can keep its SKILL.md from being searched; the report then says wrongly that it does not ship. 2: only a literal line .env spares the local file of a developer, not /.env, .env* or *.env. 3: work folders of a checkout are skipped even if git tracks them. 4: UTF-16 text without a byte order mark counts as binary, and files that are no text are not named. 5: that no verdict changed on 110 plugins proves little: how many passed before was not counted, a plugin that fails cannot show a new false alarm, and plugins with over 700 files were left out. The 17 percent is one measurement on a busy machine.
2003e43: in a checkout git itself says what it ignores and does not track, and only that is skipped, with its names in the report (20 at most, then a count). So a tracked file is always searched, all patterns count, and a tracked work folder is searched. If git gives no answer, everything is searched and the report says so. Found on the way: git would have started a program named in the settings of the checkout (core.fsmonitor) during the scan; that is switched off, and the test fails without it.
713e101: UTF-16 text without a byte order mark is read, and files that are no text are counted by their ending in the report. Compared again on 77 installed plugins (time ran out for the others, plugins over 700 files left out): 10 passed under the code of before, the same 10 pass now. In the first comparison of 110 it was 14 and 14.
Limits: only the first 20 MB of a text are searched (a warning says so); the content of PDFs, pictures and archives is not searched (named, no warning); a folder forge with a run in it is skipped even if git tracks it (named). The state of a plugin still leaves out a top folder called forge.
Found in review of 713e101 on 2026-12-25: one zero byte in the first 8,192 bytes of a SKILL.md, script or JSON file makes the search for secrets skip that file without a warning; the code before read such files. UTF-16 without a mark is read only if the text is mostly English or the like. The guard against core.worktree was not shown to matter. The settings of a checkout come only with a folder that was handed over with its .git inside: git clone does not copy them.
472ffb6 closes the gap of the zero byte, with a warning for such a file. In UTF-16 without a mark the letters of English come out right, those of other scripts do not; keys are found there. The guard against core.worktree was tried with the guard removed: the test fails. On 52 installed plugins (time ran out for the others) 7 passed before, the same 7 pass now, and no plugin gets the new warning.
Reviewed on 2026-12-25 after its last code change: nothing found in the code.
