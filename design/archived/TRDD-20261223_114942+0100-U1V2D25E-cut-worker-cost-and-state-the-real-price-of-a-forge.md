---
trdd-id: U1V2D25E
title: Cut worker cost and state the real price of a forge
column: complete
status: archived
created: 2026-12-23T11:49:42+0100
updated: 2026-12-24T02:04:13+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: user
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-23T11:49:42+0100
priority: 0
implementation-commits: [1ef46f9, b8d84b5, c9015a4]
---

# Cut worker cost and state the real price of a forge

## Problem
README and forge-router say digestion costs about the packet tokens. Stand-in digest workers used 136k to 163k tokens for a packet of about 9k tokens. None of the five workers sets `omitClaudeMd`, so each loads the user's CLAUDE.md files and rules, which it does not need. The field needs Claude Code 2.1.271 or later (sub-agents documentation).
Measured 2026-12-23 with stand-in workers that load the user's rules: one 9,451-token packet cost 226,561 subagent tokens in the digest (review rounds included); two topic merges cost 98,866 and 109,910.
From the reader test of TRDD-6I0QCQYO (2026-12-23, one packet, Haiku stand-ins that load the user's rules): second reading of the packet 148,025 tokens, including one review round; sheet with 27 blocks 100,206. The gate also leaves work for a further reading: 32 statements of that packet, on sheets of 46,269 bytes against a packet of 39,030. That reader had the instructions before c932ad6. Corrections to that card: 14 of the reader's 15 lines were kept, the lost one is an addition with an inexact quote, so 5 additions and 9 corrections remain. The script refuses about two thirds of changed small numbers (55 of 83); the others stand somewhere else in the section and only a doubt sends them to a reader. No reader has worked with the final instructions yet: measure that here.
Corrected after 9421759: the 32 waiting statements now fill sheets of 38,072 bytes, about the size of the packet (39,030). Test of the shipped check on 85 changed small numbers: 56 refused, 25 sent to a reader as a doubt, 1 read because its value is high, 3 reach nobody.

## Design
Set `omitClaudeMd: true` on the five workers, measure one packet with the plugin's own digester before and after, and correct README and forge-router from the measurement. `packets` prints the expected total, not only the input text. Add a token ceiling to the brief that stops new workers.

## Acceptance
- [x] Measured tokens per packet with and without the field are in this card
- [x] README, forge-router and `packets` give an estimate within 30% of the measurement
- [x] A ceiling exists and stops the run with a clear message
- [x] A reader with the final instructions finished the second reading of one packet: share of high-value and doubtful statements with a line of their own, and planted errors found, are in this card

## Approval log

- 2026-12-23T11:49:42+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T00:31:15+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T02:04:13+0100 — COMPLETE by main-agent@expert-forger. archived as complete (from column dev).

## Notes

- 2026-12-24, effort of the digester, one run each on two packets of the SQLite trial (17,242 tokens as files), first pass only. Default 184,000 weighted tokens, 185 accepted statements, 81 of high value; low 147,000, 161, 64; medium 230,000, 215, 74. Of the 81 high-value statements of the default run, 68 have a counterpart in the low run and 71 in the medium run (half of the words in common, same chunk), so runs differ by about that much anyway. Low saves a fifth of the digest, a small part of a run, and marks fewer statements as high. Decision: no effort field. The thinking share is 51,000 of 75,000 output tokens at the default.
- Under way on the branch work/next: packets prints the expected use, and expert-forge ceiling holds packets and status before the workers start. It limits an estimate of the work that waits, not the real use. The constants (18 per token of text, 30,000 per topic, 1.5 million for the rest) are provisional and too low against the trial; set them when the whole run is measured. Still to do: forge-router and README, and the reader test.
- Correction of the effort note: the result is undecided, not a proof against low effort. 68 of the 81 high-value statements of the default run have a counterpart in the low run, about as many as in the medium run (71); the lower number of high labels may only be labelling. The saving comes from one packet: on the smaller one low cost 47,000 against 46,000. The default run used the digester text before f4769db. Only the digester was tested; the second readers, whose output is 79 percent thinking, were not. No effort field for now, and the question stays open. The test used 0.77 million weighted tokens in all with its two main sessions and later rounds, not the 0.2 million announced.
- 2026-12-24, reader with the final instructions (Haiku, plugin's own forge-verifier, no user rules, first answer), PostgreSQL packet p003 with 79 statements, 8 planted errors: 52 of 52 high-value or doubtful statements got a line of their own, 8 of 8 planted errors called wrong, 2 of 44 real ones dropped (both a little stronger than the source), 19 statements added. Cost of the packet reading 154,000 weighted tokens with later rounds, for a packet of about 9,400 tokens. The same 52 statements on review sheets, two readers: 52 of 52, 8 of 8, 4 real ones refused, 53,000. One run each.
- Corrections to the reader test: 6 of the 8 planted errors carried a doubt of the script, which the reader sees; only a7521be20 and aa2f67a42 were found without a hint. Packet and errors are those of the earlier test. First pass of the packet reading 132,000 weighted tokens, 22,000 after the first hand-back, where the session was stopped. That is 15 tokens per token of text for the second reading, against 9 in the SQLite trial, so READ went from 20 to 22 and the estimate stays rough: on this packet both readings would come to about 26.
- 2026-12-24, digester with and without omitClaudeMd on the same packet (SQLite p003, 6,000 tokens), with a copy of the user's CLAUDE.md and rules (175,709 bytes) as the project's CLAUDE.md. First request: 3,812 new tokens with the field, 69,157 without it. So the field saves about 65,000 new tokens for each worker started, and a tenth of that again for each further request.
- 2026-12-24, whole packet, first pass until the first hand-back, one run each: with omitClaudeMd 42,604 weighted tokens (25,099 new, 7,052 read again, 16,800 out, 3 requests), without it 293,592 (261,901 new, 69,155 read again, 24,776 out, 4 requests). Accepted statements 66 and 62, of high value 23 and 18, all 10 chunks answered by both. The slow computer let the cache expire between requests, so the rules were paid as new input more than once; on a fast one the gap is smaller, but at least the 65,000 tokens of the first request. The copy of the user's rules was deleted after the test.
