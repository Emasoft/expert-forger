---
name: forge-verify
description: Check a forged plugin, examine its expert against a baseline, try whether its skills start, and write the audit. Use at the CHECK, EXAM and AUDIT stages, or to "test my expert agent", "is this plugin safe", "grade the forged plugin", "why does my skill not start".
---

# Verify the expert

`expert-forge` in this file stands for `"${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge"`. Write that full path in every Bash call: the bare name is not on PATH.

## 1. Check
```bash
expert-forge check-plugin
```
It runs the draft check, the validator (with `claude plugin validate` inside), the licence check against copied text, and the Cisco skill scanner when installed. Fix every error and warning, then run it again.
- `copied passages`: reword them in `merged/` or `draft/`, never in the output, then run `assemble`.
- Scanner findings in a plugin about security can be the subject itself. Read the line, decide, and record false alarms in the final report.
- `UNAVAILABLE` is not a pass. Say so.

For a second opinion on wording and triggers, start the `skill-reviewer` agent on one skill at a time.

## 2. Examine
The exam has two parts, scored apart. **Uses its corpus**: questions from verified statements. **Knows the field**: questions from the map alone, whose keys come from official pages the expert was not built from. Only the second can show missing or wrong knowledge.

1. Start `forge-examiner` with `Read: <ws>/map.tsv, <ws>/atoms.jsonl, <ws>/topics/` and `Write (does not exist yet): <ws>/exam/questions.jsonl`.
2. For each core topic, and each common topic that rests on skills or tutorials only, search the web for one official page that is not in the corpus: `expert-forge exam-source <url> --kind official --version 17`. Books, papers and standards count too. The command refuses a page the corpus holds. Do not read these pages, and never add them to the corpus afterwards: they would stop testing it.
3. Start another `forge-examiner` with the words "field exam", then `Read: <ws>/map.tsv, <ws>/brief.json, <ws>/exam/key/packets/` and `Write (does not exist yet): <ws>/exam/field.jsonl`.
4. `expert-forge exam-check`. A `note: no key found` asks for another page, if one exists. If a topic, or the whole field, has no official source: `exam-check --no-field "reason"`; what was not asked stands in the audit. The last note says how large a gain must be to show on this many questions. If that is more than you can expect, have more questions written now: after the hand-out it is too late.
5. When only the keys wait, start `forge-verifier` with the words "key review", then `Read: <ws>/exam/key-review.md` and `Write (may not exist yet; keep the lines it holds): <ws>/exam/key-review.jsonl`. Correct or drop the keys it calls wrong, then check again. An exam that fails its check cannot be handed out or scored.

From the hand-out (`exam-sheet` or `exam-export`) on, the questions, the keys and the exported eval cases are frozen: any later edit voids the answers. Hand out again before every new run and score every run, also a bad one: the script cannot see a run that you do not score, and picking the best of several is cheating.

Choose one way to run it:

**A. Official evals** (isolated sessions, real baseline). It calls models on the user's account: name the cost ceiling and get a yes first when you can ask.
```bash
expert-forge exam-export     # prints the next two commands with their paths; run them as printed
claude plugin eval <ws>/out/pg-expert --trust-plugin --runs 1 --max-cost-usd 5 --no-publish --output-dir <ws>/exam/results --json <ws>/exam/result.json
expert-forge exam-score --result <ws>/exam/result.json
```

A run that hits the ceiling gives no score and is still paid. Price one case first: add `--case "exam-<id>"` and other result paths, multiply by the number of cases, and set the ceiling from that. `--runs 3` steadies the score at three times the price; more questions do more for it.

**B. Subagents in this session.** Cheaper, less isolated.
1. `expert-forge exam-sheet` writes the questions without answers, and takes older exam cases with their keys out of the plugin.
2. Start two `general-purpose` agents with the same model, neither told about the other:
   - expert: "Read <ws>/out/pg-expert/agents/pg-expert.md and act as that agent. Its skills are the folders in <ws>/out/pg-expert/skills: open them with Read as it directs. Read nothing else in <ws> except exam/sheet.md. Answer every question in <ws>/exam/sheet.md. <RULES> <ws>/exam/answers-a.md."
   - baseline: "Answer every question in <ws>/exam/sheet.md from what you know. Open no other file and use no web tool. <RULES> <ws>/exam/answers-b.md."
   - Put the same words for `<RULES>` in every prompt: "Answer as you would answer the person who asks: what to do, and why. Do not say where you know it from: name no file, reference, source or skill, and not whether you had any. Say so when you do not know. Write the answers under the same headings to". The graders must not learn who wrote an answer.
   For several runs start fresh agents for each and number the files: `answers-a1.md`, `answers-b1.md`, `answers-a2.md` and so on. Three runs steady the score; more questions do more for it.
3. `expert-forge exam-grade` puts the answers on blind sheets, in mixed order and with control answers among them, and names what to start: two `forge-grader` agents for each sheet, always fresh ones. Run it again when they are done. It refuses answers whose words show that their writer had something to read; have a fresh examinee answer again, and edit nothing. It voids the work of a grader who failed a control, sends disagreements to a third grader (start that one with model sonnet), and says when the grading is complete. Never correct a verdict file, and never ask a grader to think again: a verdict changed under pressure is worth less than the first.
4. `expert-forge exam-score --expert a --model haiku --grader "forge-grader, haiku"`. Name the model the examinees really ran on, and who really graded, also when it was a stand-in: the audit repeats it.

**With the raw sources.** Whether digesting was worth it shows a third examinee: "Answer every question in <ws>/exam/sheet.md. You may read <ws>/packets/*.md, nothing else, and use no web tool. <RULES> <ws>/exam/answers-c.md." Then grade as usual and score with `--sources c`. The result is reported, not required.

## 3. Practice
The exam tests knowledge; way B does not even load the plugin. `expert-forge exam-practice` tries the loaded plugin: do its skills and its agent start on the right phrases, do they stay out of near misses, does it do its tasks?
1. Run it. It writes `<ws>/exam/practice.md` and names the `forge-examiner` to start with the word "practice".
2. Run it again. It checks the cases and prints two eval commands. They cost agent runs but no judge: name the ceiling and get a yes first when you can ask.
3. Run the commands as printed, then the `exam-practice --result ...` line after them.

A skill that does not start needs a better `description` in `plan.json`: the words of the people who have the problem. One that starts too often needs a boundary. Without this step the audit says that the plugin was never tried.

## 4. Repair
The score names weak topics and failed questions. Find where the answer was lost:
- not in `merged/<topic>.md`: a digest or source problem; go back to `forge-digest` or `forge-source`;
- in the reference but not used: routing or skill body; fix the skill, `forge-draft`;
- used but wrong decision: the agent's way of working is too vague; sharpen it;
- a failed field question: the corpus is thin or wrong there. Find a source on that map question, not the key page itself, and digest it. If a statement of the corpus contradicts the official answer, that statement is wrong: overrule it.

Fix the cause for the whole topic. Never write the expected answer into the plugin because a question asked for it: that games the exam. Repeat only after `expert-forge bump EXAM`; after 3 loops report the score as it is. The audit lists every hand-out, what came of it, and which questions or keys changed in between.

Only `gain shown` is a success. With the note `FRAGILE` it hangs on one or two verdicts: report it as "passed, but one other verdict would change that", and never as proof that the expert is better. `NOT DECIDED` means the lead can be chance: say that, never "it improves the model by 11%". Its remedy is a new exam with more questions, not another run of the same ones until the number fits. Each further exam also raises the chance that a pass is luck; the audit counts them. `NO GAIN` means the plugin adds less than 10 points on these questions. If they were fair, the honest result is that the model already knew this field, or that the corpus was too basic. `HARM` means the model does better without the plugin: do not hand it over as an expert. Tell the user.

## 5. Audit
```bash
expert-forge audit
expert-forge check-plugin
```
`AUDIT.md` is generated from recorded results; do not edit its numbers. After a scored exam `audit` also puts its questions and keys into `evals/` of the plugin and names the command that repeats the exam. Report to the user: path, how to load it, score and gain, gaps, unavailable tools, and what would improve it most.
