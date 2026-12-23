# Refresh: agent-development, skill-development, three agents

Results: validator exit 0 on all 9 files in agents/; scratch file without model/color: exit 0; scratch file with magenta: exit 1; shellcheck -S error: no findings.

Chapters: SUB = subagents-reference, SK = skills-reference, HK = hooks-reference, PC = plugins-creation.

| file | old | new | chapter:line |
|---|---|---|---|
| validate-agent.sh | `((x++))` counters (exit under set -e) | `x=$((x+1))` | shell behaviour |
| validate-agent.sh | missing field line aborted the script (grep under pipefail) | missing fields tolerated | shell behaviour |
| validate-agent.sh | model, color required | optional; usage text updated | SUB:312 |
| validate-agent.sh | models inherit/sonnet/opus/haiku | plus fable, claude-* | SUB:322 |
| validate-agent.sh | magenta valid; unknown color warned | 8 colors; other color is an error | SUB:333 |
| validate-agent.sh | YAML-list tools reported as "all tools" | reported as list | SUB:320 |
| agent-development/SKILL.md | model (required), 4 options | optional; plus fable, full ID, default order | SUB:312, 322, 376-378 |
| agent-development/SKILL.md | color (required), magenta | optional; 8 colors; purple | SUB:312, 333 |
| agent-development/SKILL.md | tools: array; all tools if omitted; `["*"]` | string or list; tools available to subagents; `["*"]` removed; Skill/Agent caveat | SUB:320, 523, 626 |
| agent-development/SKILL.md | name limits stated as rules | labelled plugin convention; documented limits added | SUB:318 |
| agent-development/SKILL.md | namespace `agent-name`, `plugin:subdir:agent-name` | `plugin-name:agent-name`, `plugin-name:subdir:agent-name` | SUB:197 |
| agent-development/SKILL.md | five fields only | other fields listed; fields ignored for plugin agents | SUB:254, 318-334 |
| complete-agent-examples.md | Magenta | Purple | SUB:333 |
| agent-creation-prompt.md | color list with magenta | 8 colors | SUB:333 |
| agent-creator.md | color magenta (frontmatter and guide) | purple; orange, pink noted | SUB:333 |
| agent-creator.md | models sonnet/haiku/inherit; "omit for full access" | opus, fable, full ID; inherits subagent tools; Skill/Agent caveat | SUB:320, 322, 523, 626 |
| plugin-validator.md | no built-in validator step | `claude plugin validate <path>` first | SK:1188 |
| plugin-validator.md | command `description` must exist; `allowed-tools` array | recommended; string or list | SK:409, 424 |
| plugin-validator.md | agent needs model, color; old model/color lists | optional; current lists; plugin-ignored fields | SUB:254, 312, 322, 333 |
| plugin-validator.md | skill needs name, description; no size rule | all optional; 1,536 cap; under 500 lines; no minimum | SK:409, 417-419, 553 |
| plugin-validator.md | each hook has `matcher`; types command/prompt | matcher optional; five types | HK:225, 422 |
| plugin-validator.md | unquoted ${CLAUDE_PLUGIN_ROOT} | quoted in shell form | HK:636 |
| skill-reviewer.md | name, description required; `when_to_use` deprecated | none required; `when_to_use` current; `version` ignored | SK:409, 417-419 |
| skill-reviewer.md | description >500 chars too long | 1,536 listing cap | SK:418-419 |
| skill-reviewer.md | body 1,000-3,000 words, substantial | under 500 lines, no minimum | SK:553 |
| skill-development/SKILL.md | name, description, frontmatter required | optional / recommended | SK:409 |
| skill-development/SKILL.md | metadata always in context; body <5k words | 1,536 cap, disable-model-invocation exception; under 500 lines | SK:418-419, 553, 587 |
| skill-development/SKILL.md | `name: Skill Name` (command name with a space; inference) | `name: skill-name` | SK:417 |
| skill-development/SKILL.md | no field list, arguments, shell injection | added one line each | SK:409-424, 486-487, 722 |
| skill-development/SKILL.md | commands not mentioned; plugin invocation absent | one mechanism; `/plugin-name:skill-name` | SK:33, 181 |
| skill-development/SKILL.md | `cc --plugin-dir` | `claude --plugin-dir` | PC:123 |
| skill-development/SKILL.md | checklist: name field, substantial body, <5k words, <3,000 words | description; no minimum; under 500 lines | SK:409, 553 |

Note: `\$ARGUMENTS` and `\$0` in skill-development/SKILL.md carry a deliberate backslash so the placeholders stay literal when the skill loads (SK:516). Not a typo.

## Not checked (left as is)
- `<example>` blocks in agent descriptions (documentation silent).
- "The exact prompt from Claude Code" claim (agent-development references).
- Length limits for agent descriptions and system prompts; word-count and third-person style guidance.
- skill-creator-original.md: describes packaging (`init_skill.py`, `package_skill.py`, zip); its required name/description not changed.
- MCP and manifest field rules in plugin-validator (outside assigned chapters).

## Found, not fixed
- skill-development/SKILL.md is 644 lines, over the 500-line limit it now states.
- agent-development references `scripts/test-agent-trigger.sh`, which does not exist.
- plugin-validator.md and skill-reviewer.md end with a stray code fence and leftover chat or closing text.
- validate-agent.sh still errors on names outside 3-50 alphanumeric/hyphen (stricter than SUB:318) and warns when `<example>` is absent, while the skill teaches prose descriptions.
