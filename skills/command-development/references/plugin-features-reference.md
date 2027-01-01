# Plugin-Specific Command Features Reference

This reference covers features and patterns specific to commands bundled in Claude Code plugins.

## Table of Contents

- [Plugin Command Discovery](#plugin-command-discovery)
- [CLAUDE_PLUGIN_ROOT Variable](#claude_plugin_root-variable)
- [Plugin Command Patterns](#plugin-command-patterns)
- [Integration with Plugin Components](#integration-with-plugin-components)
- [Validation Patterns](#validation-patterns)

## Plugin Command Discovery

### Auto-Discovery

Claude Code automatically discovers commands in plugins using the following locations:

```
plugin-name/
├── commands/              # Auto-discovered commands
│   ├── foo.md            # /plugin-name:foo
│   └── bar.md            # /plugin-name:bar
└── .claude-plugin/
    └── plugin.json       # Plugin manifest
```

**Key points:**
- Commands are discovered at plugin load time
- No manual registration required
- Commands are invoked as `/plugin-name:command`
- Subdirectories create namespaces

### Namespaced Plugin Commands

Organize commands in subdirectories for logical grouping:

```
plugin-name/
└── commands/
    ├── review/
    │   ├── security.md    # /plugin-name:review:security
    │   └── style.md       # /plugin-name:review:style
    └── deploy/
        ├── staging.md     # /plugin-name:deploy:staging
        └── prod.md        # /plugin-name:deploy:prod
```

**Namespace behavior:**
- Subdirectory name becomes namespace
- The command runs as `/plugin-name:namespace:command`
- Helps organize related commands
- Use when plugin has 5+ commands

### Command Naming Conventions

**Plugin command names should:**
1. Be descriptive and action-oriented
2. Be specific rather than generic
3. Use hyphens for multi-word names
4. No plugin-name prefix needed: commands are already namespaced as `/plugin-name:command`

**Examples:**
```
Good:
- /mylyn-sync          (plugin-specific prefix)
- /analyze-performance (descriptive action)
- /docker-compose-up   (clear purpose)

Avoid:
- /test               (too generic)
- /run                (too generic)
- /do-stuff           (not descriptive)
```

## CLAUDE_PLUGIN_ROOT Variable

### Purpose

`${CLAUDE_PLUGIN_ROOT}` is a variable that Claude Code replaces in plugin command content with the absolute path of the plugin directory. It is not set in the environment of commands Claude runs with the Bash tool.

**Why it matters:**
- Enables portable paths within plugin
- Allows referencing plugin files and scripts
- Works across different installations
- Essential for multi-file plugin operations

### Basic Usage

Reference files within your plugin:

```markdown
---
description: Analyze using plugin script
allowed-tools: Bash(node ${CLAUDE_PLUGIN_ROOT}/scripts/analyze.js), Read
---

Run analysis: !`node ${CLAUDE_PLUGIN_ROOT}/scripts/analyze.js`

Read template: @${CLAUDE_PLUGIN_ROOT}/templates/report.md
```

**Expands to:**
```
Run analysis: !`node /path/to/plugins/plugin-name/scripts/analyze.js`

Read template: @/path/to/plugins/plugin-name/templates/report.md
```

### Common Patterns

#### 1. Executing Plugin Scripts

```markdown
---
description: Run custom linter from plugin
allowed-tools: Bash(node ${CLAUDE_PLUGIN_ROOT}/bin/lint.js:*)
---

Use the Bash tool to run `node ${CLAUDE_PLUGIN_ROOT}/bin/lint.js` on $0, quoted as one argument.

Review the linting output and suggest fixes.
```

#### 2. Loading Configuration Files

```markdown
---
description: Deploy using plugin configuration
allowed-tools: Read, Bash(${CLAUDE_PLUGIN_ROOT}/scripts/deploy.sh:*)
---

Configuration: @${CLAUDE_PLUGIN_ROOT}/config/deploy-config.json

Use the Bash tool to run `${CLAUDE_PLUGIN_ROOT}/scripts/deploy.sh` with $0 as one quoted argument, using the configuration above.
```

#### 3. Accessing Plugin Resources

```markdown
---
description: Generate report from template
---

Use this template: @${CLAUDE_PLUGIN_ROOT}/templates/api-report.md

Generate a report for @$0 following the template format.
```

#### 4. Multi-Step Plugin Workflows

```markdown
---
description: Complete plugin workflow
allowed-tools: Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/prepare.sh:*), Bash(${CLAUDE_PLUGIN_ROOT}/bin/execute:*), Read
---

Configuration: @${CLAUDE_PLUGIN_ROOT}/config/$0.json

Run these with the Bash tool, each with $0 as one quoted argument:
1. Prepare: `bash ${CLAUDE_PLUGIN_ROOT}/scripts/prepare.sh`
2. Execute: `${CLAUDE_PLUGIN_ROOT}/bin/execute`

Review results and report status.
```

### Best Practices

1. **Always use for plugin-internal paths:**
   ```markdown
   # Good
   @${CLAUDE_PLUGIN_ROOT}/templates/foo.md

   # Bad
   @./templates/foo.md  # Relative to current directory, not plugin
   ```

2. **Validate file existence:**
   ```markdown
   ---
   description: Use plugin config if exists
   allowed-tools: Bash(test:*), Read
   ---

   !`test -f ${CLAUDE_PLUGIN_ROOT}/config.json && echo "exists" || echo "missing"`

   If config exists, load it: @${CLAUDE_PLUGIN_ROOT}/config.json
   Otherwise, use defaults...
   ```

3. **Document plugin file structure:**
   ```markdown
   <!--
   Plugin structure:
   ${CLAUDE_PLUGIN_ROOT}/
   ├── scripts/analyze.js  (analysis script)
   ├── templates/          (report templates)
   └── config/             (configuration files)
   -->
   ```

4. **Keep arguments out of injected commands:**
   ```markdown
   # Bad: whatever stands in $0 runs as shell text
   Run the injected command with $0 in it

   # Good
   Use the Bash tool to run `${CLAUDE_PLUGIN_ROOT}/bin/process.sh` with two quoted arguments: $0 and $1
   ```

### Troubleshooting

**Variable not expanding:**
- Ensure command is loaded from plugin
- Check bash execution is allowed
- Verify syntax is exact: `${CLAUDE_PLUGIN_ROOT}`

**File not found errors:**
- Verify file exists in plugin directory
- Check file path is correct relative to plugin root
- Ensure file permissions allow reading/execution

**Path with spaces:**
- Wrap `${CLAUDE_PLUGIN_ROOT}` in double quotes in shell commands so a path with spaces stays one argument

## Plugin Command Patterns

### Pattern 1: Configuration-Based Commands

Commands that load plugin-specific configuration:

```markdown
---
description: Deploy using plugin settings
allowed-tools: Read, Bash(git branch --show-current), Bash(${CLAUDE_PLUGIN_ROOT}/scripts/deploy.sh:*)
---

Load configuration: @${CLAUDE_PLUGIN_ROOT}/deploy-config.json

Deploy to $0 environment using:
1. Configuration settings above
2. Current git branch: !`git branch --show-current`
3. The version in @package.json

Deploy with the Bash tool: `${CLAUDE_PLUGIN_ROOT}/scripts/deploy.sh`, with $0 as one quoted argument. Monitor progress.
```

**When to use:** Commands that need consistent settings across invocations

### Pattern 2: Template-Based Generation

Commands that use plugin templates:

```markdown
---
description: Generate documentation from template
argument-hint: [component-name]
---

Template: @${CLAUDE_PLUGIN_ROOT}/templates/component-docs.md

Generate documentation for $0 component following the template structure.
Include:
- Component purpose and usage
- API reference
- Examples
- Testing guidelines
```

**When to use:** Standardized output generation

### Pattern 3: Multi-Script Workflow

Commands that orchestrate multiple plugin scripts:

```markdown
---
description: Complete build and test workflow
allowed-tools: Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/build.sh), Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/validate.sh), Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/test.sh), Bash(true)
---

Build: !`bash ${CLAUDE_PLUGIN_ROOT}/scripts/build.sh`
Validate: !`bash ${CLAUDE_PLUGIN_ROOT}/scripts/validate.sh`
Test: !`bash ${CLAUDE_PLUGIN_ROOT}/scripts/test.sh || true`

Review all outputs and report:
1. Build status
2. Validation results
3. Test results
4. Recommended next steps
```

**When to use:** Complex plugin workflows with multiple steps

### Pattern 4: Environment-Aware Commands

Commands that adapt to environment:

```markdown
---
description: Deploy based on environment
argument-hint: [dev|staging|prod]
---

Environment config: @${CLAUDE_PLUGIN_ROOT}/config/$0.json

If $0 is not one of dev, staging and prod, stop and say so.

Deploy application using $0 environment configuration.
Verify deployment and run smoke tests.
```

**When to use:** Commands that behave differently per environment

### Pattern 5: Plugin Data Management

Commands that manage plugin-specific data:

```markdown
---
description: Save analysis results to the plugin data directory
allowed-tools: Bash(mkdir:*), Bash(date:*), Read, Write
---

Cache directory: ${CLAUDE_PLUGIN_DATA}/cache/

Analyze @$0 and save results to cache:
!`mkdir -p "${CLAUDE_PLUGIN_DATA}/cache" && date > "${CLAUDE_PLUGIN_DATA}/cache/last-run.txt"`

Store analysis for future reference and comparison.
```

**When to use:** Commands that need persistent data storage

## Integration with Plugin Components

### Invoking Plugin Agents

Commands can trigger plugin agents using the Agent tool:

```markdown
---
description: Deep analysis using plugin agent
argument-hint: [file-path]
---

Initiate deep code analysis of @$0 using the code-analyzer agent.

The agent will:
1. Analyze code structure
2. Identify patterns
3. Suggest improvements
4. Generate detailed report

Note: This uses the Agent tool to launch the plugin's code-analyzer agent.
```

**Key points:**
- Agent must be defined in plugin's `agents/` directory
- Claude will automatically use the Agent tool to launch the agent
- Agent has access to same plugin resources

### Invoking Plugin Skills

Commands can reference plugin skills for specialized knowledge:

```markdown
---
description: API documentation with best practices
argument-hint: [api-file]
---

Document the API in @$0 following our API documentation standards.

Use the api-docs-standards skill to ensure documentation includes:
- Endpoint descriptions
- Parameter specifications
- Response formats
- Error codes
- Usage examples

Note: This leverages the plugin's api-docs-standards skill for consistency.
```

**Key points:**
- Skill must be defined in plugin's `skills/` directory
- Mention skill by name to hint Claude should invoke it
- Skills provide specialized domain knowledge

### Coordinating with Plugin Hooks

Commands can be designed to work with plugin hooks:

```markdown
---
description: Commit with pre-commit validation
allowed-tools: Bash(git add:*), Bash(git commit:*)
---

With the Bash tool:
1. Stage the file $0 with `git add --`, the path quoted as one argument
2. Commit with this message, quoted as one argument: $1

Note: This commit will trigger the plugin's pre-commit hook for validation.
Review hook output for any issues.
```

**Key points:**
- Hooks execute automatically on events
- Commands can prepare state for hooks
- Document hook interaction in command

### Multi-Component Plugin Commands

Commands that coordinate multiple plugin components:

```markdown
---
description: Comprehensive code review workflow
argument-hint: [file-path]
---

File to review: @$0

Execute comprehensive review:

1. **Static Analysis** (via plugin scripts)
   Use the Bash tool to run `node ${CLAUDE_PLUGIN_ROOT}/scripts/lint.js` on $0, quoted as one argument.

2. **Deep Review** (via plugin agent)
   Launch the code-reviewer agent for detailed analysis.

3. **Best Practices** (via plugin skill)
   Use the code-standards skill to ensure compliance.

4. **Documentation** (via plugin template)
   Template: @${CLAUDE_PLUGIN_ROOT}/templates/review-report.md

Generate final report combining all outputs.
```

**When to use:** Complex workflows leveraging multiple plugin capabilities

## Validation Patterns

### Input Validation

Commands should validate inputs before processing. A non-zero exit from an inline command aborts the whole invocation (end it with `|| true` or `|| echo ...`; exit 1 of a search or comparison such as `grep` or `diff` is a normal result), and inline commands never prompt for permission: outside auto mode, one that is not already allowed aborts too (pre-approve them in `allowed-tools`). A positional argument that was not passed stays as literal text. There is no `${1:-default}` syntax.

Arguments are pasted into the command text before the shell runs it, so an argument containing a quote breaks out of any quoting. Never use one inside an inline command, not even to check it: the check itself would run it. Let Claude judge the argument from the text.

```markdown
---
description: Deploy to environment with validation
argument-hint: [environment]
---

Target environment: $0

If the target is exactly dev, staging or prod, deploy with the validated configuration of that environment.
For anything else, or no value, deploy nothing and name the three that are allowed.
```

**Validation approaches:**
1. A condition in the prompt, as above
2. A script that Claude runs with the Bash tool, the argument quoted

### File Existence Checks

Verify required files exist:

```markdown
---
description: Process configuration file
argument-hint: [config-file]
---

Open $0 with the Read tool, and process the configuration if the file exists.

If file doesn't exist, explain:
- Expected location
- Required format
- How to create it
```

### Required Arguments

Validate required arguments provided:

```markdown
---
description: Create deployment with version
argument-hint: "[environment] [version]"
---

Environment: $0
Version: $1

Deploy that version to that environment. If either is missing, deploy nothing and show the usage:
/deploy [environment] [version]
```

### Plugin Resource Validation

Verify plugin resources available:

```markdown
---
description: Run analysis with plugin tools
allowed-tools: Bash(test:*)
---

Validate plugin setup:
- Config exists: !`test -f ${CLAUDE_PLUGIN_ROOT}/config.json && echo "✓" || echo "✗"`
- Scripts exist: !`test -d ${CLAUDE_PLUGIN_ROOT}/scripts && echo "✓" || echo "✗"`
- Tools available: !`test -x ${CLAUDE_PLUGIN_ROOT}/bin/analyze && echo "✓" || echo "✗"`

If all checks pass, proceed with analysis.
Otherwise, report missing components and installation steps.
```

### Output Validation

Validate command execution results:

```markdown
---
description: Build and validate output
allowed-tools: Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/build.sh:*), Bash(test:*), Bash(ls:*), Bash(echo:*), Bash(true)
---

Build: !`bash ${CLAUDE_PLUGIN_ROOT}/scripts/build.sh 2>&1 || echo "BUILD_FAILED"`

Validate output:
- Output exists: !`test -d dist && echo "✓" || echo "✗"`
- Files: !`ls dist || true`

Report build status and any validation failures.
```

### Graceful Error Handling

Handle errors gracefully with helpful messages:

```markdown
---
description: Process file with error handling
argument-hint: [file-path]
---

Use the Bash tool to run `node ${CLAUDE_PLUGIN_ROOT}/scripts/process.js` on $0, quoted as one argument.

If processing succeeded:
- Report results
- Suggest next steps

If processing failed:
- Explain likely causes
- Provide troubleshooting steps
- Suggest alternative approaches
```

## Best Practices Summary

### Plugin Commands Should:

1. **Use ${CLAUDE_PLUGIN_ROOT} for all plugin-internal paths**
   - Scripts, templates, configuration, resources

2. **Validate inputs early**
   - Check required arguments
   - Verify file existence
   - Validate argument formats

3. **Document plugin structure**
   - Explain required files
   - Document script purposes
   - Clarify dependencies

4. **Integrate with plugin components**
   - Reference agents for complex tasks
   - Use skills for specialized knowledge
   - Coordinate with hooks when relevant

5. **Provide helpful error messages**
   - Explain what went wrong
   - Suggest how to fix
   - Offer alternatives

6. **Handle edge cases**
   - Missing files
   - Invalid arguments
   - Failed script execution
   - Missing dependencies

7. **Keep commands focused**
   - One clear purpose per command
   - Delegate complex logic to scripts
   - Use agents for multi-step workflows

8. **Test across installations**
   - Verify paths work everywhere
   - Test with different arguments
   - Validate error cases

---

For general command development, see main SKILL.md.
For command examples, see examples/ directory.
