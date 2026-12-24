# Two real books without bookmarks, and one with

Cards ZDL2LA3Q and HN92UDI0, 2026-12-24. Commits f20cc52 and 265a071.

| Book | Pages | Kind | Tokens read |
|---|---|---|---|
| US Army Survival Manual FM 21-76 (archive.org, `Fm21-76SurvivalManual`) | 233 | typed text, no bookmarks | 127,538 |
| Planck, Treatise on Thermodynamics, 1903 (archive.org, `treatiseonthermo00planrich`) | 298 | scan with a text layer, no bookmarks | 103,540 |
| PostgreSQL 17 manual (postgresql.org, A4) | 3,120 | typed text, 3,983 bookmarks, used as the truth for headings | not ingested here |

## What was wrong

1. Planck was lost whole. 18 pages are blank or nearly so and go to OCR; drawing page 1 passed the time limit on a busy machine, and that one error made the book unreadable.
2. Two contents pages of Planck counted as chapter starts, so pages 19 to 51 stood under PART IV.
3. Chapters had no title and no part. Four of the fourteen chapters and two of the four parts were missing, because the text layer reads CHAPTEE or CHAPTEK or puts word and number on lines of their own.
4. 435 header lines stayed in the Survival Manual and about 118 in Planck.

## What is removed now

Every kind of removed line was read.

| Book | Lines | What they are |
|---|---|---|
| Survival Manual | 867 | `FM 21-76` 233, `Page n of 233` 228, the title 203, the reprint note 203 |
| Planck | 277 | 159 page numbers, 118 times THERMODYNAMICS in ten spellings |
| PostgreSQL manual | 6,132 with bookmarks, 3,072 without | the same lines as before the change, compared line by line |

No line of content is among them. Three were on the way and led to rules: the word "Thermodynamics." at the end of a sentence, the command `CLUSTER;` below a page header CLUSTER, and single digits below a header.

## Headings, measured on the PostgreSQL manual with its bookmarks hidden

| | found | right | wrong |
|---|---|---|---|
| before | 1,375 | 1,298 | 77 |
| after | 1,380 | 1,355 | 25 |

2,055 bookmarks are of a kind that this method can find at all, so about a third of the headings is still missed. The limits for wrapped titles were set on this manual; other books can differ. Three titles take one line too many.

## What stays open

- Running titles of a single chapter stay in Planck (for example DILUTE SOLUTIONS., 19 times): nothing proves that they are no content.
- OCR of 18 nearly empty pages took about 20 minutes at a load above 250. Three of them failed and are named in the notes.
- Sections below the chapters of the Survival Manual are not recognised.
- A chunk can begin in one chapter and end in the next, which matters for `scope`: card XR26HBR5.
- Both books were ingested, not digested. No forge has been run on them.
