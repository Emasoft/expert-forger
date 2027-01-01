---
name: command-development
description: This skill should be used when the user asks to "create a slash command", "add a command", "write a custom command", "define command arguments", "use command frontmatter", "organize commands", "create command with file references", "interactive command", "use AskUserQuestion in command", or needs guidance on slash command structure, YAML frontmatter fields, dynamic arguments, bash execution in commands, user interaction patterns, or command development best practices for Claude Code.
version: 0.2.0
---

# Command Development for Claude Code

> **Paths in this guide:** `<PLUGIN_ROOT>`, `<PLUGIN_DATA>`, `<PROJECT_DIR>` and `<SKILL_DIR>` stand for variables: write a dollar sign followed by `{CLAUDE_PLUGIN_ROOT}`, `{CLAUDE_PLUGIN_DATA}`, `{CLAUDE_PROJECT_DIR}` or `{CLAUDE_SKILL_DIR}`. They are not written out here because Claude Code would fill in the folders of this machine when it loads the guide. Files under `references/` and `examples/` show the real form.

`\$0` and `\$ARGUMENTS` in this file carry a backslash so that loading the skill does not replace them. Leave the backslash out in a real command.

> **Note:** The `.claude/commands/` directory is a legacy format. For new skills, use the `.claude/skills/<name>/SKILL.md` directory format. Commands and skills are one mechanism; a skill directory can also hold supporting files, and files in `.claude/commands/` do not accept the `name` and `paths` fields. See the `skill-development` skill for the preferred format.

## Overview

Slash commands are frequently-used prompts defined as Markdown files that Claude executes during interactive sessions. Understanding command structure, frontmatter options, and dynamic features enables creating powerful, reusable workflows.

**Key concepts:**

- Markdown file format for commands
- YAML frontmatter for configuration
- Dynamic arguments and file references
- Bash execution for context
- Command organization and namespacing

## Command Basics

### What is a Slash Command?

A slash command is a Markdown file containing a prompt that Claude executes when invoked. Commands provide:

- **Reusability**: Define once, use repeatedly
- **Consistency**: Standardize common workflows
- **Sharing**: Distribute across team or projects
- **Efficiency**: Quick access to complex prompts

### Critical: Commands are Instructions FOR Claude

**Commands are written for agent consumption, not human consumption.**

When a user invokes `/command-name`, the command content becomes Claude's instructions. Write commands as directives TO Claude about what to do, not as messages TO the user.

**Correct approach (instructions for Claude):**

```markdown
Review this code for security vulnerabilities including:

- SQL injection
- XSS attacks
- Authentication issues

Provide specific line numbers and severity ratings.
```

**Incorrect approach (messages to user):**

```markdown
This command will review your code for security issues.
You'll receive a report with vulnerability details.
```

The first example tells Claude what to do. The second tells the user what will happen but doesn't instruct Claude. Always use the first approach.

### Command Locations

**Project commands** (shared with team):

- Location: `.claude/commands/`
- Scope: Available in specific project
- Label: Shown as "(project)" in `/help`
- Use for: Team workflows, project-specific tasks

**Personal commands** (available everywhere):

- Location: `~/.claude/commands/`
- Scope: Available in all projects
- Label: Shown as "(user)" in `/help`
- Use for: Personal workflows, cross-project utilities

**Plugin commands** (bundled with plugins):

- Location: `plugin-name/commands/`
- Scope: Available when plugin installed
- Label: Shown as "(plugin-name)" in `/help`
- Use for: Plugin-specific functionality

## File Format

### Basic Structure

Commands are Markdown files with `.md` extension:

```
.claude/commands/
├── review.md           # /review command
├── test.md             # /test command
└── deploy.md           # /deploy command
```

**Simple command:**

```markdown
Review this code for security vulnerabilities including:

- SQL injection
- XSS attacks
- Authentication bypass
- Insecure data handling
```

No frontmatter needed for basic commands.

### With YAML Frontmatter

Add configuration using YAML frontmatter:

```markdown
---
description: Review code for security issues
allowed-tools: Read, Grep, Bash(git:*)
model: sonnet
---

Review this code for security vulnerabilities...
```

## YAML Frontmatter Fields

### description

**Purpose:** Brief description shown in `/help`
**Type:** String
**Default:** First non-empty line of command prompt

```yaml
---
description: Review pull request for code quality
---
```

**Best practice:** Clear, actionable description (under 60 characters)

### allowed-tools

**Purpose:** Pre-approve tools: Claude can use them without asking during the turn that invokes the command. It does not restrict other tools (`disallowed-tools` removes tools)
**Type:** String (space- or comma-separated) or YAML list
**Default:** None; your permission settings apply

```yaml
---
allowed-tools: Read, Write, Edit, Bash(git:*)
---
```

**Patterns:**

- `Read, Write, Edit` - Specific tools
- `Bash(git:*)` - Bash with git commands only
- `*` - All tools (rarely needed)

**Use when:** Command needs tools without permission prompts

### model

**Purpose:** Specify model for command execution
**Type:** String (`sonnet`, `opus`, `haiku`, any other `/model` value, or `inherit`)
**Default:** Inherits from conversation

```yaml
---
model: haiku
---
```

**Use cases:**

- `haiku` - Fast, simple commands
- `sonnet` - Standard workflows
- `opus` - Complex analysis

### argument-hint

**Purpose:** Document expected arguments for autocomplete
**Type:** String
**Default:** None

```yaml
---
argument-hint: "[pr-number] [priority] [assignee]"
---
```

**Benefits:**

- Helps users understand command arguments
- Improves command discovery
- Documents command interface

### disable-model-invocation

**Purpose:** Prevent Claude from invoking the command through the Skill tool (it is also left out of Claude's context and cannot be preloaded into subagents)
**Type:** Boolean
**Default:** false

```yaml
---
disable-model-invocation: true
---
```

**Use when:** Command should only be manually invoked

### Other fields

| Field | Purpose |
|-------|---------|
| `when_to_use` | Extra trigger text, appended to `description` |
| `arguments` | Names for positional arguments, used as `$name` |
| `user-invocable` | `false` hides it from the `/` menu; only Claude invokes it |
| `disallowed-tools` | Tools removed while the command is active |
| `effort` | `low`, `medium`, `high`, `xhigh` or `max` |
| `context`, `agent`, `background` | `context: fork` runs it in a subagent of type `agent`; `background: false` waits for the result |
| `hooks` | Hooks registered when the command is invoked |
| `shell` | `bash` (default) or `powershell` for inline commands |

## Dynamic Arguments

### Using \$ARGUMENTS

Capture all arguments as single string:

```markdown
---
description: Fix issue by number
argument-hint: [issue-number]
---

Fix issue #\$ARGUMENTS following our coding standards and best practices.
```

**Usage:**

```
> /fix-issue 123
> /fix-issue 456
```

**Expands to:**

```
Fix issue #123 following our coding standards...
Fix issue #456 following our coding standards...
```

### Using Positional Arguments

Positional arguments are 0-based: `\$0` (or `\$ARGUMENTS[0]`) is the first, `\$1` the second, and so on. Quoting is shell-style, so `"two words"` is one argument. A placeholder with no argument stays as literal text. If arguments are passed and no placeholder receives one, Claude Code appends `ARGUMENTS: <value>` to the command.

Capture individual arguments with `\$0`, `\$1`, `\$2`, etc.:

```markdown
---
description: Review PR with priority and assignee
argument-hint: "[pr-number] [priority] [assignee]"
---

Review pull request #\$0 with priority level \$1.
After review, assign to \$2 for follow-up.
```

**Usage:**

```
> /review-pr 123 high alice
```

**Expands to:**

```
Review pull request #123 with priority level high.
After review, assign to alice for follow-up.
```

### Combining Arguments

Mix positional arguments and a quoted multi-word argument:

```markdown
Deploy \$0 to \$1 environment with options: \$2
```

**Usage:**

```
> /deploy api staging "--force --skip-tests"
```

**Expands to:**

```
Deploy api to staging environment with options: --force --skip-tests
```

## File References

### Using @ Syntax

Include file contents in command:

```markdown
---
description: Review specific file
argument-hint: [file-path]
---

Review @\$0 for:

- Code quality
- Best practices
- Potential bugs
```

**Usage:**

```
> /review-file src/api/users.ts
```

**Effect:** Claude reads `src/api/users.ts` before processing command

### Multiple File References

Reference multiple files:

```markdown
Compare @src/old-version.js with @src/new-version.js

Identify:

- Breaking changes
- New features
- Bug fixes
```

### Static File References

Reference known files without arguments:

```markdown
Review @package.json and @tsconfig.json for consistency

Ensure:

- TypeScript version matches
- Dependencies are aligned
- Build configuration is correct
```

## Bash Execution in Commands

Commands can execute bash commands inline to dynamically gather context before Claude processes the command. This is useful for including repository state, environment information, or project-specific context.

**When to use:**

- Include dynamic context (git status, environment vars, etc.)
- Gather project/repository state
- Build context-aware workflows

**Syntax:** BANG`command` at the start of a line or after whitespace. BANG stands for an exclamation mark throughout this skill, so that the examples do not run when the skill loads. The command runs before Claude sees the content.

**Two things abort the whole invocation,** so that Claude sees none of the command:

- A command that may not run. It never prompts for permission: outside auto mode, one that is not already allowed, as read-only or by your permission rules, aborts (pre-approve it with `allowed-tools`).
- A non-zero exit, except exit 1 of a search or comparison (`grep`, `rg`, `find`, `diff`, `test`, `git grep`, `git diff`), which is a normal result. Append `|| true` to any other command expected to fail.

**Never put an argument into an injected command.** `\$0` and `\$ARGUMENTS` are pasted into the text before the shell runs it. A quote or a semicolon in the argument then becomes part of the command, quoting `\$0` does not help, and nobody is asked. Name the command and the argument in the text instead, and have Claude run it with the Bash tool: Claude quotes the argument, and the permission rules apply. Inject only commands without arguments, such as `git status`.

**Implementation details:**
For complete syntax, examples, and best practices, see `references/plugin-features-reference.md` section on bash execution. The reference includes the exact syntax and multiple working examples to avoid execution issues

## Command Organization

### Flat Structure

Simple organization for small command sets:

```
.claude/commands/
├── build.md
├── test.md
├── deploy.md
├── review.md
└── docs.md
```

**Use when:** 5-15 commands, no clear categories

### Namespaced Structure

Organize commands in subdirectories:

```
.claude/commands/
├── ci/
│   ├── build.md        # /ci:build
│   ├── test.md         # /ci:test
│   └── lint.md         # /ci:lint
├── git/
│   ├── commit.md       # /git:commit
│   └── pr.md           # /git:pr
└── docs/
    ├── generate.md     # /docs:generate
    └── publish.md      # /docs:publish
```

**Benefits:**

- Logical grouping by category
- Namespace becomes part of the command name (`/ci:build`)
- Easier to find related commands

**Use when:** 15+ commands, clear categories

## Best Practices

### Command Design

1. **Single responsibility:** One command, one task
2. **Clear descriptions:** Self-explanatory in `/help`
3. **Explicit dependencies:** Use `allowed-tools` when needed
4. **Document arguments:** Always provide `argument-hint`
5. **Consistent naming:** Use verb-noun pattern (review-pr, fix-issue)

### Argument Handling

1. **Validate arguments:** Check for required arguments in prompt
2. **Provide defaults:** Suggest defaults when arguments missing
3. **Document format:** Explain expected argument format
4. **Handle edge cases:** Consider missing or invalid arguments

```markdown
---
argument-hint: [pr-number]
---

PR number: \$0

Review that pull request. If no number stands there, explain the usage instead: /review-pr [number]
```

### File References

1. **Explicit paths:** Use clear file paths
2. **Check existence:** Handle missing files gracefully
3. **Relative paths:** Use project-relative paths
4. **Glob support:** Consider using Glob tool for patterns

### Bash Commands

1. **Limit scope:** Use `Bash(git:*)` not `Bash(*)`. Name the script after an interpreter: `Bash(node:*)` approves any code, `Bash(node path/to/script.js:*)` that script
2. **Safe commands:** Avoid destructive operations
3. **Handle errors:** Consider command failures
4. **Keep fast:** Long-running commands slow invocation

### Documentation

1. **Add comments:** Explain complex logic
2. **Provide examples:** Show usage in comments
3. **List requirements:** Document dependencies
4. **Version commands:** Note breaking changes

```markdown
---
description: Deploy application to environment
argument-hint: "[environment] [version]"
---

<!--
Usage: /deploy [staging|production] [version]
Requires: AWS credentials configured
Example: /deploy staging v1.2.3
-->

Deploy application to \$0 environment using version \$1...
```

## Common Patterns

### Review Pattern

```markdown
---
description: Review code changes
allowed-tools: Read, Bash(git:*)
---

Files changed: BANG`git diff --name-only`

Review each file for:

1. Code quality and style
2. Potential bugs or issues
3. Test coverage
4. Documentation needs

Provide specific feedback for each file.
```

### Testing Pattern

```markdown
---
description: Run tests for specific file
argument-hint: [test-file]
allowed-tools: Bash(npm test:*)
---

Use the Bash tool to run `npm test` on the file \$0, quoted as one argument.

Analyze results and suggest fixes for failures.
```

### Documentation Pattern

```markdown
---
description: Generate documentation for file
argument-hint: [source-file]
---

Generate comprehensive documentation for @\$0 including:

- Function/class descriptions
- Parameter documentation
- Return value descriptions
- Usage examples
- Edge cases and errors
```

### Workflow Pattern

```markdown
---
description: Complete PR workflow
argument-hint: [pr-number]
allowed-tools: Bash(gh:*), Read
---

PR #\$0 Workflow:

1. Check that \$0 is a number, then run `gh pr view` on it with the Bash tool
2. Review changes
3. Run checks
4. Approve or request changes
```

## Troubleshooting

**Command not appearing:**

- Check file is in correct directory
- Verify `.md` extension present
- Ensure valid Markdown format
- Restart Claude Code

**Arguments not working:**

- Verify `\$0`, `\$1` syntax correct (0-based)
- Check `argument-hint` matches usage
- Ensure no extra spaces

**Bash execution failing:**

- Check `allowed-tools` includes Bash
- Verify command syntax in backticks
- Test command in terminal first
- Check for required permissions
- A non-zero exit aborts the invocation (exit 1 of a search or comparison such as `grep` or `diff` does not)

**File references not working:**

- Verify `@` syntax correct
- Check file path is valid
- Ensure Read tool allowed
- Use absolute or project-relative paths

## Plugin-Specific Features

### CLAUDE_PLUGIN_ROOT Variable

Plugin commands can use `<PLUGIN_ROOT>`, which Claude Code replaces with the plugin's absolute path when it loads the command. It is not set in the environment of commands Claude runs through the Bash tool.

**Purpose:**

- Reference plugin files portably
- Execute plugin scripts
- Load plugin configuration
- Access plugin templates

**Basic usage:**

```markdown
---
description: Analyze using plugin script
allowed-tools: Bash(node <PLUGIN_ROOT>/scripts/analyze.js:*)
---

Use the Bash tool to run `node <PLUGIN_ROOT>/scripts/analyze.js` on \$0, quoted as one argument.

Review results and report findings.
```

**Common patterns:**

```markdown
# Execute plugin script

BANG`bash <PLUGIN_ROOT>/scripts/script.sh`

# Load plugin configuration

@<PLUGIN_ROOT>/config/settings.json

# Use plugin template

@<PLUGIN_ROOT>/templates/report.md

# Access plugin resources

@<PLUGIN_ROOT>/docs/reference.md
```

**Why use it:**

- Works across all installations
- Portable between systems
- No hardcoded paths needed
- Essential for multi-file plugins

### Plugin Command Organization

Plugin commands discovered automatically from `commands/` directory:

```
plugin-name/
├── commands/
│   ├── foo.md              # /plugin-name:foo
│   ├── bar.md              # /plugin-name:bar
│   └── utils/
│       └── helper.md       # /plugin-name:utils:helper
└── .claude-plugin/
    └── plugin.json
```

**Namespace benefits:**

- Logical command grouping
- Shown in `/help` output
- Avoid name conflicts
- Organize related commands

**Naming conventions:**

- Use descriptive action names
- Avoid generic names (test, run)
- No plugin prefix needed: the command is already `/plugin-name:command`
- Use hyphens for multi-word names

### Plugin Command Patterns

**Configuration-based pattern:**

```markdown
---
description: Deploy using plugin configuration
argument-hint: [environment]
allowed-tools: Read, Bash(<PLUGIN_ROOT>/scripts/deploy.sh:*)
---

Load configuration: @<PLUGIN_ROOT>/config/\$0-deploy.json

Use the Bash tool to run `<PLUGIN_ROOT>/scripts/deploy.sh` with \$0 as one quoted argument, using these configuration settings.
Monitor deployment and report status.
```

**Template-based pattern:**

```markdown
---
description: Generate docs from template
argument-hint: [component]
---

Template: @<PLUGIN_ROOT>/templates/docs.md

Generate documentation for \$0 following template structure.
```

**Multi-script pattern:**

```markdown
---
description: Complete build workflow
allowed-tools: Bash(bash <PLUGIN_ROOT>/scripts/build.sh), Bash(bash <PLUGIN_ROOT>/scripts/test.sh), Bash(true), Bash(bash <PLUGIN_ROOT>/scripts/package.sh)
---

Build: BANG`bash <PLUGIN_ROOT>/scripts/build.sh`
Test: BANG`bash <PLUGIN_ROOT>/scripts/test.sh || true`
Package: BANG`bash <PLUGIN_ROOT>/scripts/package.sh`

Review outputs and report workflow status.
```

**See `references/plugin-features-reference.md` for detailed patterns.**

A skill (`skills/<name>/SKILL.md`) finds its own scripts and files with `<SKILL_DIR>`, the folder of that skill, not of the plugin.

After a compaction Claude keeps only the first 5,000 tokens of each invoked skill or command, within 25,000 for all of them: put what must last at the top.

`claude plugin eval <plugin folder>` runs the cases in the plugin's `evals/` folder and scores them, so that a command or skill can be tested with real prompts. The runs cost model calls.

## Integration with Plugin Components

Commands can integrate with other plugin components for powerful workflows.

### Agent Integration

Launch plugin agents for complex tasks:

```markdown
---
description: Deep code review
argument-hint: [file-path]
---

Initiate comprehensive review of @\$0 using the code-reviewer agent.

The agent will analyze:

- Code structure
- Security issues
- Performance
- Best practices

Agent uses plugin resources:

- <PLUGIN_ROOT>/config/rules.json
- <PLUGIN_ROOT>/checklists/review.md
```

**Key points:**

- Agent must exist in `plugin/agents/` directory
- Claude uses the Agent tool to launch the agent
- Document agent capabilities
- Reference plugin resources agent uses

### Skill Integration

Leverage plugin skills for specialized knowledge:

```markdown
---
description: Document API with standards
argument-hint: [api-file]
---

Document API in @\$0 following plugin standards.

Use the api-docs-standards skill to ensure:

- Complete endpoint documentation
- Consistent formatting
- Example quality
- Error documentation

Generate production-ready API docs.
```

**Key points:**

- Skill must exist in `plugin/skills/` directory
- Mention skill name to trigger invocation
- Document skill purpose
- Explain what skill provides

### Hook Coordination

Design commands that work with plugin hooks:

- Commands can prepare state for hooks to process
- Hooks execute automatically on tool events
- Commands should document expected hook behavior
- Guide Claude on interpreting hook output

See `references/plugin-features-reference.md` for examples of commands that coordinate with hooks

### Multi-Component Workflows

Combine agents, skills, and scripts:

```markdown
---
description: Comprehensive review workflow
argument-hint: [file]
allowed-tools: Bash(node <PLUGIN_ROOT>/scripts/lint.js:*), Read
---

Target: @\$0

Phase 1 - Static Analysis:
Use the Bash tool to run `node <PLUGIN_ROOT>/scripts/lint.js` on \$0, quoted as one argument.

Phase 2 - Deep Review:
Launch code-reviewer agent for detailed analysis.

Phase 3 - Standards Check:
Use coding-standards skill for validation.

Phase 4 - Report:
Template: @<PLUGIN_ROOT>/templates/review.md

Compile findings into report following template.
```

**When to use:**

- Complex multi-step workflows
- Leverage multiple plugin capabilities
- Require specialized analysis
- Need structured outputs

## Validation Patterns

Commands should validate inputs and resources before processing.

### Argument Validation

```markdown
---
description: Deploy with validation
argument-hint: [environment]
---

If \$0 is exactly one of dev, staging and prod:
Deploy to \$0
Otherwise:
Explain valid environments: dev, staging, prod
Show usage: /deploy [environment]
```

### File Existence Checks

```markdown
---
description: Process configuration
argument-hint: [config-file]
---

Open \$0 with the Read tool.

If file exists:
Process its configuration
Otherwise:
Explain where to place config file
Show expected format
Provide example configuration
```

### Plugin Resource Validation

```markdown
---
description: Run plugin analyzer
allowed-tools: Bash(test:*)
---

Validate plugin setup:

- Script: BANG`test -x <PLUGIN_ROOT>/bin/analyze && echo "✓" || echo "✗"`
- Config: BANG`test -f <PLUGIN_ROOT>/config.json && echo "✓" || echo "✗"`

If all checks pass, run analysis.
Otherwise, report missing components.
```

### Error Handling

```markdown
---
description: Build with error handling
allowed-tools: Bash(bash <PLUGIN_ROOT>/scripts/build.sh:*), Bash(echo:*)
---

Execute build: BANG`bash <PLUGIN_ROOT>/scripts/build.sh 2>&1 || echo "BUILD_FAILED"`

If build succeeded:
Report success and output location
If build failed:
Analyze error output
Suggest likely causes
Provide troubleshooting steps
```

**Best practices:**

- Validate early in command
- Provide helpful error messages
- Suggest corrective actions
- Handle edge cases gracefully

---

For detailed frontmatter field specifications, see `references/frontmatter-reference.md`.
For plugin-specific features and patterns, see `references/plugin-features-reference.md`.
For command pattern examples, see `examples/` directory.
