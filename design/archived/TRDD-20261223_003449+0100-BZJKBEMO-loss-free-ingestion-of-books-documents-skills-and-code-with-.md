---
trdd-id: BZJKBEMO
title: Loss-free ingestion of books, documents, skills and code with stable provenance
column: complete
status: archived
created: 2026-12-23T00:34:49+0100
updated: 2026-12-23T02:55:26+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T00:34:49+0100
implementation-commits: [2638cec, 0cd6f49]
---

# Loss-free ingestion of books, documents, skills and code with stable provenance

## Problem (reproduced 2026-12-23 on a small corpus)
- epub, docx, pptx, notebooks and all source code were rejected as UNSUPPORTED, so books and skill scripts were lost.
- `# comment` lines inside code fences were taken for headings: code blocks were split and heading trails corrupted.
- Headings containing navigation, cookie, license, footer were auto-dropped: a "NavigationStack" and a "Cookie authentication" section vanished. Short rules ("Never call A before B") were dropped as tiny.
- Chunk ids were positional: adding one source shifted every id and silently re-assigned earlier decisions.
- `.git` internals were ingested; a symlink in the corpus pulled in a file from outside it.
- PDF: no page numbers, scanned pages detected per document instead of per page, no heading detection.
- No link from a chunk to its source, date, version or licence.

## Design
One `ingest` step: read-only converters (standard library first; pdftotext, tesseract and pandoc when present), page markers, running header removal, fence-aware chunking that packs small sections together, content-hash ids, exact duplicates merged with provenance, near duplicates flagged. Symlinks and VCS folders are refused. Unreadable files are listed as gaps, never ignored.

## Acceptance
- [x] Tests cover every defect above
- [x] Ids survive adding and removing sources
- [x] Every chunk resolves to source, location and licence

## Approval log

- 2026-12-23T00:34:49+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T01:36:50+0100 — column → dev by user.
- 2026-12-23T02:55:26+0100 — COMPLETE by main-agent@expert-forger. all acceptance criteria met and checked on real books.

## Verification

2026-12-23: an epub (66k tokens) and the PostgreSQL 17 manual (3,120 pages, 1.8M tokens) ingest in 21 CPU seconds. All 2,958 PDF chunks have a heading path from the bookmarks and page numbers. 26 ingestion tests pass.
