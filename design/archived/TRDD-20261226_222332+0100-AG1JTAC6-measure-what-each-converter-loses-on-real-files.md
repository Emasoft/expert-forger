---
trdd-id: AG1JTAC6
title: Measure what each converter loses on real files
column: complete
status: archived
created: 2026-12-26T22:23:32+0100
updated: 2026-12-27T08:31:27+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: audit
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-26T22:23:32+0100
implementation-commits: [92f3795, d2776bf, 7e224c0, 29ee8d6, 7be9788, 89186a8, f3b480b, 7d1b842, 32d1983]
---

# Measure what each converter loses on real files

## Problem
USER, goal of 2026-12-26 (verbatim): "complete all TRDDs, fix all the plugin issues, test all information extractions and digestion procedures, automate procedures with classifier models."
The converters are covered by unit tests with small files made by the tests. How much of a real file reaches the corpus was measured for a few PDFs only. The README says that of ppt, xls, mobi and azw3 no real file has been tried.

## Design
Real public files for each format that `convert.py` reads, fetched into `_corpus_dev/extract/`, never run. For each file a second program reads the same file, and the words are compared both ways: which words are lost, which are added, how many headings, tables, lists and code blocks come through. Where there is no second program, a document with known content is written in that format. LibreOffice and Calibre are missing on this Mac: they run from a temporary copy and are deleted afterwards. Each loss is looked at in the file. A fault becomes a test that fails first and a fix.

## Acceptance
- [x] Every ending in READABLE has been read from at least one real or generated file, and the result is in a table: files, words lost, words added, structure
- [x] Each loss above 1% of the words is explained by its cause or fixed with a test
- [x] ppt, xls, doc, mobi and azw3 were read from real files, and the README says what was tried
- [x] The measuring script is kept, so that the table can be made again

## Approval log

- 2026-12-26T22:23:32+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-26T22:24:47+0100 — column → dev by main-agent@expert-forger.
- 2026-12-27T08:31:27+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Result

First measurement, 2026-12-26, on 3a5f0d4 (no code of the plugin changed since f631224), 881 public files: 831 of Apache POI and Tika, nine books of Gutenberg in four formats, seven RFCs in two. Words lost against a second program: docx 0.12%, odt 0.05%, pptx 0.26%, xlsx 0.00%, epub 0.03%, azw3 0.02%, mobi 0.02%, html 2.51% (almost all licence text and contents lists, which are left out on purpose), pdf 1.02%, xls 0.11%; doc and ppt were compared with programs that also print field codes, page footers and text of the master slide, so their figures (60.75% and 8.34%) say little, and the files over 1% were looked at one by one.
Faults found:
(1) PDF: code loses its indentation and tables fall apart into loose cells. Word counts do not show it.
(2) RTF: letters written as \'hh are read as Western European whatever code page the file or the font names (pandoc). Czech, Polish and Japanese become garbage without a note.
(3) .doc without LibreOffice: textutil turns Word 6/95 files in Cyrillic into garbage without a note (75,000 words in one file).
(4) pptx: a line break inside a paragraph glues two words; tables become one line per cell; SmartArt and charts are not read; the description of a picture is left out, while docx keeps it.
(5) html: on Python 3.9 a page is empty when its script ends in </script language>. A large first letter that is a picture is lost.
(6) fb2: pandoc leaves out the annotation of the book.
(7) ipynb: outputs are left out and nothing says so.
(8) docx: a table nested too deeply ends in a RecursionError. Ingest reports the file as a gap, with an unclear reason.
SPEC PDF (fault 1), module scripts/forgekit/pages.py, standard library, Python 3.9.
Interface: `layout(path, pages)` gets the pages as pdftotext gave them and returns (pages, blocks, notes): each region of code or table is replaced in its page by one line `\ue000<n>` and blocks[n] is the Markdown for it. from_pdf calls it right after `plain()` and puts the blocks back after all other steps, so no step for headings, headers or broken words touches them. Without pdftohtml, or on any failure or time-out, the pages come back unchanged with a note.
Code: `pdftohtml -xml -i -q -stdout` gives runs with top, left, width, height and font, and the family of each font. A line is code when all its runs are of a fixed-width family (Courier, Mono, Consolas, Menlo, Typewriter, CMTT, Code, Fixed ...). Consecutive code lines form a region; a gap of up to three line heights is blank lines. The width of a sign is run width / length; indentation and the gaps between runs are positions divided by it. When more than 60% of the signs of the document are in such fonts, the document is typewritten and nothing is marked.
Placing: a region replaces lines of the page only where a window of whole lines holds exactly the same signs (compared as counts, spaces aside, in any order). No exact window, no change. So nothing can be lost or doubled.
Tables: only when it is safe. At least three rows on common lines, at least two columns with common left edges and a clear gap, cells short (two columns of prose must never become a table). Written as a Markdown table, `|` escaped. The same exact window rule.
Check: for each file the count of words before and after must be the same, apart from the signs of Markdown.
SPEC RTF (fault 2), module scripts/forgekit/rtf.py, standard library, Python 3.9.
Interface: `unicode_rtf(data: bytes) -> bytes`: the same RTF in which every sign written as \'hh (also two in a row for one Chinese, Japanese or Korean sign) or as a raw byte above 127 is written as \uN? instead, decoded with the code page that holds there: the \fcharset or \cpg of the current font, else \ansicpg, else 1252 (\mac 10000, \pc 437, \pca 850). from pandoc's side the file is then unambiguous. The font table with its nested groups, \deff, \plain, group scope of \f, \uc skipping, \bin data, \* groups and Symbol fonts (charset 2, left as they are) must be followed. A byte that the code page does not know stays as it was. Surrogates for signs above FFFF. Never raise: on input that cannot be followed return the data unchanged.
Final measurement on 7be9788, 2026-12-27: 1,092 public files in 38 endings; 1,024 read, 67 refused with a reason (33 damaged, 13 protected, 13 PDFs without any text, 8 others), 1 not done within 10 minutes. That one, a textbook of 3,252 pages, was read in a run of its own: 20 s of processor time of ours, 584 s by the clock, nearly all of it waiting for pdftohtml and OCR at a load of 250.
Words lost against a second program: azw3 and mobi 0.02%, epub 0.03%, rst 0.04%, odt 0.05%, docx 0.11%, xls 0.11%, rtf 0.20% (2.86% before), org 0.24%, pptx 0.27%, asc 0.35%, tex 0.79%, mdx, srt, xlsx, wpd, wps 0; PDF 1.09%, where the second program glues words and formulas; html 2.27%, which is licence text, contents lists and menus, left out on purpose. doc, ppt, numbers, odp and ods: the second program also prints field codes, page headers, footers and dates in another form, so the figure says little; the files over 1% were looked at.
What each cause was: glued line breaks, tables, diagrams, charts and text boxes of Office files; code pages of RTF; dates and percentages of every sheet that LibreOffice converts, which came as bare numbers; code and tables of a PDF; a whole PDF lost to one line with a single #; pages hidden by </script language>; first letters drawn as pictures; Cyrillic Word files garbled by textutil; underlined titles of AsciiDoc; menus of links; endings that were unknown (.asc, .docm, .ods, .pages, .chm and others); books in mobi, azw3 and fb2 listed as notes. Each has a test that failed before.
In 86 PDFs no word of the text is lost through the new layout step, and 3,172 listings came out where none did. 19 of 123 tables are imperfect (a wrapped cell or a header in two rows).
Left as they are, and why: the annotation of an fb2 book is the blurb of its publisher; text that only the master of a slide holds; headers and footers of documents; Keynote (.key is also the ending of private keys); code in a proportional font; most tables in papers of two columns; the title of a link in RTF (6 words in one file).
The change of the titles of AsciiDoc and the menus of links stands in 29ee8d6, whose message speaks of PDFs only.
Second look, 2026-12-27. Word counts do not show a lost structure, so one document with known content (titles, numbered steps with points below them, a table, code, 10 to the power of 6, letters of five scripts) was written in 42 formats and read back: scripts_dev/tools/extract_known.py. The first box had been ticked too early: this found faults that 1,092 real files had not shown.
Faults found and fixed (f3b480b, 7d1b842, 32d1983), each with a test that failed before: (9) a book in the old Kindle format had no title at all, in nine real books of nine, so it was one long section; its table of contents now gives them (145 titles where the same book in azw3 has 148, 40 for 43, 63 for 67). (10) PDF: a raised number was read as part of the number before it, 10 to the power of 6 as 106, or stood on a line of its own; it now gets a ^ where the layout proves it; in 86 real files nothing else changed, and 23 of them got such signs. (11) The tables of an fb2 file were dropped by pandoc without a word; the format is read by our own reader now, which also keeps notes, code and depth. (12) Numbered points on a slide had no numbers; eight real files of 198 have such steps. (13) A paragraph of typewriter lines with <br> lost its indentation. (14) Link targets of odt and MediaWiki files stood in their titles. (15) Textile code with a named language became a paragraph.
Not faults of the reader, checked one by one: the misnumbered steps of the .doc (LibreOffice itself shows 1, 1, 2 for the file it wrote), the table and the code of the PDF (its font writes 65536 as 655536 in the layout, so the exact match refuses it, and the code is in a proportional font), nested points of fb2, Textile and RTF (pandoc writes them as plain text). rst, adoc, org and tex keep their own marks for lists, tables and powers; only titles and code become Markdown.
Left as it is: the titles of a Kindle book are all on one level when its contents list is flat; inline powers of formulas in papers that pdftotext tears apart (96 in one paper) are counted in the note and not marked.
