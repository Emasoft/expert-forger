---
trdd-id: 7XAVW96C
title: Close the holes left in the reading guard and in what add leaves out
column: complete
status: archived
created: 2026-12-24T12:26:27+0100
updated: 2026-12-26T18:50:40+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T12:26:27+0100
implementation-commits: [1ad5b99, 79df3ff, 2e7fce2, 3c6ad36, 348a99e]
---

# Close the holes left in the reading guard and in what add leaves out

## Problem
Found by the review after TRDD-P1S3DY3M and TRDD-RR49KCTK were closed (2026-12-24).

1. A recursive search from the project folder, `grep -rn x .` or the Grep tool with content and no path, still prints corpus text to the forger. A test even asserts it.
2. The live test ran a copy of the hook from before it followed shell variables, loops and inline programs. The committed hook ran in unit tests and in a replay only.
3. The note on the closed card P1S3DY3M says that the statements of the live digester pass check-atoms. They do not: four were kept, and the check ended with exit 1, because no second reader had read them.
4. A handwritten `docs/build` beside a Makefile or a package.json is still left out; `add` names it.
5. add-github leaves out files that are neither documents nor part of a skill without naming them, and discover-local passes over build folders without a word.
6. The hook now starts Python for each Grep in every project. The start was not measured. The comparison on other projects covered 67 of 3750 session files and Bash only.
7. The 54 documents in cangjie-skill/dist were counted, not compared with the rest of that repository.

## Design
1: treat a folder above a run as corpus for a recursive search with content, and tell the forger to name `merged/`. 2: repeat the short live test on the committed hook. 4: decide by content: a folder with documents and without generated files is written by hand. 5: count what is left out, and name folders. 6: measure as a process of its own. 7: compare by hash.

## Acceptance
- [x] A recursive search from above a run is refused, a search in merged/ is not
- [x] The committed hook refuses `W=forge/x; cat $W/packets/p001.md` live and lets a digester read
- [x] docs/build with documents beside a Makefile is read
- [x] The output says how many files an import from GitHub left out
- [x] The cost of the hook for each Grep is measured and stated

## Approval log

- 2026-12-24T12:26:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T18:13:29+0100 — column → dev by main-agent@expert-forger.
- 2026-12-26T18:50:40+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-24, from the review of ZDL2LA3Q and HN92UDI0: (a) the tests of the OCR fix (f20cc52) and of `expert-forge scan` (de59f8b) were never run against the old code; (b) /forge-status got the sentence "Run this command alone" after its live test; (c) /forge-scan was tried with haiku only, and one sentence keeps a model from adding a command of its own; (d) box 4 of HN92UDI0 says every removed line was read, but every kind was: digits were folded and page numbers read by their distance to the page; (e) the diff of convert.py was not read as a whole before 265a071; (f) the commit hook names one finding that is older than these commits.
USER, 2026-12-26, asked in a dialog which tasks may use tokens, chose: "Guard try, about 0.4M".

## Result

By the report of the worker (2026-12-25): Only points 1 and 6 were done. Point 1: `grep -rn x .`, `rg x` and the Grep tool with content from above a run were allowed (8 failures in SearchFromAbove) and are now refused, with a message that names merged/ and --exclude-dir=forge. Searches in merged/ or src, for names or counts only, or with forge left out go on. Point 6, medians of 25 runs as processes of their own: `python3 -c pass` 35 ms of processor time; the hook on a Grep in another project 62 ms, so about 27 ms more. In a second run the old hook took 45 ms and the new one 77 ms. Wall time for that Grep: median 424 ms, minimum 76 ms, on a machine with a load of about 120. Points 4, 5 and 7 only. 4: a build folder beside a project file is read when it holds only written text, pictures and a licence. 5: add-github says how many files it did not take, by folder, and discover-local names the build folders it passed over. (shortened)
It left open: Point 2 (live run) and points 4, 5 and 7 were not done here; point 3 was not touched. The wall time should be measured again on a quiet machine. The hook now also starts for each Write and Edit in every project, at the same cost. The refusal also holds in a git repository, where rg may skip the run because of its .gitignore; whether the Grep tool does was not checked. Points 1, 2, 3 and 6 belong to the other stream. Not tried on Windows, Linux or Python 3.9. The full suite was not run; validate --strict passes.
Repaired after an independent review: Reproduced: `rg --files`, `rg --files src`, `rg --files forge/x/merged`, `rg --type-list` and `rg x -g'!forge'` were refused. `--files` and `--type-list` now count as names, attached and joined short options are split, and `--` is understood. This also closed gaps found on the way: `rg -tc x`, `rg -tsql x forge`, `rg -L x`, `grep -elocal -r .`, `rg --color never x` and `grep -d recurse x .` printed corpus text unrefused. SearchOptions had 14 failing cases before and passes now.
Not done: the live run of the committed hook (point 2). A live session costs tokens.
2026-12-26, main agent. Point 1: the tests of SearchFromAbove pass again. Points 4 and 5: the tests in test_fetch pass (docs/build beside a Makefile, the count of files not taken). Point 6, 25 runs each as processes of their own at a load of about 70: python alone 33 ms of processor time and 50 ms by the clock; the hook on a Grep, Bash or Write call in another project 61 to 65 ms and 91 to 199 ms; the README says about 60 ms. Point 7, compared by hash without regard to white space: of 57 files in dist 46 stand elsewhere in that repository, 11 do not (nine SKILL.md or manifests of one pack and two more), so leaving the folder out would have lost them; add takes the folder now, because it holds skills. Point 3 is right and concerns only the note on the closed card P1S3DY3M, which stays as it is. From the notes: (a) the tests of f20cc52 and de59f8b fail on the code before each of them. (b) and (c) need a live session. (d) and (e) were not repeated: convert.py has changed much since. Open: point 2, the live run.
2026-12-26, live run, main agent. Two sessions with Haiku (claude --bg, acceptEdits, only this plugin, at the committed hook of 462e2de), the expected results written down before. Nine steps, all as expected. Refused by the hook: `W=forge/pg; cat $W/packets/p001.md`, the Read tool on that packet, `grep -rn heap .`, `sh` on a script of the corpus (its marker file was not made), a write of the digester to notes/ beside the run, a read of exam/questions.jsonl by the examinee. Gone through: the digester read its packet and wrote atoms/p001.jsonl, the examinee wrote answers-a.md and answers-b.md in the folders of the arms. check-atoms keeps both live statements and ends with exit 1, because no second reader has read them; that is what it should say at this point. Use: about 187,000 and 149,000 tokens, with what is read again from the cache counted as a tenth. The first session stopped by itself after step 5, the second one did the rest. Notes (b) and (c), /forge-status and /forge-scan in a live session of this version, were not tried. Not tried on Linux or Windows.
