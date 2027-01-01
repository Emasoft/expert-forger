---
name: forge-draft
description: Design and write the expert plugin from merged topics. Use at the DRAFT stage, to write plan.json, the expert's agent file and its skills, or to repair weak topics after an exam.
---

# Draft the expert

`expert-forge` in this file stands for `"${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge"`. Write that full path in every Bash call: the bare name is not on PATH. The rules that hold in every stage are in the skill `forge-router`: load it first if you have not.

Knowledge is in the references. What makes the plugin an expert is the agent and the skills on top: how to approach a case, what to check first, when to refuse.

## 1. Plan
Write `plan.json` in the workspace:

```json
{
  "name": "pg-expert",
  "description": "Use this agent for PostgreSQL performance: slow queries, bloat, autovacuum, index choice, configuration of versions 14 to 17. Start it before you act yourself.",
  "version_covered": "17",
  "author": "Name",
  "license": "MIT",
  "tools": "Skill, Read, Grep, Glob, Bash",
  "skills": [
    {"name": "tune-vacuum", "description": "Diagnose and fix table bloat and autovacuum. Use for growing tables, \"autovacuum is slow\", transaction id wraparound. Load it before the first command and before you answer, also when you think you know the answer.", "topics": ["vacuum", "wraparound"]}
  ],
  "agent_topics": []
}
```

- One skill per task a user brings, not per book chapter. 3 to 8 skills. Each merged topic goes into one skill; `assemble` refuses a plan that loses one, or that gives two skills one name.
- You can change the plan later. `assemble` takes the skills that it no longer names out of the plugin, and what was written for them stays in `draft/`: move what still holds into the new draft. It names files that somebody edited or added in such a skill and leaves them: put them into the plan or delete them, or they ship unchecked. Keep `draft/`: if `assemble` says that no draft is known to hold the text of a file, `out/` may have the only copy. Put the old draft back, or move the text into a draft with its marks; then delete the file in `out/` and assemble again. Until then it stays as it is, also with `--force`.
- A small corpus (merged topics under about 4,000 tokens together) needs no skills: list the topics in `agent_topics`.
- `tools`: `Skill` always, or the agent cannot open its own skills. Add only what the tasks need: Bash to run diagnostics, Write and Edit to change files.
- `version_covered`: only numbers that a source (title, version or year), a statement or the subject gives as a version; `assemble` refuses others. If a source lacks its version, add it again with `--version`, or say in words what the plugin covers.
- Descriptions decide whether anything is ever loaded. Say what it does, then `Use for` with the words, symptoms and error texts users type. Two skills must not share a phrase. Then say when: a skill ends with "Load it before the first command and before you answer, also when you think you know the answer.", the agent with "Start it before you act yourself." A model that knows the field does the task by itself otherwise: of 12 phrases for a Git expert 3 started it without these sentences, and all 12 with them (Haiku, one run each; for a SQLite expert it was 2 of 14 and 14 of 14). Under 400 characters.

```bash
expert-forge assemble
```
It writes the agent and skill skeletons to `<ws>/draft/` and renders the plugin into `<ws>/out/`: references, manifest, README, SOURCES.md, and the drafts without their marks. Write only in `draft/`. Run it again after every change in `draft/` or `merged/`.

**Every block you write ends with a mark**, one per paragraph, list item, table or code block:
- `<!-- a:a1b2c3d4,a5b6c7d8 -->`: the statements it rests on. Copy the ids from `merged/<topic>.md`. Numbers and names in backticks must occur in those statements.
- `<!-- method -->`: it says how to work and states no fact of the field ("Ask for the plan before you advise").

If no statement says it, you know it from memory: leave it out, or find a source. Each part with an open line needs text: `check-draft` refuses a heading under which nothing stands. A heading of your own is read as a part of the block below it, so it may claim no more than that block.

## 2. Write the agent
Replace each `TODO-FORGE` in `draft/agents/<name>.md`, from the merged files only.

- **How you work** is the most valuable part. Write the path a senior follows: what to establish before advising (version, size, constraints), which question splits the cases, what to try first and why, how to confirm the result, when to stop and ask. Concrete to this field; "analyse the problem carefully" teaches nothing.
- **Rules that always hold**: the few whose violation causes damage, each with its reason and its statements; `method` is not accepted here.
- Values, limits and tables stay in references. The agent file is paid on every run; keep it under 2,500 tokens.
- Leave the `Limits` section in place.

## 3. Write the skills
Replace each `TODO-FORGE` in `draft/skills/*/SKILL.md`.

- The body is the procedure for that task: entry check, branches ("if X, read `references/<topic>.md` and do Y"), steps, the sign of success, the most frequent mistakes.
- Do not repeat what a reference says; say when to open it.
- Put what must hold during the whole task at the top: after a compaction Claude Code keeps only the first 5,000 tokens of a skill.
- Where the statements name what to do instead, say it beside each "do not".
- Under 200 lines. There is no minimum: 20 good lines are enough.

## 4. Check the draft
```bash
expert-forge assemble && expert-forge check-draft
```
Fix the blocks it names. Then start one `forge-verifier` with the three lines that the check prints, "draft review" first. Run `check-draft` again. A block you change afterwards is reviewed again, the others are not.

## 5. Extras, only when a task needs them
Load the matching skill before writing one: `command-development`, `hook-development`, `mcp-integration`, `plugin-settings`. For questions of layout or frontmatter: `plugin-structure`, `agent-development`, `skill-development`. Write scripts yourself, from what `merged/` says; never copy code out of the corpus. Have the expert call its scripts by the variable for its own folder, quoted: a dollar sign followed by `{CLAUDE_PLUGIN_ROOT}/...`. Claude Code fills it in when a skill loads, so skills like this one show you the forger's folder, `${CLAUDE_PLUGIN_ROOT}`: never write that path into the expert, `validate` refuses it. A plugin's `bin/` folder is not reliably on PATH.

Add a `LICENSE` that fits SOURCES.md: share-alike sources quoted in the output bind it.

Next: skill `forge-verify`.
