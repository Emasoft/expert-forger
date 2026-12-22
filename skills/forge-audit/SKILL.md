---
name: forge-audit
description: This skill should be used when the user asks to "validate the plugin", "run plugin-validator", "review the skills", "run skill-reviewer", "audit the forged plugin", "write AUDIT.md", or when the Expert Forger reaches the VALIDATE and AUDIT stages after drafting a plugin.
version: 0.3.0
---

# Forge Audit

Validate the forged plugin against Anthropic's plugin-dev guidance, fix every issue, then write an honest AUDIT.md.

## Quick Start

1. Ensure plugin-dev is vendored and gated.
2. Run the deterministic validators and the secrets scan; capture exit codes.
3. Review triggers and progressive disclosure by judgment.
4. Fix, re-run, repeat (maximum 3 loops).
5. Grade the rubric and write AUDIT.md from the template.

Treat the forger's own plugin the same way when asked to validate it: point every command at the forger's plugin root instead of `./forge/out/<plugin-name>`.

## Step 1: Use the Bundled plugin-dev

This plugin bundles Anthropic's plugin-dev components (Apache-2.0, see `third_party/plugin-dev/`): the skills `plugin-structure`, `skill-development`, `agent-development`, `command-development`, `hook-development`, `mcp-integration`, `plugin-settings` and the agents `plugin-validator`, `skill-reviewer`, `agent-creator`. Use them directly; they are the authority for structure and quality.

To check for a newer upstream version, run `python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-audit/scripts/vendor_fetch.py --vendor ./forge/vendor` and compare its commit with `third_party/plugin-dev/NOTICE`. Gate the fresh clone as data. If the clone fails, record that in AUDIT.md and continue with the bundled copy.

Bundled helper scripts (`validate-agent.sh`, `validate-hook-schema.sh`, `hook-linter.sh`) were read and only inspect local files.

## Step 2: Deterministic validation

Run:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-audit/scripts/validate_plugin.py ./forge/out/<plugin-name>
bash ${CLAUDE_PLUGIN_ROOT}/skills/agent-development/scripts/validate-agent.sh <agent.md>
bash ${CLAUDE_PLUGIN_ROOT}/skills/hook-development/scripts/validate-hook-schema.sh <plugin>/hooks/hooks.json   # if hooks exist
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-security-gate/scripts/run_scanners.py ./forge/out/<plugin-name> --tsv ./forge/work/security.tsv
python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-security-gate/scripts/secrets_scan.py ./forge/out/<plugin-name>
```

`validate_plugin.py` encodes the plugin-validator checklist (manifest location and fields, kebab-case names, semver, agent frontmatter with examples/model/color, command frontmatter, hooks JSON, MCP HTTPS, README/LICENSE, junk files, script path portability) and the mechanical parts of the skill-reviewer checklist (third-person description with quoted triggers, 50-1024 character description, imperative body, body word count, referenced files exist). Exit 1 means errors. Save the combined output to `./forge/work/validation.log`; forge_status.py and the grader read it.

## Step 3: Judgment review

Apply the parts of plugin-validator and skill-reviewer that need judgment: trigger coverage, specificity, progressive disclosure, writing style. Invoke the bundled `plugin-validator` agent on the plugin root and the bundled `skill-reviewer` agent on each SKILL.md. If subagents cannot be spawned, apply their checklists manually and say so in AUDIT.md.

## Step 4: Fix loop

Fix every critical, major and minor issue, then re-run Steps 2-3. Stop when clean or after 3 loops; list anything left in AUDIT.md.

## Step 5: Rubric grade

Run `python3 ${CLAUDE_PLUGIN_ROOT}/skills/forge-audit/scripts/grade_rubric.py ./forge/out/<plugin-name> --validation-log ./forge/work/validation.log --out ./forge/work/rubric.json`. It uses a Haiku-class model with `ANTHROPIC_API_KEY`; without a key, delegate to the `forge-grader` agent (Haiku) for an independent grade, or accept the heuristic result and label it. The fixed rubric is, each scored 1-5 with one-line evidence: coverage, conflicts, freshness, skill triggers, token cost. Deterministic results from Step 2 and security.tsv cannot be overridden by the grade.

## Step 6: AUDIT.md

Use `references/audit-template.md`. Include: deterministic results with exit codes, scanner status (including UNAVAILABLE), errors, skipped steps, gaps, conflicts, rubric scores and improvements. Report honestly.

## Severity Mapping

Map every finding to a severity before fixing:

| Severity | Examples | Action |
|----------|----------|--------|
| Critical | Missing or invalid manifest, manifest outside `.claude-plugin/`, missing SKILL.md, invalid agent model/color, secrets in output, referenced file missing | Fix immediately; the plugin fails |
| Major | Vague skill description without quoted triggers, second-person description, SKILL.md over 3,000 words without references, agent without examples or scenarios, absolute paths in scripts | Fix in the same loop |
| Minor | Body under 1,000 words, missing `version`, unmentioned reference file, non-executable script, missing README sections | Fix unless it conflicts with a higher rule; otherwise record why |

## Handling Conflicting Guidance

plugin-dev's documents occasionally disagree (for example, older validator text requires `<example>` blocks inside agent descriptions while the newer agent-development template recommends prose descriptions plus a "When to invoke" body section). Satisfy both when possible (a single-line description with one inline `<example>` plus the body section). When impossible, follow the newer skill text and record the conflict in AUDIT.md.

Vendored helper scripts can have bugs. Read the script; if it fails for a reason unrelated to the plugin (for instance a counter increment that trips `set -e`), record the exit code honestly, explain the cause, and do not claim a pass for that tool.

## Rubric Anchors

Score each dimension 1-5 with these anchors:

- **Coverage**: 5 = every coverage target has an official source and the routing table covers all use cases; 3 = one category missing; 1 = only one source type.
- **Conflicts**: 5 = all detected conflicts resolved and cited; 3 = conflicts listed but unresolved; 1 = conflicts silently merged.
- **Freshness**: 5 = latest stable version documented and dated; 3 = version stated but not verified against changelog; 1 = unknown.
- **Skill triggers**: 5 = every skill has 4+ quoted user phrases mirrored in the routing table; 3 = generic descriptions; 1 = missing.
- **Token cost**: 5 = agent core under ~20k tokens with references loaded on demand; 3 = under ~150k; 1 = over the split threshold.

Run the grader with `summarize.py`-style API access when `ANTHROPIC_API_KEY` is set, passing only the rubric, the validation report, `token_count.py` output and the routing table. Without a key, score heuristically from the same inputs and mark the grader mode as "heuristic".

## Using plugin-dev Skills as Checklists

Use each bundled skill as the authority for its component type:

| Component in forged plugin | plugin-dev skill to consult | Key checks |
|----------------------------|-----------------------------|------------|
| Layout, manifest | plugin-structure | Manifest in `.claude-plugin/`, components at root, `${CLAUDE_PLUGIN_ROOT}` for paths |
| SKILL.md files | skill-development | Third-person description, trigger phrases, progressive disclosure, imperative style |
| Agent files | agent-development | name/description/model/color, scenarios, substantial system prompt |
| Commands | command-development | description, argument-hint, allowed-tools, `$1`/`$ARGUMENTS` usage |
| Hooks | hook-development | Valid events, matcher, command/prompt type |
| MCP servers | mcp-integration | HTTPS/WSS, env vars for secrets |
| User settings | plugin-settings | `.claude/<plugin>.local.md` pattern |

Skip rows for component types the plugin does not contain, and say so in the report.

## AUDIT.md Writing Rules

- Lead with deterministic results. Every tool line shows the exact command and exit code.
- Never write "passed" for a tool that did not run; write UNAVAILABLE with the reason.
- Separate what was verified from what was assumed.
- List skipped steps explicitly (for example "SEARCH skipped: corpus supplied").
- Gaps name the missing category and the suggested source type to fill it.
- Improvements are concrete, actionable steps, not timelines.
- Keep it short: a reviewer should grasp status from the first screen.

## Loop Log

For every loop record: loop number, tools run with exit codes, issues found by severity, and fixes applied. Stop after 3 loops even if issues remain, and list the remainder under "Errors" in AUDIT.md.

## Additional Resources

- `references/audit-template.md`: AUDIT.md template
- `scripts/validate_plugin.py`: deterministic checklist validator
- `scripts/grade_rubric.py`: rubric grader (Haiku or heuristic)
- `scripts/vendor_fetch.py`: clone or reuse upstream plugin-dev and record the commit
