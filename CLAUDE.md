# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Claude Code plugin that forges other plugins: expert agents built from a digested corpus. Markdown (agents, skills, commands) plus one Python command, `scripts/expert-forge`, that uses only the standard library (3.9+). The one exception is `scripts/forgekit/uce_worker.py`: it runs in an environment of its own that `setup-concepts` makes in the data folder of the plugin.

## Commands

```bash
claude --plugin-dir .                                     # load the plugin
scripts/expert-forge validate . --strict                  # main check; includes `claude plugin validate`
cd tests && python3 -B -m unittest -q                     # all tests, a few minutes
cd tests && python3 -B -m unittest -q test_digest.Merge   # one class
```

`python3 -B` keeps `__pycache__` out of the tree; the validator treats it as an error.

## Architecture

Every rule of a run is in `skills/forge-router`, once: `commands/forge.md` runs in the main conversation and never sees the agent file. Each stage has a skill (`forge-source`, `forge-digest`, `forge-draft`, `forge-verify`) and one or more `expert-forge` steps.

- **State is files.** A run lives in `./forge/<name>/` in the user's directory, never in the plugin. `expert-forge status` runs the checks and compares contents; a stage is done when its check passes, not when its file exists.
- **Models write, scripts judge.** Workers (`forge-digester`, `forge-verifier`, `forge-merger`, `forge-examiner`, `forge-examinee`, `forge-grader`) write to fixed paths. `check-atoms`, `check-merge`, `exam-check` and `exam-score` decide whether that is accepted. The formats in the agent files and in `scripts/forgekit/digest.py` and `exam.py` must change together.
- **What a result is about:** `state.py` gives each row of `checks.jsonl` a hash of what the check looked at, and `made.json` holds what INGEST, TOPICS, EXAM, PRACTICE and AUDIT were made from. A result counts only while that is the same. When a check opens a new file, name it in `INPUTS`; `tests/helper.py` watches the checks of the workspace in every test and fails otherwise. It does not watch `validate`, the skill scanner and the steering check, which look at the plugin only. A score is about the plugin and its questions with their keys. A later change of answers or grades, or of the statements and pages behind the keys, does not end it. Never compare file times: a copy is new, and a deleted file leaves none.
- **Evidence chain:** source `sid` → chunk `c…` → statement (atom) `a…` → `<!-- a:… -->` mark in `merged/<topic>.md` and in `draft/` (agent and skill text) → `provenance.tsv`. `check-draft` also needs a verdict of a second reader for each drafted block; the block id is a hash of its text and statements. Ids are hashes of content, so adding a source changes no existing id. Do not make them positional.
- **Standing:** `firm_ids` (book rank or higher) and `unconfirmed` are computed from the sources, never written by a model. `assemble` turns a mark that cites only unconfirmed statements into a visible label. After the merge only a verdict `same` or `overruled` confirms a community statement, and a verdict does not decide about a firm statement that no merge has cited or dropped yet.
- **Meaning:** a script refuses only what it can prove wrong (`unproven`: a number or unit that the section lacks). `doubts` marks signs of a changed meaning, and `second_reading` keeps DIGEST open until a second worker has read every high-value statement and decided every doubt. Do not turn a doubt into a refusal: about a third of the good statements carry one.
- **Exam:** `questions.jsonl` rests on firm statements (book rank or higher), `field.jsonl` on the map and on pages in `exam/key/`, a separate workspace whose sources may not overlap the corpus. The `optional` points of a key are never graded. `exam-sheet` gives each arm a folder `forge/arm-<hex>/` (a = expert, b = baseline), and `exam-grade` moves their answers into `exam/`. Never let corpus and key mix: a corpus error must not become its own answer key. `exam-grade` mixes the answers of both arms and controls on sheets; a block id must never depend on who wrote the answer.
- **Examined from outside:** `init --examine PLUGIN` sets `examines` in `brief.json`, and `foreign(ws)` is then that plugin. Such a run has no sources and no statements, so it has the field exam only, its own short list of stages, and its audit in the workspace. Never write into that plugin and never load it.
- **Reading files:** `convert.py` turns each format into Markdown-like text; `pages.py` gives a PDF its code and tables back and `rtf.py` spells letters by code page before pandoc sees them. What a reader leaves out goes into a note, never silently. A block of a PDF replaces only whole lines with exactly the same words: keep that rule, it is why nothing can be lost there. `fingerprint()` must name every module that decides what `convert()` returns, or an old result is kept.
- **Licence chain:** `licence.py` recognises whole names only and stores our name for a licence, never the words of the source. A book is known by the ending of its file or by signs near the start of its text (`published()`), and takes no licence from its folder. `reuse_mode()` sets `verbatim` or `summarize` on a source, `parts` sets a stricter mode on folders and files inside it; the strictest one on the way to a file holds. Packets tell the worker, `check-atoms` limits copied runs, `check_overlap()` tests the finished plugin.
- **Untrusted text:** `gate.py` withholds passages that try to steer a reader, labels risky patterns and everything inside code, and defuses chat markers. It never drops a file for one phrase and never cuts text it did not match. It is a filter, not a protection. Names, descriptions and error texts that `sources.py` prints go through `told()`. `check-merge` holds each line of `merged/` that asks to run a script, or to write a file that steers an assistant or a shell, until `merged/approved.tsv` records the yes of the user.
- **Guard:** `hooks/scripts/guard_exec.py` refuses to run corpus files, lets only the workers it names read them, and lets those write only into a run and never into its `out/`. The examinee is the exception: it writes `answers-*.md` in its folder `arm-<hex>` beside the run, and reads nothing in `exam/` but the sheet and the answers of a third arm (`test_arms.py` gives the lines of `exam-sheet` to the guard); a new `forge-*` worker must be added there. It follows a command as the shell does, and refuses a corpus path to every command that is not listed as one that only looks (`LOOKERS`, `READERS`). A folder is a run when `brief.json` and `map.tsv` lie in it, whatever its name.
- **Picking skills:** `concepts.py` calls the worker with one JSON object; the forger never imports numpy. Vectors are kept under a hash of the encoded text, so a change of `gist()` makes every skill new: thousands are then encoded again. The files of the model and the runtime are pinned by hash. Never let a model read the installed skills to choose among them.
- **Classifier:** `classify.py` asks `llm-ext classify verify` and holds no key and no name of a model. It is off until the user agrees, and it may only add doubts: it never lets a statement or a merged passage pass, and a missing answer changes nothing. `check-atoms` and `check-merge` keep their answers in a file each, or a merge would end the result of the digestion. As a second reader and as a grader it was measured and refused (TRDD-YNAHMXVD); do not give it such a part without a new labelled set.
- **Merged passages:** `check_merge` compares the text between two marks with the statements of its own mark. A number that they lack is refused; `bends` and the classifier only send a passage to a second reader ("merge review"). Their limits come from 525 honest and 60 altered passages (TRDD-5V5GPHSI); measure again before you change one.
- **Reviews:** each second reader gets an answer file of its own (`ask_review`), because one that was asked to keep the lines of others did not.
- `forgekit/validate.py` holds the platform facts (colors, events, hook types) in one dated block; `PYTHONPATH=scripts python3 -B -m forgekit.validate FOLDER` compares it with saved pages of the documentation (hooks.md, sub-agents.md, skills.md), so change the block and `FACTS_READ` together. It checks what the official validator accepts silently: a `tools` list without `Skill`, 1-based `$1`, examples that execute when a skill loads.

## When changing things

- `AUDIT.md` of a forged plugin is generated by `expert-forge audit` from `checks.jsonl`. Never write a result there by hand.
- Bundled plugin-dev components: correct facts only, and record the change in `third_party/plugin-dev/NOTICE`. The validator reports their style findings as notes.
- `out/` is rendered from `draft/` and `merged/`, and `check-draft` fails when it differs. `assemble` does not overwrite a file edited by hand; `--force` does, except written drafts and the written text of a run without drafts. One line of a written draft is not the writer's: `description` comes from `plan.json`, and `assemble` renews it and prints the old one. It deletes files of a skill that the plan no longer names, but only those that are still as it wrote them and, for an agent or `SKILL.md`, whose draft exists: without a draft the file in `out/` is the only copy. `assembled.json` then holds an empty hash for it, and nothing replaces it, `--force` included, until somebody deletes it or a draft says the same. Keep all of that; it protects finished work.
- Work is tracked as TRDD cards in `design/tasks/`.

## Releases and open work (2027-01-01)

- A version that only fixes faults may be released without asking the user (TRDD-JN3HVTX0). New features and every paid `claude plugin eval` need a yes.
- Release only when all jobs on GitHub pass and the tests, the strict check, CPV and a search of the history for private data are clean. Then: tag, GitHub release with the section of `CHANGELOG.md`, and `gh workflow run update-submodules.yml -R Emasoft/emasoft-plugins -f plugin=expert-forger`. The marketplace follows `main`.
- Open: 0.5.4 is on `main` but has no tag and no release (TRDD-FWCSKUFO). The publishing pipeline is an untested draft.
- The tools for these checks, the trial runs, the labelled sets and the draft of the pipeline are in the private repository `Emasoft/expert-forger-dev`. Copy its `scripts_dev`, `reports_dev` and `design_dev` into this checkout, where git ignores them. The tools were written for macOS.
- The user declined a forge of a whole book, and postponed new names for `claude-plugins-validation` (issue 414) and `claude-menu-system` (issue 5).
