# Multi-Step Commands

For a task that runs over several commands, or that must survive an interruption.

Sections: What Holds for Every Workflow; A Workflow in Four Commands; Resume; Lock; Commands That Start Commands; Arguments with Defaults and Short Forms.

## What Holds for Every Workflow

- **The body is text for Claude.** No shell reads it, so an `if [ ... ]` in it does nothing. Write the condition as a sentence and let Claude run the commands with the Bash tool.
- **Injected commands (`!` before the backticks) all run before Claude reads a word.** A step that depends on an earlier one is never injected. Neither is one that may fail, such as a test run: its failure aborts the whole command.
- **State goes into a file.** The next command may run in another session. Use a file such as `.claude/deployment-state.local.md`, keep it out of git, and name it in each command that needs it.
- **Write a state only after its step has succeeded, and say so in the command.** Otherwise the file reports a success that never was. The same goes for messages: "say that it is deployed only if the script succeeded".

## A Workflow in Four Commands

**`/deployment-init`** records where the workflow starts:

```markdown
---
description: Initialize deployment
argument-hint: [environment]
allowed-tools: Write, Bash(git:*), Bash(date:*)
---

# Initialize Deployment to $0

Branch: !`git branch --show-current`
Commit: !`git rev-parse HEAD`
Time: !`date -u +%Y-%m-%dT%H:%M:%SZ`

Write `.claude/deployment-state.local.md` with the frontmatter `workflow: deployment`,
`environment: $0`, `stage: initialized`, and `branch`, `commit` and `timestamp` taken from the lines
above.

Then tell the user to run `/deployment-validate`.
```

**`/deployment-validate`** moves the state on only if every check passes:

```markdown
---
description: Validate deployment
allowed-tools: Read, Edit, Bash(git branch --show-current), Bash(npm test), Bash(npm run build)
---

Reading state: @.claude/deployment-state.local.md

Run these with the Bash tool, one after another, and report each result as PASS or FAIL from what
the command did:

1. Branch check: `git branch --show-current` gives the branch named in the state
2. Tests: `npm test`
3. Build: `npm run build`

Only if all three pass, set `stage: validated` in the state file and tell the user to run
`/deployment-execute`. Otherwise stop at the first failure and leave the state as it is.
```

**`/deployment-execute`** checks the state before it acts, and has a way back:

```markdown
---
description: Execute deployment
allowed-tools: Read, Edit, Bash(./deploy.sh:*), Bash(./rollback.sh:*)
---

Reading state: @.claude/deployment-state.local.md

If the stage is not `validated`, stop and name `/deployment-validate`.

Run `./deploy.sh` with the environment of the state, using the Bash tool.

Only if it succeeds, set `stage: completed` in the state file, say that the deployment is complete
and name `/deployment-cleanup`. If it fails, report the error, run `./rollback.sh`, and say that the
earlier version is back only if that succeeded.
```

**`/deployment-cleanup`** removes the state:

```markdown
---
description: Clean up deployment
allowed-tools: Bash(rm .claude/deployment-state.local.md)
---

Remove the state with the Bash tool: `rm .claude/deployment-state.local.md`

Then say that the deployment workflow is complete.
```

## Resume

```markdown
---
description: Resume an interrupted deployment
allowed-tools: Read
---

State file: @.claude/deployment-state.local.md

Say when the workflow started, for which environment, and which stage it reached. Then ask whether
to go on from there, to start again, or to give up and clean up.
```

## Lock

A lock keeps two sessions from doing the same work at once:

```markdown
---
description: Start deployment
allowed-tools: Read, Write
---

If `.claude/deployment.lock` exists, a deployment is already running: say when it started, as
written in the file, name `/deployment-abort`, and stop.

Otherwise create that file with the current time, then deploy.
```

The last command of the workflow removes it (`allowed-tools: Bash(rm .claude/deployment.lock)`). So does the one that aborts, or an interrupted run blocks every later one.

## Commands That Start Commands

A command can name others as its steps: "Run `/format-code`, then `/lint-code`, then `/test-all`. Stop at the first that fails, and report what each found." Claude starts them with the Skill tool, except those that set `disable-model-invocation: true`. Keep each of them useful alone.

## Arguments with Defaults and Short Forms

There is no `${1:-staging}`. A positional argument that was not passed stays as literal text, so say what it then means:

```markdown
---
description: Deploy with optional version
argument-hint: "[environment] [version]"
---

Environment: $0
Version: $1

If a value above is still a literal placeholder, the argument was not passed. Use the default:
environment `staging`, version `latest`.

`d` stands for dev, `s` for staging, `p` for production. Go on only if the environment is then exactly
one of the three; otherwise deploy nothing and name them. Say which full name you understood.
```
