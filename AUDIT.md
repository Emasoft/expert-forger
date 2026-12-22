# AUDIT: expert-forger v0.3.0

Date: 2026-12-20. Authority: Anthropic plugin-dev v0.1.2, commit c9308d8f85c0dd11919e9c9620743e5246980241 (2026-12-18). Now **bundled** under Apache-2.0 (see `third_party/plugin-dev/`). Full command output is in `validation-final.log`.

## Why 0.3.0
In 0.2.0 the agent and skills referred to 9 components that weren't in the package: plugin-dev's 7 skills plus the `plugin-validator` and `skill-reviewer` agents. They only resolved if plugin-dev happened to be installed. Four forge stages were also merged into one skill, and the Haiku workers, scanner runner, guard hook and helper commands were missing.

| Area | 0.2.0 | 0.3.0 |
|------|-------|-------|
| Skills | 3 | 14 (7 forge stage skills incl. router + 7 bundled plugin-dev) |
| Agents | 1 | 6 (expert-forger-agent, forge-summarizer [haiku], forge-grader [haiku], plugin-validator, skill-reviewer, agent-creator) |
| Commands | 1 | 4 (/forge, /forge-status, /forge-scan, /forge-audit) |
| Hooks | 0 | 1 (PreToolUse Bash guard: never execute downloaded/vendored/quarantined code) |
| Scripts | 10 | 17 (+ forge_status, coverage_check, prefill_decisions, run_scanners, grade_rubric, vendor_fetch, guard_exec) |
| Dangling references | 9 (unchecked) | 0, now enforced by validate_plugin.py |

## Deterministic checks (final run, not overridable)
| Check | Exit | Result |
|-------|------|--------|
| `validate_plugin.py --strict .` (plugin-validator + skill-reviewer checks, incl. new cross-reference check) | 0 | 0 errors, 0 warnings. 35 upstream findings listed separately |
| `validate-agent.sh` on each of 6 agents (bundled plugin-dev script) | 0 ×6 | All checks passed |
| `validate-hook-schema.sh` on the `.hooks` object of hooks.json | 0 | All checks passed (see note 2) |
| `jq -e .name .claude-plugin/plugin.json` | 0 | valid |
| `secrets_scan.py .` | 0 | 0 findings |
| `sanitize.py --report-only` on all .md | **1** | Flagged: AUDIT.md L12 (in 0.2.0's text), forge-security-gate/SKILL.md L33/L117, references/patterns.md L5/L8. Checked by hand: all are documentation of the patterns being detected, not live content. Kept |
| `run_scanners.py .` | 0 | All 3 scanners UNAVAILABLE (see below). An exit code of 0 here does **not** mean a pass |
| Guard hook tests | n/a | `bash forge/sources/x.sh` DENY, `curl … \| bash` DENY, `grep … forge/sources/a.md` allow |
| Script smoke tests | 0 | forge_status (exit 3 after loop 4, as designed), coverage_check (exit 1 on gaps, as designed), prefill (1723 rows), grade_rubric, vendor_fetch (reused) |

## Third-party scanners
| Scanner | Status | Reason |
|---------|--------|--------|
| Cisco skill-scanner | UNAVAILABLE | Sandbox policy denied the install command; not on PATH |
| Snyk agent-scan | UNAVAILABLE | Same |
| NVIDIA SkillSpector | UNAVAILABLE | Same |
Fallback used: sanitize.py and secrets_scan.py. This does not replace the named scanners.

## Notes and conflicts
1. **Bundled agents were modified (recorded in NOTICE):** plugin-validator, skill-reviewer and agent-creator had multi-line (block-scalar) descriptions that plugin-dev's own validate-agent.sh cannot parse. It also quits on the first warning because `((n++))` under `set -e` returns 1 when n is 0. I converted each description to a single line with one inline `<example>` and moved the original examples word for word into a "When to invoke" body section.
2. **plugin-dev contradicts itself on the hooks format:** plugin-structure and hook-development require the plugin wrapper `{"hooks": {...}}`, while validate-hook-schema.sh only accepts the settings format (exit 5 on the wrapper). I validated the inner object instead.
3. **Upstream findings, not counted:** 35 items in the bundled plugin-dev skills, left unmodified. They are illustrative example file names in skill-development, unlisted reference files in command-development and plugin-structure, a 3,143-word skill-development body, second-person phrasing, and example absolute paths. These belong to Anthropic's source, not this plugin.
4. **Placeholder emails:** `devops@company.com` in plugin-dev examples. The secrets scanner's allowlist now covers placeholder domains.

## Rubric (grade_rubric.py, grader mode: heuristic; no ANTHROPIC_API_KEY)
| Dimension | Score | Note |
|-----------|-------|------|
| coverage | 4 | All stages have a skill; bundled authority skills |
| conflicts | 4 | Two plugin-dev conflicts found and recorded |
| freshness | 2 | Heuristic penalty: no sources.jsonl for a self-build. plugin-dev commit is 2 days old |
| skill_triggers | 5 | 4+ quoted triggers per skill |
| token_cost | 5 | All agents ~7.6k tokens. The whole plugin is ~159k tokens, but skills and references load only on trigger |

## Gaps and skipped steps
- The third-party scanners did not run (UNAVAILABLE).
- `plugin-validator` and `skill-reviewer` could not be started as live subagents here. Their checklists ran through validate_plugin.py, and validate-agent.sh and validate-hook-schema.sh ran for real.
- Untested: OCR (no tesseract) and API modes (no key) for summarize.py and grade_rubric.py. The forge-summarizer and forge-grader agents have not been exercised live.

## Improvements
- Install the three scanners where policy allows, then run `/forge-scan .`.
- Run the bundled `plugin-validator` and `skill-reviewer` agents live in Claude Code.
- Report the validate-agent.sh `set -e` bug and the validate-hook-schema.sh wrapper mismatch upstream.
- Test triggers of the 7 forge skills with real prompts.
