---
name: forge-draft
description: This skill should be used when the user asks to "draft the expert plugin", "write the agent and skills", "assemble the plugin", "write a routing table", "create the plugin manifest", or when the Expert Forger runs the DRAFT and VERIFY stages and must produce a plugin that follows Anthropic's plugin-dev structure.
version: 0.3.0
---

# Forge Draft

Assemble the forged plugin from decisions, then hand-finish the manifest, agent, skills and README so they pass plugin-dev validation on the first loop.

## Step 1: Assemble the Skeleton

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-draft/scripts/assemble.py \
  --decisions ./forge/work/decisions.tsv --chunks ./forge/work/chunks.jsonl \
  --summaries ./forge/work/summaries.jsonl --name <subject>-expert \
  --description "Expert on <subject> ..." --out ./forge/out/<subject>-expert
```

Output: `.claude-plugin/plugin.json`, `agents/<name>.md` with KEEP/CONDENSE content and a routing table, and `skills/<use-case>/{SKILL.md,references/}`. Generated descriptions are placeholders; validation fails until they are rewritten.

## Step 2: Manifest

Follow `references/templates.md`. Required: kebab-case `name`. Add `version` (semver), `description`, `author`, `license` (compatible with source licenses), `keywords`. The manifest lives only in `.claude-plugin/`; components stay at the plugin root.

## Step 3: Agent

Use plugin-dev's agent-development rules (vendored in `./forge/vendor/`):

- Frontmatter: `name` (3-50 chars, kebab-case), single-line `description` starting "Use this agent when…" with trigger scenarios and one inline `<example>`, `model: inherit`, a valid `color`, minimal `tools`.
- Body opens "You are an expert on <subject>…", then: scope and default version, core knowledge (KEEP/CONDENSE), a "When to invoke" section, the routing table, version notes, known gaps, and the rule to cite sources.
- Keep the core under ~20k tokens. Over ~150k, split by the routing table into more skills.

## Step 4: Skills

For each use case:

- Frontmatter: `name` equal to the directory name; `description` in third person ("This skill should be used when the user asks to …") with 4-8 quoted phrases users actually type; `version`.
- Body in imperative form: purpose, procedure or decision steps, key facts, and an "Additional Resources" list naming every reference file.
- References hold the detail; one topic per file, each under ~10k tokens.
- Aim for 1,000-3,000 words in each body; never above 5,000.

With several use cases, add a router skill (`<subject>-router`) whose body maps question types to skills, and mirror it in the agent routing table so routing and skill triggering agree.

## Step 5: Optional Components

Add only when the subject calls for them; consult the matching plugin-dev skill:

- Commands (command-development) for repeatable user actions, e.g. `/<subject>-lookup`.
- Hooks (hook-development) only for enforceable safety rules.
- MCP servers (mcp-integration) only when a live API is essential; HTTPS only, secrets from environment variables.
- Settings (plugin-settings) for user-specific defaults such as preferred version.

## Step 6: README, LICENSE, Attribution

README: purpose, components, default version, supported languages, install line, known gaps. LICENSE compatible with sources. Add `SOURCES.md` listing every kept source (URL, date, version, license) from sources.jsonl, so attribution requirements are met.

## Step 7: VERIFY

1. No placeholders remain: `validate_plugin.py` reports no placeholder markers left by assemble.py.
2. Sizes: `token_count.py ./forge/out/<name>` (exit 2 means a file is over the limit).
3. Facts: pick five facts from the agent and skills, locate their chunk ids (`<!-- cid source -->` markers), and confirm against chunks.jsonl lines. Fix any drift.
4. Licenses: no verbatim text from summarize-only sources.
5. Run the security gate on the output (sanitize report-only, secrets scan, scanners).

Strip the `<!-- cid source -->` markers only after VERIFY, or keep them as citations if the user wants traceability.

## Writing the Agent Body

Structure the body so the most-used knowledge comes first:

1. **Identity and scope** (3-5 lines): subject, default version, what is out of scope, the rule to cite sources and to say "not in my corpus" instead of guessing.
2. **When to invoke**: 2-4 scenarios in prose, matching the description.
3. **Routing table**: question type to skill, using the same quoted phrases as the skill descriptions.
4. **Core knowledge**: KEEP and CONDENSE content grouped by concept, not by source. Merge overlapping summaries into one paragraph per concept and keep the `<!-- cid source -->` markers until VERIFY ends.
5. **Version notes**: one line per breaking change between supported versions.
6. **Known gaps**: OCR-derived content, skipped paywalled sources, unresolved conflicts.

Prefer short declarative facts, tables for enumerations, and one canonical example per concept. Remove marketing language and duplicate explanations.

## Writing Skill Descriptions That Trigger

- Collect real phrasings from the corpus: Q&A thread titles, tutorial headings, error messages users paste.
- Use 4-8 quoted phrases mixing verbs ("configure", "migrate", "debug") and nouns (feature names, error codes).
- Add one clause naming the situation ("or when a <subject> deployment fails with …").
- Avoid overlap: two skills must not share the same quoted phrase. When they would, the router skill takes the phrase and routes.
- Keep descriptions under 500 characters; push detail into the body.

## Licensing in the Draft

- Content from permissive-license sources may appear verbatim in references with attribution in SOURCES.md.
- Content from share-alike sources makes the derived reference share-alike; note it in SOURCES.md and choose a compatible plugin license.
- Summarize-only sources appear only as paraphrase; never paste their sentences.

## Common Drafting Mistakes

- Skill descriptions written in second person or without quoted triggers.
- Long tables pasted into the agent body instead of references.
- Routing table names that do not match skill directory names.
- Absolute paths in scripts or commands; use `${CLAUDE_PLUGIN_ROOT}`.
- Copying restrictive-license text verbatim.

## Hand-off

Continue with `forge-audit` for VALIDATE and AUDIT.

## Exit Checklist

- [ ] Manifest valid, kebab-case name, semver version, license compatible with SOURCES.md.
- [ ] Agent frontmatter complete; body has scope, When to invoke, routing table, core knowledge, version notes, known gaps.
- [ ] Every routing-table entry names an existing skill directory; every skill appears in the routing table.
- [ ] Every SKILL.md lists all of its reference files; no reference over ~10k tokens.
- [ ] README, LICENSE and SOURCES.md present.
- [ ] VERIFY steps 1-5 completed and recorded for AUDIT.md.

## Troubleshooting

- **assemble.py rejects a decision**: fix the value in decisions.tsv (only the five options are valid) or add the missing MOVE_TO_SKILL target.
- **Unknown chunk id**: decisions.tsv and chunks.jsonl are out of sync; re-run prefill after re-chunking and re-apply decisions.
- **Validator reports missing references**: a SKILL.md lists a file that assemble.py did not create; rename the pointer or the file so they match.
- **Skill never triggers in testing**: rewrite its description with phrases users actually typed, then re-run the skill-reviewer checklist.

## Additional Resources

- `references/templates.md`: manifest, agent, skill and router templates
- `examples/sample-run.md`: end-to-end command sequence
- `scripts/assemble.py`: skeleton assembler
