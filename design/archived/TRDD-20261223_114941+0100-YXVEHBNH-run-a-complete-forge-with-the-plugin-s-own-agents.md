---
trdd-id: YXVEHBNH
title: Run a complete forge with the plugin's own agents
column: complete
status: archived
created: 2026-12-23T11:49:41+0100
updated: 2026-12-24T01:11:44+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: spike
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:41+0100
priority: 1
implementation-commits: [f4769db, 177405a, c1f28c6, 96b4a58, e8e75e5, 1eee1f2, b8d84b5]
---

# Run a complete forge with the plugin's own agents

## Problem
The trial used stand-in agents. The plugin's own agents were only started in small live tests. Worker behaviour, retries, cost, the hand-over between stages and the way of working of `expert-forger-agent` as a whole are unproven. No audit covers this.
Goal in the user's words (2026-12-23): "the plugin must read and digest books or any other source material as input, but the output must be an agent with skills packed in a plugin."

## Design
Forge one small field end to end through `/expert-forger:forge` with the plugin loaded, with a token ceiling agreed with the user first. Record per stage: workers, tokens, retries, manual interventions. Open a card for each defect.
Decided by the user on 2026-12-23, by choosing from offered answers: token limit "Up to 4 million", field "SQLite performance". Offered with: 'I would stop at the limit and report how far it got.'
How the limit is counted: new input + output + a tenth of the cache re-reads, at most 4 million; a guard stops the session there. The estimate shown to the user before the choice used final context sizes, so a plain count including cache re-reads will be several times higher; both are reported. Workspace /tmp/ef-sqlite, to be copied into scripts_dev/ when the run ends.

## Acceptance
- [x] A run reaches COMPLETE using only the plugin's agents
- [x] Tokens and interventions per stage are recorded in reports/
- [x] The README cost section uses these numbers

## Approval log

- 2026-12-23T11:49:41+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-23T20:52:39+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T01:11:44+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-23 22:09, first run stopped by the guard at the plain limit: 20.17 million plain, 3.74 million weighted (new input + output + a tenth of cache re-reads). Stages MAP to MERGE passed their checks; DRAFT has 2 of 56 blocks to repair; CHECK, EXAM and AUDIT not reached, so this is not a complete run.
- Weighted tokens of that run: forger 1.48 million in 69 requests (its context grew from 78,000 to 280,000), 17 workers 1.09 million (3 digesters 0.37, 3 verifiers 0.30, 5 mergers 0.24, 2 draft reviewers 0.09, 4 statement reviewers 0.09), calls of the user's review mod 1.21 million (79 calls). The mod also reviewed the workers, which then read and wrote again, so the worker figures contain work that it caused.
- Defects of the run: XR85XWEQ, GYIGEP8Y, OSH1W8VI, 5AGDIK39, TVABJAEA, and a note on SXB62QZI. Not a defect of the plugin: mergers said they cannot run check-merge, but their instructions do not ask for it. Interventions by hand by the forger: page sections cut and added as files, one lost statement restored, one merged passage edited. The copy of the run is in scripts_dev/trial-sqlite/.
- Decided by the user on 2026-12-23 after the first run, by choosing from offered answers: 'Fix first, then 3M more' (fix the two serious defects and cut the forger's own cost, then continue the run from its saved state with up to 3 million more weighted tokens), and limits count 'Weighted' tokens (new input + output + a tenth of cache re-reads) from now on. These replace the earlier plain limit.
- 2026-12-23, checked on a copy of the run: the fix of XR85XWEQ reopens DIGEST with six refused high-value statements (p001 three, p002 two, p003 one). Each needs a correction or a give-up; topics that receive a new statement are merged again.
- Second run, started 2026-12-23 about 23:24 as background session e8711102 on the same workspace (/tmp/ef-sqlite), after 3,771,432 weighted tokens. A guard (/tmp/ef-num/guard3.py) stops it 3,000,000 weighted tokens later. The start prompt says that the run is resumed; the other conditions are the same.
- Limits of the measurement: MAP to DRAFT ran on the plugin before f4769db, the rest runs on 96b4a58 or later. So the figures of both sessions are kept apart in the report and the README, and no figure is given as the cost of one uninterrupted run. The computer was overloaded (load average 174 to 191 on 14 cores), which can cause retries.
- Correction: the six refused statements are unsettled under the new check, not all lost. The first forger noted that it put one back by hand and that others cover the four claims called wrong by the second reader. What was really lost is counted when the run has settled them.
- 2026-12-23, the six refused statements compared by the main agent with the kept ones: all six were given up by the forger with a reason, none corrected. Three are covered by kept statements (r1f85a0fd, r465800ff, and rf452690a except for one detail), one is replaced by a newer rule (rb9787218), one claimed more than its source (rd6cac793), one is covered in part (r988d61d3). No whole statement was lost in the end. Missing details: the rowid as last tie-breaker of an index, and MASK bit 0x02 as a condition of PRAGMA optimize. So the check caught no large loss in this run; what it adds is a recorded decision for each.
- Changed for GYIGEP8Y but never loaded in a live session: plugin-structure, command-development, agent plugin-validator. Load them once after the run. The state of the second run exists only in /tmp/ef-sqlite until the run ends and is copied to scripts_dev/.
- Defects of the second session: YSSF3Z8Y and 2HD0XNQ5. They cost one condition of PRAGMA optimize: the forger restored it, a first reader rightly refused a version without its other conditions, a second reader saw too little text and wrongly refused the full version, and it was withdrawn. Fixed on the branch work/next, not used by the running session. CHECK passed on 2026-12-23 at 23:55; No earlier run with the plugin's own agents reached EXAM (the PostgreSQL trial did, with stand-ins).
- Exam of the second session, 2026-12-24 00:39: expert 94% of 34, baseline 78%, gain +16% on 32 questions, interval +0.3% to +29.1%, 'gain shown'. Recount by the main agent: 25 questions both, 5 only the expert, none only the baseline, 2 neither. One changed verdict would make it 'not decided'. Two of the five wins rest on a strict key, and 26 of 34 answers of the expert speak of its references, so the graders could tell the arms apart. General knowledge of the field was not examined. The result shows that the process runs to its end, not that this expert is clearly better.
- The user's review mod acted inside the exam: it had the expert's examinee edit eight answers (only source lines and notes were added, compared by the main agent) and two graders write their file again (one verdict of a baseline answer went from pass to fail and was overruled by the third grader). The baseline's examinee changed nothing. No effect on the score was found.
- Result, 2026-12-24 01:06: status COMPLETE. All text was written and judged by the plugin's agents (the two examinees are general-purpose agents, as skill forge-verify asks). The last step, audit and check-plugin, was run by the main agent with the script repaired in b8d84b5, because the audit copied a forbidden line and the forger could not change that. Report with cost per kind of agent, interventions and limits: reports/trial-forge/20261224_010939+0100-sqlite-with-own-agents.md. The README cost section uses its figures.
