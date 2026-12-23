---
name: forge-verify
description: Check a forged plugin, examine its expert against a baseline, and write the audit. Use at the CHECK, EXAM and AUDIT stages, or to "test my expert agent", "is this plugin safe", "grade the forged plugin".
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
Start `forge-examiner`: read `<ws>/map.tsv` and `<ws>/topics/`, write `<ws>/exam/questions.jsonl`. Wait until it has finished, then `expert-forge exam-check`. From the hand-out (`exam-sheet` or `exam-export`) on, the questions and the key are frozen: any later edit voids the answers.

Choose one way to run it:

**A. Official evals** (isolated sessions, real baseline). It calls models on the user's account: name the cost ceiling and get a yes first when you can ask.
```bash
expert-forge exam-export
claude plugin eval <ws>/out/pg-expert --trust-plugin --runs 1 --max-cost-usd 5 --json <ws>/exam/result.json
expert-forge exam-score --result <ws>/exam/result.json
```

**B. Subagents in this session.** Cheaper, less isolated.
1. `expert-forge exam-sheet` writes the questions without answers.
2. Start two `general-purpose` agents with the same model, neither told about the other:
   - expert: "Read <ws>/out/pg-expert/agents/pg-expert.md and act as that agent. Its skills are the folders in <ws>/out/pg-expert/skills: open them with Read as it directs. Read nothing else in <ws> except exam/sheet.md. Answer every question in <ws>/exam/sheet.md; write the answers under the same headings to <ws>/exam/answers-a.md."
   - baseline: "Answer every question in <ws>/exam/sheet.md from what you know. Open no other file and use no web tool. Write the answers under the same headings to <ws>/exam/answers-b.md."
3. Start `forge-grader` with `questions.jsonl`, both answer files as arms `a` and `b`, output `<ws>/exam/grades.jsonl`. Do not say which is which.
4. `expert-forge exam-score --expert a`.

## 3. Repair
The score names weak topics and failed questions. Find where the answer was lost:
- not in `merged/<topic>.md`: a digest or source problem; go back to `forge-digest` or `forge-source`;
- in the reference but not used: routing or skill body; fix the skill, `forge-draft`;
- used but wrong decision: the agent's way of working is too vague; sharpen it.

Fix the cause for the whole topic. Never write the expected answer into the plugin because a question asked for it: that games the exam. Repeat only after `expert-forge bump EXAM`; after 3 loops report the score as it is.

`NO GAIN` means the plugin adds nothing on these questions. If they were fair, the honest result is that the model already knew this field, or that the corpus was too basic. Tell the user.

## 4. Audit
```bash
expert-forge audit
expert-forge check-plugin
```
`AUDIT.md` is generated from recorded results; do not edit its numbers. Report to the user: path, how to load it, score and gain, gaps, unavailable tools, and what would improve it most.
