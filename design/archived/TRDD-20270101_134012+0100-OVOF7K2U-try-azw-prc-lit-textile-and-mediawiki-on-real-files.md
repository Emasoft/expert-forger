---
trdd-id: OVOF7K2U
title: Try azw, prc, lit, textile and mediawiki on real files
column: complete
status: archived
created: 2027-01-01T13:40:12+0100
updated: 2027-01-01T15:08:17+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: audit
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2027-01-01T13:40:12+0100
implementation-commits: [11cb0a8, 6365a4c, 3ef5e75, dbfff37, cf91907]
---

# Try azw, prc, lit, textile and mediawiki on real files

## Approval log

- 2027-01-01T13:40:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2027-01-01T15:08:17+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

Samples: 40 textile, 40 mediawiki, 40 lit, 37 prc and 12 azw files from public repositories on GitHub; Hamlet (lit), The Efficiency Expert (prc, lit) and a collection of blog posts under CC BY-NC-ND (lit, azw3, mobi) from the Internet Archive, each with its own .txt.
Found: none of the 89 files in lit, prc and azw was an e-book, and 87 were refused. All 89 are read since 11cb0a8.
Books: prc 53,376 words, 30 of the 53,249 of the text missing; lit of the blog posts 222,859 words, 2 missing; hamlet.lit holds only a third of the play itself (its entry has 98,871 bytes) and all of that came out; effnc11l.lit is refused, Calibre says: Extra closing tag. Textile and mediawiki: only markup words, anchors, doubled addresses and the names of signs such as trade are missing.
No real azw file was found. An azw3 file under that name is read like the original.
Workflow run 53145166544 on 3ef5e75: setup-concepts, discover-local and the model test pass on Linux and Windows, x64 and ARM, with equal scores. Run 53145158314: all five jobs pass; skipped 2 on macOS, 17 on Linux, 34 on Windows, counted from the logs.
Live on 2027-01-01, Claude Code 2.1.358, Haiku, macOS, only this plugin loaded: forge (stopped after INGEST), forge-status, forge-scan and forge-audit (no plugin yet, and it says so). The guard refused a script of the corpus. Found there: the model wrote --license own for a note that nobody had called their own; fixed, and in a second run the licence stayed unknown.
The nine PDF files for which pdfimages and the new look into the file differ were opened: two papers with pictures of one dot, four that are no PDF, three with a password. None is a scan.
Released as 0.5.1 from cf91907: 780 of 780 tests with both Pythons, CPV as reviewed before, history without secrets, GitHub run 53147870908 with all five jobs. Marketplace at 0.5.1 (539f0bd), installed from there into an empty home folder.
Still open, and not for the agent to decide: the practice cases (paid plugin eval), and live sessions on Linux or Windows, which need a machine with the account of the user.
Correction: these four points were written when the card was closed, not before the work; the title was all it said until then.

## Acceptance

- [x] Real files in lit, prc, textile and mediawiki are read and compared with their text or source
- [x] For azw a real file is read, or the README says that none was found
- [x] What is refused or lost is fixed, or named with its reason
- [x] The tests pass on macOS, Linux and Windows, and the fixes are released
