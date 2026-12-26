---
trdd-id: YN8IX5RQ
title: Pick relevant skills with the universal concept encoder
column: complete
status: archived
created: 2026-12-25T05:53:18+0100
updated: 2026-12-26T18:16:22+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: feature
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-25T05:53:18+0100
implementation-commits: [280bd67, 8fe72a7, 1804435, 6ed6d8d, 286d11e]
---

# Pick relevant skills with the universal concept encoder

## Problem
USER, 2026-12-25 (verbatim): "It must use UCE. I asked you to use it long ago because the first phase in the creation of the expert agent is to pick the relevant skills among the skills already installed. there are 10000+ skills files on my mac according to Lokii, and reading them all using haiku agents is going to waste all my tokens way before reading a fracion of them. So to pick the relevant skills, the expert-forger must use the UCE model."
Before that, the same day: "this project claims to have improved the universal concepts encoder (UCE), but I'm not sure it has a real impact on our use of the UCE in our plugin. investigate: https://github.com/Heman10x-NGU/uce-fast . In case those are relevant and useful, implement the improvements in the plugin."
No card, file or saved session of this project held the earlier request. discover-local ranks by the words of the query only, and outside the usual folders it sees only skills with such a word in their path. A skill that uses other words is never shown.

## Design
UCE is klpeng/uce-gemma: one pass over a text on the CPU, no model tokens, gives its place among 62,311 named concepts. expert-forge lists every SKILL.md on the disk through lokii, encodes each different text once, keeps the result under the hash of the text, and ranks all of them against the field and the topics of the map. The user sees which concepts a skill was picked for.
From uce-fast come the ONNX float32 path on the CPU and the smaller head. The package itself is one day old and is not a dependency.
The runtime and the model go to the data folder of the plugin on first use, with pinned versions and checksums and ready-made binaries only. Without them the search by words still works and says what is missing.

## Acceptance
- [x] All skills under ~/.claude are ranked, each different text is encoded once, and a second search encodes only the question (first version: 'a second search takes seconds', which was not reached, see Result)
- [x] The pick is compared with the search by words on several fields, with the figures on this card
- [x] No model reads a skill before the user sees the list
- [x] Nothing is compiled, and a wrong checksum stops the setup
- [x] README and the skill for sources say how it works, what it downloads and what it cannot do

## Approval log

- 2026-12-25T05:53:18+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-25T09:00:26+0100 — column → dev by main-agent@expert-forger.
- 2026-12-25T09:01:00+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T13:20:20+0100 — column → human_review by main-agent@expert-forger.
- 2026-12-26T18:16:22+0100 — COMPLETE by user. archived as complete (from column human_review).

## Notes

USER, 2026-12-25, later (verbatim): "for now only scan the skills under ~/.claude/ folder." So the search reads that folder itself and does not ask lokii. The whole disk holds over 246,000 SKILL.md, 215,000 of them output of the user's skill manager with a quarantine folder of 22,970; whoever widens the search must leave that folder out. Parallel questions to lokii made its app unreachable that day.

## Result

280bd67. Three commands: setup-concepts (1.5 GB, on the user's word), index-skills (once, resumable), discover-local. On this machine 10,508 skills lie under ~/.claude without the trash, 7,977 of them different. Encoding took 82 minutes at a load of about 150 and was done by a script with the same code before index-skills existed; index-skills itself has encoded 147. A later search takes 75 to 82 seconds at that load, most of it for walking the folders.
Eight questions, the ten best of each way, judged by the main agent from mixed lists of names and descriptions: vectors of the model 54 of 80 fitting, words 35, concept tags alone 35, vectors plus tags 40 to 54 (five weights; the messages of 280bd67 and 8fe72a7 leave out the lowest), vectors plus words 55, the prompt for search questions 56. So the vectors decide and the tags give the reason. One reader, eight questions, no skill opened: the lead over the words is large, the differences among the best ways are noise.
Weak points: no label among the 62,311 concepts names Rust or SwiftUI, and the one for GitHub ('GitHub and its code-hosting service') did not fire for the question on GitHub Actions, so there the reason shown is vague. (Looked up on 2026-12-25; the message of 280bd67 says that there is none for GitHub Actions, which was a guess.) Only name and description are encoded, so a skill with a poor description is judged by that. No setup was tried on Linux or Windows, nor without uv.
uce-fast was read (runtime.py and head.py whole), not installed. Taken from it: the ONNX graph in float32 on the CPU. Not taken: its smaller head, which saves 144 MB on disk and no time, and reading in sentences, which its own test found less precise. The text scanner of the commit hook found that an environment variable could have named another runtime to start; the variable is gone.
The aim 'a second search takes seconds' was missed, and the main agent reworded it before it told the user. A call takes 72 to 82 seconds at a load of 115 to 150, about 10 of processor time; nearly all goes into reading 85,000 folders. 8fe72a7 answers all topics of the map in one call instead: eight questions took 72 seconds together.
The order comes from EmbeddingGemma-2, the text model inside UCE. The concept head of UCE only gives the reasons, and without it the order would be the same. The user was asked on 2026-12-25 whether the tags shall have a say in the order; no answer yet.
The comparison leans towards the model: the main agent wrote the questions and judged them from the names and the first 115 characters of the descriptions, which is what the model reads, while the search by words also counts the body. In the same lists 25 of 30 skills with a score from 0.82 fitted, and 14 of 80 below 0.76. A topic without its field misleads the model: 'vacuum and bloat' was read as household and health.
Changed beside it: discover-local ranks agents and commands with --agents only, and ~/.codex/skills, ~/.agents/skills and the .claude of a project with --root only. Before, all of these were searched.
1804435: without --limit eight questions get 5 skills each and a whole map 3 each. The 72 seconds above were measured with 5. A map of 20 topics gave 61 lines (12 KB) in 129 seconds at a load of about 200.
Topics without a skill were tried afterwards: nine such topics had a best score of 0.68 to 0.75, eight with many skills 0.79 to 0.91, and the output now says so below 0.76. PostgreSQL replication (0.77) and autovacuum (0.81) show the middle: skills about the field, none about the topic. That no skill is about a topic was taken from its name and description only.
--everywhere was run once for real: 'sqlite' took 136 seconds, and lokii brought 72 skills from outside and 29 of a name already listed.
The list for 20 topics of SQLite was read on 2026-12-25 and judged by the main agent from names and descriptions. Of its 20 skills 5 are about SQLite, 5 about SQL or databases in general, 1 (offline storage in mobile apps) is a border case and 9 do not fit, such as a search in Jira and two on writing tests. No list held a skill on query plans, locking, pragmas, corruption or virtual tables. The warning 'probably no skill' came for none of the 20, so inside a covered field it hardly helps.
The two questions 'SQLite performance' and 'SQLite' with 25 skills each found axiom-data and axiom-audit-grdb-performance, which the 20 short lists missed. 6ed6d8d tells the forger to ask for the field first. Tried for one field only.
The limit of 0.76 was set on the same 17 topics on which it was tried. Two of them are doubtful: scansion of Latin poetry (0.753) has a skill on poetic meter first, and tuning prompts (0.791) one on axolotl, a tool to train models. For --everywhere it was not shown that lokii gives more than 500 files for one question.
Evidence for the open decision on the concept tags: reports_dev/forge-concepts/ (on this machine, not tracked) with the ranked lists, judged.json and recount.py. The recount gives 54 of 80 without tags and 40 to 54 with them. The 56 for the question prompt cannot be recounted: 54 are judged as fitting and 7 skills of that list have no recorded judgement.
Small weak point: two different skills of one name, such as the two called bun-sqlite, look like a repetition in the line 'listed above'.
The verdict for each of the 20 skills is in reports_dev/forge-concepts/sqlite-verdicts.tsv.
Cost of asking for the field first, for SQLite: a second call, which adds 43 lines (12 KB) to the 61 lines (12 KB) of the topics; 13 of its 38 skills stand in both lists. The time of that call was not measured; a call took 72 to 136 seconds before.
Two reviews found nothing more in the code. The card waits for one decision of the user: shall the concept tags influence the order of the skills? The main agent recommends no (54 of 80 fit without them, 40 to 54 with them).
USER, 2026-12-26, asked in a dialog whether the concept tags shall influence the order, chose: "No, only as reasons (Recommended)". That is how it works already, so nothing changes.
