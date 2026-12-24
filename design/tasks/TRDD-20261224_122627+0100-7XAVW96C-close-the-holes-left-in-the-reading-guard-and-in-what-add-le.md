---
trdd-id: 7XAVW96C
title: Close the holes left in the reading guard and in what add leaves out
column: todo
status: tasked
created: 2026-12-24T12:26:27+0100
updated: 2026-12-24T14:33:12+0100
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
- [ ] A recursive search from above a run is refused, a search in merged/ is not
- [ ] The committed hook refuses `W=forge/x; cat $W/packets/p001.md` live and lets a digester read
- [ ] docs/build with documents beside a Makefile is read
- [ ] The output says how many files an import from GitHub left out
- [ ] The cost of the hook for each Grep is measured and stated

## Approval log

- 2026-12-24T12:26:27+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

## Notes

- 2026-12-24, from the review of ZDL2LA3Q and HN92UDI0: (a) the tests of the OCR fix (f20cc52) and of `expert-forge scan` (de59f8b) were never run against the old code; (b) /forge-status got the sentence "Run this command alone" after its live test; (c) /forge-scan was tried with haiku only, and one sentence keeps a model from adding a command of its own; (d) box 4 of HN92UDI0 says every removed line was read, but every kind was: digits were folded and page numbers read by their distance to the page; (e) the diff of convert.py was not read as a whole before 265a071; (f) the commit hook names one finding that is older than these commits.
