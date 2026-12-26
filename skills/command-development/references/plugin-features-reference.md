# Commands in a Plugin

What a command can do with the other files and parts of its plugin.

Sections: The Two Path Variables; Grants for Plugin Scripts; Commands with Files of the Plugin; Commands with Agents, Skills and Hooks; Checks Before the Work; Try It.

`commands/foo.md` runs as `/plugin-name:foo`, `commands/review/style.md` as `/plugin-name:review:style`. Nothing has to be registered, and the names need no prefix: commands of two plugins cannot collide.

## The Two Path Variables

- `${CLAUDE_PLUGIN_ROOT}`: the folder of the installed plugin. An update replaces it, so never write there.
- `${CLAUDE_PLUGIN_DATA}`: the folder for what the plugin keeps, such as caches and generated files. It survives updates.

Claude Code replaces both in the text of the command and in the Bash rules of `allowed-tools` when it loads the command. They are not set in the environment of commands that Claude runs with the Bash tool: there only the replaced text counts.

- A path like `@./templates/foo.md` starts at the project of the user, not at the plugin. Write `@${CLAUDE_PLUGIN_ROOT}/templates/foo.md`.
- Put the path in double quotes in every shell command, and in the grant for it: the home folder of the user can hold a space. After `@` there are no quotes.

## Grants for Plugin Scripts

An injected command that is not allowed aborts the whole command, so the grant must fit it to the letter, quotes included. Name the script, never the interpreter alone. A star after a space stands for the arguments:

```yaml
allowed-tools: Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/build.sh"), Bash(node "${CLAUDE_PLUGIN_ROOT}/scripts/lint.js" *)
```

## Commands with Files of the Plugin

**Configuration, template, script.** An argument never goes into an injected command, so Claude runs the script:

```markdown
---
description: Deploy using plugin settings
argument-hint: [environment]
allowed-tools: Read, Bash(git branch --show-current), Bash("${CLAUDE_PLUGIN_ROOT}/scripts/deploy.sh" *)
---

Configuration: @${CLAUDE_PLUGIN_ROOT}/config/deploy.json
Report template: @${CLAUDE_PLUGIN_ROOT}/templates/deploy-report.md
Current branch: !`git branch --show-current`

Environment: $0. Go on only if it is exactly dev, staging or prod; otherwise deploy nothing and name
the three.

Use the Bash tool to run `"${CLAUDE_PLUGIN_ROOT}/scripts/deploy.sh"` with the environment as one quoted
argument. Report the result in the form of the template.
```

**Several scripts, no argument.** These can be injected. A script that fails would abort the command, so it ends in `|| echo` and a word that says so. `|| true` would hide the failure: a script that fails without a message then looks like a success.

```markdown
---
description: Build and test
allowed-tools: Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/build.sh"), Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/test.sh"), Bash(echo:*)
---

Build: !`bash "${CLAUDE_PLUGIN_ROOT}/scripts/build.sh" || echo "BUILD FAILED"`
Test: !`bash "${CLAUDE_PLUGIN_ROOT}/scripts/test.sh" || echo "TESTS FAILED"`

If BUILD FAILED or TESTS FAILED stands above, say so first, with the reason from the output. Say that
a step succeeded only if its word is missing. Then name the next step.
```

**Different steps for different environments.** Injected commands all run, whatever the text around them says. So the steps of a condition are run with the Bash tool:

```markdown
---
description: Run the checks for an environment
argument-hint: [environment]
allowed-tools: Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/test-full.sh"), Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/test-basic.sh")
---

Environment: $0

- For prod, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/test-full.sh"` with the Bash tool. No critical
  finding may remain.
- For dev and staging, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/test-basic.sh"`. Warnings are
  acceptable.
- For anything else, run nothing and name the three.
```

**Results that a later run needs:**

```markdown
---
description: Analyze a file and compare with the last run
argument-hint: [file]
allowed-tools: Read
---

Results folder: ${CLAUDE_PLUGIN_DATA}/results/

Analyze @$0. If the results folder holds an earlier analysis of this file, say what has changed.
Then save the new one there.
```

## Commands with Agents, Skills and Hooks

```markdown
---
description: Review a file with everything this plugin has
argument-hint: [file]
allowed-tools: Read, Bash(node "${CLAUDE_PLUGIN_ROOT}/scripts/lint.js" *)
---

File to review: @$0

1. Use the Bash tool to run `node "${CLAUDE_PLUGIN_ROOT}/scripts/lint.js"` on $0, quoted as one argument.
2. Start the code-reviewer agent on this file. Give it the findings of step 1.
3. Use the code-standards skill to check names and structure.

Write one report, the most serious findings first, each with its line.
```

- **Agent:** it lies in `agents/` of the plugin; Claude starts it with the Agent tool. It does not see the conversation, so say what to hand over.
- **Skill:** it lies in `skills/`; naming it is enough for Claude to load it.
- **Hook:** it runs by itself on tool events. Say in the command that it will, and what its output means, for example that a commit starts the check of the plugin.

## Checks Before the Work

Check with an injected command only what holds no argument:

```markdown
---
description: Analyze with the tools of this plugin
allowed-tools: Bash(test:*)
---

Configuration: !`test -f "${CLAUDE_PLUGIN_ROOT}/config.json" && echo "found" || echo "missing"`
Analyzer: !`test -x "${CLAUDE_PLUGIN_ROOT}/bin/analyze" && echo "found" || echo "missing"`

If one is missing, stop, name it and say how to install it. Otherwise start the analysis.
```

An argument is judged by Claude from the text, as in the examples above: a check that injects it would already run what stands in it. For a file, say "Open $0 with the Read tool. If it does not exist, say where it is expected and in which form".

## Try It

`claude --plugin-dir /path/to/plugin` loads the plugin for one session; start it from another project, so that a path that only works in the plugin folder shows. Test a script of the plugin alone before the command calls it.
