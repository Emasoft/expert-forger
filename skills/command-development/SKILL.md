---
name: command-development
description: This skill should be used when the user asks to "create a slash command", "add a command", "write a custom command", "define command arguments", "use command frontmatter", "organize commands", "create command with file references", "interactive command", "use AskUserQuestion in command", or needs guidance on slash command structure, YAML frontmatter fields, dynamic arguments, bash execution in commands, user interaction patterns, or command development best practices for Claude Code.
---

# Command Development for Claude Code

> **Paths in this guide:** `<PLUGIN_ROOT>`, `<PLUGIN_DATA>`, `<PROJECT_DIR>` and `<SKILL_DIR>` stand for variables: write a dollar sign followed by `{CLAUDE_PLUGIN_ROOT}`, `{CLAUDE_PLUGIN_DATA}`, `{CLAUDE_PROJECT_DIR}` or `{CLAUDE_SKILL_DIR}`. They are not written out here because Claude Code would fill in the folders of this machine when it loads the guide. Files under `references/` and `examples/` show the real form.

`\$0` and `\$ARGUMENTS` in this file carry a backslash so that loading the skill does not replace them. Leave the backslash out in a real command.

> **Note:** The `.claude/commands/` directory is a legacy format. For new skills, use the `.claude/skills/<name>/SKILL.md` directory format. Commands and skills are one mechanism; a skill directory can also hold supporting files, and files in `.claude/commands/` do not accept the `name` and `paths` fields. See the `skill-development` skill for the preferred format.

## Command Basics

A slash command is a Markdown file (`.md`) containing a prompt that Claude executes when invoked. No frontmatter is needed for basic commands.

### Commands are Instructions FOR Claude

When a user invokes `/command-name`, the command content becomes Claude's instructions. Write directives TO Claude about what to do, not messages TO the user:

- Correct: `Review this code for SQL injection and XSS. Provide line numbers and severity ratings.`
- Incorrect: `This command will review your code. You'll receive a report.` (tells the user what will happen, instructs nothing)

No shell reads the body: `if [ ... ]; then`, `echo` or `exit` in it is only text. Write the condition as a sentence, and let Claude run what has to run with the Bash tool.

### Command Locations

| Kind | Location | Scope | Label in `/help` |
|------|----------|-------|------------------|
| Project (shared with team) | `.claude/commands/` | that project | "(project)" |
| Personal | `~/.claude/commands/` | all projects | "(user)" |
| Plugin | `plugin-name/commands/` | when the plugin is installed | "(plugin-name)" |

### Organization and Namespacing

`review.md` is `/review`. Subdirectories namespace commands: `.claude/commands/ci/build.md` is `/ci:build`. Keep a flat structure for a small set (5-15 commands, no clear categories), subdirectories for 15+ that fall into clear categories.

Plugin commands are discovered automatically from `commands/`: `commands/foo.md` is `/plugin-name:foo`, `commands/utils/helper.md` is `/plugin-name:utils:helper`. No plugin prefix is needed in the name. Use descriptive action names with hyphens, not generic ones (test, run).

## YAML Frontmatter

```markdown
---
description: Review code for security issues
allowed-tools: Read, Grep, Bash(git:*)
model: sonnet
argument-hint: "[pr-number] [priority]"
---

Review this code for security vulnerabilities...
```

| Field | What it does |
|-------|--------------|
| `description` | Shown in `/help`; clear and actionable, under 60 characters. Default: first non-empty line of the prompt |
| `allowed-tools` | Pre-approves tools: Claude can use them without asking during the turn that invokes the command. It does not restrict other tools (`disallowed-tools` removes tools). Space- or comma-separated string or YAML list; default none, so your permission settings apply. `Bash(git:*)` is Bash for git commands only; `*` is all tools (rarely needed) |
| `model` | `sonnet`, `opus`, `haiku`, any other `/model` value, or `inherit`. Default: inherits from the conversation |
| `argument-hint` | Expected arguments, shown in autocomplete. Quote several: `"[a] [b]"` |
| `disable-model-invocation` | `true` (default false): Claude cannot invoke it through the Skill tool; it is also left out of Claude's context and cannot be preloaded into subagents. For manual-only commands |
| `when_to_use` | Extra trigger text, appended to `description` |
| `arguments` | Names for positional arguments, used as `$name` |
| `user-invocable` | `false` hides it from the `/` menu; only Claude invokes it |
| `disallowed-tools` | Tools removed while the command is active |
| `effort` | `low`, `medium`, `high`, `xhigh` or `max` |
| `context`, `agent`, `background` | `context: fork` runs it in a subagent of type `agent`; `background: false` waits for the result |
| `hooks` | Hooks registered when the command is invoked |
| `shell` | `bash` (default) or `powershell` for inline commands |

Open [frontmatter-reference.md](references/frontmatter-reference.md) for the full specification of a field, complete examples and common YAML errors.

## Dynamic Arguments

`\$ARGUMENTS` is all arguments as one string. Positional arguments are 0-based: `\$0` (or `\$ARGUMENTS[0]`) is the first, `\$1` the second, and so on. Quoting is shell-style, so `"two words"` is one argument. A placeholder with no argument stays as literal text. If arguments are passed and no placeholder receives one, Claude Code appends `ARGUMENTS: <value>` to the command.

```markdown
---
description: Deploy a service
argument-hint: "[service] [environment] [options]"
---

Deploy \$0 to \$1 environment with options: \$2
```

`/deploy api staging "--force --skip-tests"` expands to `Deploy api to staging environment with options: --force --skip-tests`.

Say in the prompt what to do when an argument is missing or invalid, for example: `PR number: \$0` followed by `If no number stands there, explain the usage instead: /review-pr [number]`.

## File References

`@path` includes a file's contents, so Claude reads it before processing the command. The path can be fixed (`Review @package.json and @tsconfig.json for consistency`) or an argument (`Review @\$0 for potential bugs`). Use project-relative or absolute paths.

## Bash Execution in Commands

A command can run bash inline to gather context (git status, repository state) before Claude processes it.

**Syntax:** BANG`command` at the start of a line or after whitespace. BANG stands for an exclamation mark throughout this skill, so that the examples do not run when the skill loads. The command runs before Claude sees the content.

**Two things abort the whole invocation,** so that Claude sees none of the command:

- A command that may not run. It never prompts for permission: outside auto mode, one that is not already allowed, as read-only or by your permission rules, aborts (pre-approve it with `allowed-tools`).
- A non-zero exit, except exit 1 of a search or comparison (`grep`, `rg`, `find`, `diff`, `test`, `git grep`, `git diff`), which is a normal result. Append `|| true` to any other command expected to fail.

**Never put an argument into an injected command.** `\$0` and `\$ARGUMENTS` are pasted into the text before the shell runs it. A quote or a semicolon in the argument then becomes part of the command, quoting `\$0` does not help, and nobody is asked. Name the command and the argument in the text instead, and have Claude run it with the Bash tool: Claude quotes the argument, and the permission rules apply. Inject only commands without arguments, such as `git status`.

```markdown
---
description: Test a file in the context of the changes
argument-hint: [test-file]
allowed-tools: Bash(git:*), Bash(npm test:*)
---

Files changed: BANG`git diff --name-only`

Use the Bash tool to run `npm test` on the file \$0, quoted as one argument.
```

The check of this plugin (`expert-forge validate`) refuses a command or skill that runs something on loading, unless its frontmatter says `shell-injection: intended`. Add that line only where you mean it; Claude Code ignores it.

Pre-approve narrowly: `Bash(git:*)`, not `Bash(*)`. Name a script after its interpreter: `Bash(node:*)` approves any code, `Bash(node path/to/script.js:*)` that script.

## Plugin-Specific Features

Plugin commands can use `<PLUGIN_ROOT>`, which Claude Code replaces with the plugin's absolute path when it loads the command. It is not set in the environment of commands Claude runs through the Bash tool. Use it for every plugin file (scripts, config, templates), never a hardcoded or relative path:

```markdown
---
description: Analyze using plugin script
argument-hint: [file]
allowed-tools: Bash(node "<PLUGIN_ROOT>/scripts/analyze.js" *)
---

Template: @<PLUGIN_ROOT>/templates/report.md

Use the Bash tool to run `node "<PLUGIN_ROOT>/scripts/analyze.js"` on \$0, quoted as one argument.
Report the findings following the template.
```

A skill (`skills/<name>/SKILL.md`) finds its own scripts and files with `<SKILL_DIR>`, the folder of that skill, not of the plugin.

A command can also coordinate the plugin's other parts:

- **Agents** (in the plugin's `agents/`): name the agent; Claude launches it with the Agent tool.
- **Skills** (in the plugin's `skills/`): mention the skill by name to have Claude invoke it.
- **Hooks**: they run automatically on tool events. The command can prepare state for them and tell Claude how to read their output.

Open [plugin-features-reference.md](references/plugin-features-reference.md) for the two path variables, exact grants for plugin scripts, examples with configuration, templates, several scripts, environments and kept results, commands that use agents, skills and hooks, and checks before the work.

After a compaction Claude keeps only the first 5,000 tokens of each invoked skill or command, within 25,000 for all of them: put what must last at the top.

## Commands for Other Users

- Say what should happen, not which program of your machine does it ("copy it to the clipboard with the program of this platform; if there is none, print it").
- Name the tools it needs, have Claude check them with `command -v`, and say what to do without one.
- Give each setting a default. If a file such as `.claude/plugin-name.local.md` can change it, say so.
- Make a second run harmless: look first whether the work is done already.
- Usage notes, a changelog and help for people belong in the README of the plugin. The text of the command goes to Claude at each call.

## Trying a Command

Call it with no argument, one, too many, one with spaces and quotes, and a file that does not exist. Look at what Claude does, not only at whether it ends.

`claude plugin eval <plugin folder>` runs the cases in the plugin's `evals/` folder and scores them, so that a command or skill can be tested with real prompts. The runs cost model calls.

## Troubleshooting

- **Command not appearing:** check the directory, the `.md` extension and the Markdown format; restart Claude Code.
- **Arguments not working:** positions are 0-based; `argument-hint` should match the usage.
- **Bash execution failing:** see the two causes of an abort above; test the command in a terminal. `Shell command permission check failed for pattern "..."` means that a rule refused it or that nothing allows it.
- **File references not working:** check the `@` syntax, the path, and that the Read tool is allowed.

## Further Reading

- [interactive-commands.md](references/interactive-commands.md): open when the command must ask the user (AskUserQuestion).
- [advanced-workflows.md](references/advanced-workflows.md): open for multi-step or chained commands, state kept between them, resuming and locks, and arguments with defaults.
- [simple-commands.md](examples/simple-commands.md): open for six complete commands, each with another mechanism.
