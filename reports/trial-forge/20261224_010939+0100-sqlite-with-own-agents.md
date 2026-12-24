# Trial forge with the plugin's own agents: SQLite performance

Card TRDD-YXVEHBNH, 2026-12-23 21:03 to 2026-12-24 01:06. Subject: SQLite performance for application developers, 5 topics, 7 sources, 24,513 tokens of text in 3 packets. Result: status COMPLETE.

COMPLETE holds for the plugin of that night only. Later checks (TRDD-SXB62QZI, TRDD-Z9GUO0NA) open MERGE again: nine left-out statements wait for a second reader and six settings for a decision.

## Verdict

The process runs from the map to the audit with its own agents. That the expert is better than the bare model is **not** well shown: one changed verdict would turn the result.

## How the run went

| | Session 1 | Session 2 |
|---|---|---|
| Plugin version | before f4769db | 96b4a58 |
| Stages | MAP to DRAFT | DIGEST (reopened) to AUDIT |
| End | stopped by the token limit | stopped by the main agent in CHECK, 0.09 million below its limit |
| Weighted tokens, plugin's agents | 2.57 million | 1.97 million |
| Weighted tokens, review tool of the machine | 1.21 million | 0.94 million |

The last step, `audit` and `check-plugin`, was run by the main agent with a repaired script (b8d84b5) on the saved workspace, without a model. The computer was overloaded during both sessions (load average 160 to 210 on 14 cores).

## Cost by kind of agent

Weighted tokens are new input, output and a tenth of what is read again from the cache. "After hand-back" is work that followed the first answer of a worker, nearly all of it caused by the review tool.

| Agent | Sessions | First pass | After hand-back |
|---|---|---|---|
| Forger (Sonnet) | 2 | 2,662,000 in 131 requests | |
| Digester (Haiku) | 3 | 280,000 | 89,000 |
| Verifier, packets (Haiku) | 3 | 219,000 | 80,000 |
| Verifier, statement sheets (Haiku) | 6 | 64,000 | 42,000 |
| Merger (Sonnet) | 5 | 145,000 | 96,000 |
| Verifier, draft (Haiku) | 3 | 71,000 | 56,000 |
| Examiner, questions and practice (Sonnet) | 2 | 159,000 | 45,000 |
| Verifier, exam keys (Haiku) | 3 | 48,000 | 22,000 |
| Examinees (Haiku) | 2 | 249,000 | 54,000 |
| Grader (Haiku, one Sonnet) | 7 | 109,000 | 49,000 |

Together 4.54 million. The forger takes 59 percent: each request reads its whole conversation again, which grew from 78,000 to 280,000 tokens in session 1. Of the output of the digesters 58 percent was thinking, of the packet verifiers 79 percent. A test of lower effort for the digester was undecided (TRDD-U1V2D25E).

## Exam

34 questions from the corpus, one run per arm, examinees Haiku, two blind graders, a third for 3 of 68 answers.

- Expert 94 percent, bare model 78 percent; on the 32 questions of the field 25 passed by both, 5 by the expert only, 0 by the bare model only, 2 by neither. Gain 16 points, 95% interval 0.3 to 29.1: "gain shown".
- With one win less the interval starts at -1.8, with one loss at -4.1: "not decided".
- Two of the five wins rest on keys that ask for a phrase; the bare model's advice was right in substance.
- 26 of the 34 answers of the expert speak of its references, so the graders could tell the arms apart. The check added later (TRDD-CYR2GFBI) finds such words in 30 answers and would refuse this exam before grading. The saved AUDIT.md of the trial does not say so.
- The review tool had the expert's examinee edit eight answers. Compared word by word: only source lines and notes were added. It had two graders write their file again; one verdict changed and was overruled by the third grader. No effect on the score was found.
- Knowledge beyond the corpus was not examined: the start prompt limited all source text to 25,000 tokens, and the forger applied that to the exam pages too.
- The practice cases were written, not run.

## Interventions

By the forger: page sections cut by hand and added as files; one lost statement restored; one merged passage edited; six refused statements given up with reasons (compared by the main agent: no whole statement lost, two details missing); one statement restored and withdrawn; two unusable verdict files deleted. By the main agent: a new session after the token limit, and the last step above.

## Defects found

| Card | Defect | State |
|---|---|---|
| XR85XWEQ | Refused high-value statements vanished at the next check | fixed |
| GYIGEP8Y | Guides showed the forger's folder on this machine as the path to write | fixed |
| OSH1W8VI | Workers were not told which file to read and which to write | fixed, live proof open |
| YSSF3Z8Y | Verdicts in the form of another review were ignored without a word | fixed, live proof open |
| 2HD0XNQ5 | A review sheet lacked the head of a list, and a true statement was refused | fixed, live proof open |
| HENI5UCD | The audit copied text that its source forbids to copy, so CHECK could not pass | fixed |
| CYR2GFBI, FLLLVRE0 | The expert's answers name its sources, so grading is not blind | fixed after the trial |
| MHB0MN69 | The score does not say how few verdicts carry it | fixed after the trial |
| LR1V05AQ | Exam keys ask for phrases | open |
| TCXE41SY | The expert is told to refuse questions that its references answer in part | fixed after the trial, the saved expert is unchanged |
| 5AGDIK39, TVABJAEA | A page with one heading cannot be narrowed; outline ignores scope | open |
| SXB62QZI | A drop reason may name a statement that speaks of something else. A later reading called 3 of the 9 reasons of this run wrong | fixed after the trial |
| 0ENBVNLT | A statement that is contradicted in part is lost as a whole: "a composite index helps only when the query filters on a leading prefix" is wrong about sorting, but right about filters | open |

## Limits of these figures

One small field, one run, two versions of the plugin, a review tool that made workers repeat work, and a source limit that left nine map questions open. The figures say what this run used, not what a larger corpus will use.
