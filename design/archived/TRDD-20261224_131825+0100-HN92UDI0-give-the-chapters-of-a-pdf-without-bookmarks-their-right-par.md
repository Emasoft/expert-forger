---
trdd-id: HN92UDI0
title: Give the chapters of a PDF without bookmarks their right part and title
column: complete
status: archived
created: 2026-12-24T13:18:25+0100
updated: 2026-12-24T14:23:02+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T13:18:25+0100
---

# Give the chapters of a PDF without bookmarks their right part and title

## Problem
Found with a real book in TRDD-ZDL2LA3Q: Planck, Treatise on Thermodynamics, a scan of 298 pages with a text layer and no bookmarks (archive.org, treatiseonthermo00planrich). The other book, the US Army Survival Manual, gets its 23 chapters right.

1. The two contents pages (17, 18) count as starts of PART II, III and IV. All text up to the next heading on page 52 then stands under PART IV, although it belongs to Part I. A wrong label misleads the digest worker and `scope`.
2. A line `CHAPTER III.` has its title on the next line, which is not taken. Three different chapters of that name fall together in `outline`.
3. Parts and chapters have the same level, so the path never says which part a chapter belongs to.
4. Where the text layer splits `PART` and `I.` into two lines (pages 21 and 58), the heading is not found.
5. Header lines stay: in the manual `FM 21-76` and `Reprinted as permitted by ...` (435 lines), because only the two outer lines of a page are looked at once; in Planck about 110 of `THERMODYNAMICS.`, because the text layer writes the word in six ways, none of which stands on a third of the pages.

What was removed was right in both books: 431 lines of two kinds, and 159 page numbers.

## Design
1: a page with CONTENTS among its first lines, or with three or more part and chapter lines, starts no chapter. 2 and 4: join word, number and a title in capitals from the next lines. 3: with parts in the book, parts are level 1 and everything else goes one deeper. 5: remove, look again until nothing changes, and compare letters only.

## Acceptance
- [x] In Planck every part and chapter that the text layer holds has its title, and each chapter stands under its own part
- [x] No contents page starts a chapter, and pages 21 to 57 stand under PART I
- [x] In the manual the chapters are as before and the two other header lines are gone
- [x] No line of content is removed in either book: every removed line is read
- [x] Regression tests fail without the fix

## Approval log

- 2026-12-24T13:18:25+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T13:25:11+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T14:23:02+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-24: Planck has its 4 parts and 14 chapters, each with title and under its part; pages 21 to 57 stand under PART I. The Survival Manual keeps its 23 chapters and loses the two other header lines. Every kind of removed line was read; on the PostgreSQL manual the removed lines are the same as before. Headings there: 1355 right instead of 1298, 25 wrong instead of 77. Report in reports/pdf-ingest/.
