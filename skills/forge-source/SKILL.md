---
name: forge-source
description: Define what the expert must know and collect its sources. Use at the MAP and SOURCES stages, to "find skills on this machine" or "on GitHub" about a field, to add books, PDFs, docs or URLs, or to fill knowledge gaps.
---

# Map the field and collect sources

`expert-forge` in this file stands for `"${CLAUDE_PLUGIN_ROOT}/scripts/expert-forge"`. Write that full path in every Bash call: the bare name is not on PATH. The rules that hold in every stage are in the skill `forge-router`: load it first if you have not.

## 1. Knowledge map
The map decides what the expert will be good at. Write `map.tsv` in the workspace, tab-separated:

```
topic	priority	title	questions
vacuum	core	Vacuum and bloat	When must autovacuum be tuned? | How do you recognise bloat? | What breaks if it falls behind?
```

- Start from the tasks: what will people bring to this expert? Each task needs the topics that decide it.
- 8 to 25 topics. `core`: without it the expert fails its tasks. `common`: often needed. `rare`: good to have.
- Questions are what a senior would ask a candidate. Cover how to choose and what goes wrong, not only what things are.
- Look at the contents page of one good book or the official docs before you settle the map, so that you do not miss an area you do not know. Extend the map when digestion proposes new topics.

Show the map to the user when you can; it is the cheapest moment to change direction.

## 2. Find sources
| Where | Command |
|---|---|
| This machine: skills, agents, commands, plugins | `expert-forge discover-local <terms>` |
| GitHub: repositories and SKILL.md files | `expert-forge discover-github <terms>` |
| Files and folders the user names | `expert-forge add <path> --kind book --license "..."` |
| Web | search, then `expert-forge add <url> --kind official --version 17 --date 2026-09-25` |

Search several times with different words: the field, its tools, its main tasks. Read the descriptions, not only the score. The size counts what the forger would read, not images or installed packages. `discover-local` walks the folders where Claude Code and Codex keep skills. If `lokii` is installed, it also lists skills from anywhere else on the disk with one of your words in their path, below a line that says so: these can be old copies or work of others, so look at one and its licence before you add it. Lines that start with `#` say what was not searched or not shown. Never search the whole disk with `find`.

```bash
expert-forge add ~/.claude/skills/postgresql-best-practices
expert-forge add-github owner/repo --path skills/pg-tuning
expert-forge add ~/Books/internals.pdf --kind book --date 2024 --version 16
```

- Skills and agents give working procedures and pitfalls. Books give principles. Official docs give current values. An expert needs all three; none replaces another.
- A versioned subject needs the official changelog or release notes of the newest version, or old advice wins by number.
- Let `add` fetch the URL. A page read through WebFetch is a summary, not a source. If the site needs JavaScript or a login, record it: `expert-forge skip <url> "login"`.
- Give a kind, date and version when you know them: they rank conflicting claims, and the plan may name only versions that a source, a statement or the subject gives. Kinds: official, standard, changelog, book, paper, guide, skill, agent, repo, tutorial, notes, qa.
- Licence decides use. Permissive and Creative Commons BY: may be quoted. All others, and unknown: facts in new words, enforced by a check. Only whole licence names count, and the nearest statement wins: a closed skill in an open repository stays closed (`in new words only: ...` in the output). A Markdown file with a `license:` line speaks for itself. A book or office file in a folder takes no licence from the folder, also not from `--license`: to quote one, add it by itself. `--license own` is for the user's own material and covers all of it, except files that say otherwise. Never add pirated copies or pages behind a paywall.
- `add-github` takes documents, and code only where it belongs to a skill or a plugin. `--include 'docs/**/*.md'` takes what matches and nothing else; it can be given several times.
- `left out` in the output of `add` names what was not copied, and why: links, files that cannot be read or may hold keys, tool folders, the workspaces of runs, and build output beside a project file. If such a folder holds knowledge, for example `app/dist/ (build output beside package.json, 12 documents in it)`, add it by itself: `expert-forge add <path>/app/dist`, or `add-github owner/repo --path app/dist`. The audit lists the rest.
- To read a source again, because it has changed, its licence is now known or it was skipped, use the same `add` or `add-github` once more. It keeps its id. Run `ingest` and `packets` afterwards: only sections whose text has changed are digested again. What you said before (kind, title, date, version, licence) holds until you say otherwise, and the output repeats it.
- `expert-forge remove <sid>` takes a source out. Text written from it still stands in `merged/` and in the plugin: run `ingest`, then follow `status`. Until no text rests on it, `assemble` and `check-draft` refuse the topic. If its licence allowed no copy, the copy check goes on looking for its words.
- Do not add the plugin you are forging or the forger itself.

## 3. Enough?
Stop adding when each core topic has an official or book source and one practical source. More of the same costs tokens and adds duplicates. The real test comes after digestion: `expert-forge topics` lists topics without knowledge; come back here for those only.

Then: `expert-forge ingest`, skill `forge-digest`.
