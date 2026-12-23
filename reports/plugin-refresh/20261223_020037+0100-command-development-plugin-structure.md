# Refresh: command-development + plugin-structure

`claude plugin validate`: exit 0, "Validation passed with warnings", 0 `inlineShell` lines (before: 14). The warnings are outside this file set.

Chapters: S = skills-reference, M = plugin-manifest-reference, A = add-components-to-a-plugin, C = plugin-commands-reference. CD = command-development, PS = plugin-structure.

| File | Old statement | New statement | Chapter:line |
|---|---|---|---|
| CD all files | `$1` = first argument | `$0` = first; examples shifted (shell scripts in testing-strategies keep `$1`) | S:487, S:510-512 |
| CD SKILL.md | 14 live inline commands | written with BANG, explained once | S:722 |
| CD SKILL.md | "options: $3" takes all remaining words | one quoted argument | S:510 |
| CD advanced-workflows | `${1:-staging}` defaults | unsupported; default stated in prose | S:487, S:512 |
| CD SKILL.md, frontmatter-reference, README, examples | `allowed-tools` restricts tools | pre-approves only; `disallowed-tools` removes | S:424, S:617 |
| CD SKILL.md, frontmatter-reference | model: sonnet/opus/haiku only | any `/model` value or `inherit` | S:426 |
| CD SKILL.md, frontmatter-reference | SlashCommand tool | Skill tool (tool name as used in the skills chapter) | S:422 |
| CD SKILL.md, frontmatter-reference | field list incomplete | when_to_use, arguments, user-invocable, disallowed-tools, effort, context, agent, background, hooks, shell added | S:417-430 |
| CD several | Task tool | Agent tool | brief (known errors) |
| CD SKILL.md, plugin-features | `/build (project:ci)`, `/foo (plugin:name)` | `/ci:build`, `/plugin-name:foo` | S:468, A:695 |
| CD SKILL.md, plugin-features | `plugin.json` at plugin root | `.claude-plugin/plugin.json` | M:48 |
| CD SKILL.md, plugin-features | `CLAUDE_PLUGIN_ROOT` is an environment variable of commands | substituted in content; not set in Bash tool commands | M:593-595 |
| CD plugin-features | paths with spaces need no quoting | quote in shell commands | M:604, A:801 |
| CD plugin-features | state in `${CLAUDE_PLUGIN_ROOT}/cache` | `${CLAUDE_PLUGIN_DATA}` | A:1073-1074 |
| CD plugin-features, marketplace | plugin commands can collide, add a prefix | namespaced, no prefix needed | S:228 |
| CD references, examples | inline commands run conditionally, inside `if`, or can fail and continue | all run at load, failure aborts: `\|\| true` added or Bash tool used | S:720, S:761-770 |
| CD examples/plugin-commands | `claude /command-name args` to test | `claude --plugin-dir <path>`, then type the command | C:889 |
| CD testing-strategies | validator rejects other models | also accepts inherit and `claude-*` | S:426 |
| PS SKILL.md, manifest-reference | manifest required | optional | M:48 |
| PS SKILL.md, manifest-reference | custom paths supplement defaults | per key: replace, add, merge | M:431 |
| PS SKILL.md, manifest-reference, examples | `agents` takes directories | `.md` files only | M:168 |
| PS SKILL.md, component-patterns, examples | hooks.json events at top level | wrapped in `"hooks"` | M:280 |
| PS SKILL.md, manifest-reference, examples | unquoted `${CLAUDE_PLUGIN_ROOT}` in hook commands | quoted | M:604 |
| PS SKILL.md | component folders incomplete | bin/, workflows/, output-styles/, themes/, monitors/, .lsp.json, settings.json added | M:620-650 |
| PS SKILL.md, manifest-reference | manifest keys incomplete | userConfig, experimental, lspServers, workflows, channels and others added | M:140-180, M:449 |
| PS SKILL.md, manifest-reference | name: only lowercase/digits/hyphens, no reserved names | actual rules and reserved prefixes | M:183-195 |
| PS manifest-reference | version must be semver, default 0.1.0 | string, not checked, no default | M:206 |
| PS manifest-reference, advanced-plugin | author string; repository object | author object; repository string | M:149, M:151 |
| PS component-patterns | nested command folders not discovered | discovered, `:`-namespaced | A:695 |
| PS SKILL.md, examples | agent `capabilities` field; `name: Code Standards`; `version` in skills | supported fields only; kebab-case names | A:750, S:409 |
| PS SKILL.md | restart / next session to apply changes | `/reload-plugins` | C:863, A:833-840 |

## Not checked (left as they were)

- AskUserQuestion limits (header 12 chars, 2-4 options, 1-4 questions).
- `/help` labels "(project)", "(user)", "(plugin-name)".
- `$IF(...)` pseudo-syntax in examples: not found in the chapters read.
- Debug log path `~/.claude/debug-logs/latest`.
- Unquoted `argument-hint: [a] [b]`: validator accepted it in a scratch test.
- `Bash(git:*)` syntax, `allowed-tools: "*"`, "`Bash` alone is incorrect".
- Full hook event list; hook exit codes (standard-plugin's Stop script uses `exit 1` to "block").
- `${VAR:-default}` in `.mcp.json`.

## Note for the orchestrator

`$0`/`$1` in command-development SKILL.md are live placeholders if the skill is invoked with arguments. Not escaped (`\$0`), decide if wanted.
