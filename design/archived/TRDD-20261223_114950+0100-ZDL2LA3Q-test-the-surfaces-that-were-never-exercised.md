---
trdd-id: ZDL2LA3Q
title: Test the surfaces that were never exercised
column: complete
status: archived
created: 2026-12-23T11:49:50+0100
updated: 2026-12-24T14:22:59+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: spike
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:50+0100
priority: 2
---

# Test the surfaces that were never exercised

## Problem
Never tested: the `allowed-tools` rules of `/forge-status` and `/forge-scan` outside auto mode; a real PDF without bookmarks (only synthetic pages); a paid run of the official eval with `exam-score --result`.

## Design
Probe the commands in default permission mode. Ingest two real books without bookmarks and read what was removed. Run the official eval on two cases with a cost ceiling the user has approved.

## Acceptance
- [x] Both commands run without a prompt in default mode, or the rules are corrected
- [x] Report on two real PDFs without bookmarks
- [x] One real result file is read by exam-score

## Approval log

- 2026-12-23T11:49:50+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T12:26:31+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T14:22:59+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-24, permissions, live in default mode without user settings (haiku): /forge-status and /forge-status forge/pg ran without a question; a control with a command that no rule covers waited for one. /forge-scan asked, because the model added an echo to the validator call; the scanner had no rule either. With `expert-forge scan` it ran twice without a question; the first session answered in full, the second ended after the command, before its answer.
- 2026-12-24, PDFs: report in reports/pdf-ingest/. One bug fixed here (a page that OCR cannot read cost the whole book), the headings in TRDD-HN92UDI0, one more found (TRDD-XR26HBR5).
- Official eval: done on 2026-12-23 after this card was written, see TRDD-R2G8HSZS: four agent runs for 0.0102 USD with the consent of the user, and exam-score read the result file. The file itself was not kept.
