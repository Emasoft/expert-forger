---
trdd-id: OVOF7K2U
title: Try azw, prc, lit, textile and mediawiki on real files
column: dev
status: tasked
created: 2027-01-01T13:40:12+0100
updated: 2027-01-01T14:32:56+0100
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
---

# Try azw, prc, lit, textile and mediawiki on real files

## Approval log

- 2027-01-01T13:40:12+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.

## Notes

Samples: 40 textile, 40 mediawiki, 40 lit, 37 prc and 12 azw files from public repositories on GitHub; Hamlet (lit), The Efficiency Expert (prc, lit) and a collection of blog posts under CC BY-NC-ND (lit, azw3, mobi) from the Internet Archive, each with its own .txt.
Found: none of the 89 files in lit, prc and azw was an e-book, and 87 were refused. All 89 are read since 11cb0a8.
Books: prc 53,376 words, 30 of the 53,249 of the text missing; lit of the blog posts 222,859 words, 2 missing; hamlet.lit holds only a third of the play itself (its entry has 98,871 bytes) and all of that came out; effnc11l.lit is refused, Calibre says: Extra closing tag. Textile and mediawiki: only markup words, anchors, doubled addresses and the names of signs such as trade are missing.
No real azw file was found. An azw3 file under that name is read like the original.
Workflow run 53145166544 on 3ef5e75: setup-concepts, discover-local and the model test pass on Linux and Windows, x64 and ARM, with equal scores. Run 53145158314: all five jobs pass; skipped 2 on macOS, 17 on Linux, 34 on Windows, counted from the logs.
