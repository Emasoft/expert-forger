# Advanced Workflow Patterns

Sections: Multi-Step Command Patterns; Command Composition Patterns; Workflow State Management; Workflow Coordination Patterns; Advanced Argument Handling; Error Handling in Workflows; Best Practices; Example: Complete Deployment Workflow.

Multi-step command sequences and composition patterns for complex workflows.

## Overview

Advanced workflows combine multiple commands, coordinate state across invocations, and create sophisticated automation sequences. These patterns enable building complex functionality from simple command building blocks.

## Multi-Step Command Patterns

### Sequential Workflow Command

Commands that guide users through multi-step processes:

```markdown
---
description: Complete PR review workflow
argument-hint: [pr-number]
allowed-tools: Bash(gh:*), Read, Grep
---

# PR Review Workflow for #$0

Check that $0 is a number. If not, stop. Run the commands below with the Bash tool, and put that number in place of N.

## Step 1: Fetch PR Details
`gh pr view N --json title,body,author,files`

## Step 2: Review Files
Files changed: `gh pr diff N --name-only`

For each file:
- Check code quality
- Verify tests exist
- Review documentation

## Step 3: Run Checks
Test status: `gh pr checks N`

Verify:
- All tests passing
- No merge conflicts
- CI/CD successful

## Step 4: Provide Feedback

Summarize:
- Issues found (critical/minor)
- Suggestions for improvement
- Approval recommendation

Would you like to:
1. Approve PR
2. Request changes
3. Leave comments only

Reply with your choice and I'll help complete the action.
```

**Key features:**
- Numbered steps for clarity
- Bash execution for context
- Decision points for user input
- Next action suggestions

### State-Carrying Workflow

Commands that maintain state between invocations:

```markdown
---
description: Initialize deployment workflow
allowed-tools: Write, Bash(git:*)
---

# Initialize Deployment

Creating deployment tracking file...

Current branch: !`git branch --show-current`
Latest commit: !`git log -1 --format=%H`

Write `.claude/deployment-state.local.md` with the frontmatter `initialized: true`, `branch`,
`commit`, `timestamp` and `status: initialized`, taking branch and commit from the lines above.

Then tell the user to run `/deploy-test`, followed by `/deploy-build` and `/deploy-execute`.
```

**Next command** (`/deploy-test`):
```markdown
---
description: Run deployment tests
allowed-tools: Read, Edit, Bash(npm:*)
---

State: @.claude/deployment-state.local.md

Run `npm test` with the Bash tool (an inline command that fails would abort the whole command).

Only if the tests pass, set `status: tested` in the state file with the Edit tool and tell the user
to run `/deploy-build`. Otherwise report the failures and leave the state as it is.
```

**Pattern benefits:**
- Persistent state across commands
- Clear workflow progression
- Safety checkpoints
- Resume capability

### Conditional Workflow Branching

Commands that adapt based on conditions:

```markdown
---
description: Smart deployment workflow
argument-hint: [environment]
allowed-tools: Bash(git:*), Bash(npm:*), Read
---

# Deploy to $0

## Pre-flight Checks

Branch: !`git branch --show-current`
Status: !`git status --short`

**Checking conditions:**

1. Branch status:
   - If main/master: Require approval
   - If feature branch: Warning about target
   - If hotfix: Fast-track process

2. Tests:
   !`npm test || echo "TESTS FAILED"`
   - If tests fail: STOP - fix tests first
   - If tests pass: Continue

3. Environment:
   - If $0 = 'production': Extra validation
   - If $0 = 'staging': Standard process
   - If $0 = 'dev': Minimal checks

**Workflow decision:**
Based on above, proceeding with: [determined workflow]

[Conditional steps based on environment and status]

Ready to deploy? (yes/no)
```

## Command Composition Patterns

### Command Chaining

Commands designed to work together:

```markdown
---
description: Prepare for code review
---

# Prepare Code Review

Running preparation sequence:

1. Format code: /format-code
2. Run linter: /lint-code
3. Run tests: /test-all
4. Generate coverage: /coverage-report
5. Create review summary: /review-summary

This is a meta-command. After completing each step above,
I'll compile results and prepare comprehensive review materials.

Starting sequence...
```

**Individual commands** are simple:
- `/format-code` - Just formats
- `/lint-code` - Just lints
- `/test-all` - Just tests

**Composition command** orchestrates them.

### Pipeline Pattern

Commands that process output from previous commands:

```markdown
---
description: Analyze test failures
---

# Analyze Test Failures

## Step 1: Get test results
(Run /test-all first if not done)

Reading test output...

## Step 2: Categorize failures
- Flaky tests (random failures)
- Consistent failures
- New failures vs existing

## Step 3: Prioritize
Rank by:
- Impact (critical path vs edge case)
- Frequency (always fails vs sometimes)
- Effort (quick fix vs major work)

## Step 4: Generate fix plan
For each failure:
- Root cause hypothesis
- Suggested fix approach
- Estimated effort

Would you like me to:
1. Fix highest priority failure
2. Generate detailed fix plans for all
3. Create GitHub issues for each
```

## Workflow State Management

### Using .local.md Files

Store workflow state in plugin-specific files:

```markdown
.claude/plugin-name-workflow.local.md:

---
workflow: deployment
stage: testing
started: 2025-01-15T10:30:00Z
environment: staging
branch: feature/new-api
commit: abc123def
tests_passed: false
build_complete: false
---

# Deployment Workflow State

Current stage: Testing
Started: 2025-01-15 10:30 UTC

Completed steps:
- ✅ Validation
- ✅ Branch check
- ⏳ Testing (in progress)

Pending steps:
- Build
- Deploy
- Smoke tests
```

**Reading state in commands:**

```markdown
---
description: Continue deployment workflow
allowed-tools: Read, Write
---

Reading workflow state from .claude/plugin-name-workflow.local.md...

Current stage: @.claude/plugin-name-workflow.local.md

[Parse YAML frontmatter to determine next step]

Next action based on state: [determined action]
```

### Workflow Recovery

Handle interrupted workflows:

```markdown
---
description: Resume deployment workflow
allowed-tools: Read
---

# Resume Deployment

Checking for interrupted workflow...

State file: @.claude/plugin-name-workflow.local.md

**Workflow found:**
- Started: [timestamp]
- Environment: [env]
- Last completed: [step]

**Recovery options:**
1. Resume from last step
2. Restart from beginning
3. Abort and clean up

Which would you like? (1/2/3)
```

## Workflow Coordination Patterns

### Cross-Command Communication

Commands that signal each other:

```markdown
---
description: Mark feature complete
allowed-tools: Write
---

# Mark Feature Complete

Create `.claude/feature-complete.flag` with the Write tool.

This signals other commands that feature is ready for:
- Integration testing (/integration-test will auto-detect)
- Documentation generation (/docs-generate will include)
- Release notes (/release-notes will add)

Then say that the feature is marked complete.
```

**Other commands check for flag:**

```markdown
---
description: Generate release notes
allowed-tools: Read, Bash(git:*)
---

If `.claude/feature-complete.flag` exists, the feature is ready: include it in the release notes.
```

### Workflow Locking

Prevent concurrent workflow execution:

```markdown
---
description: Start deployment
allowed-tools: Read, Write
---

# Start Deployment

If `.claude/deployment.lock` exists, a deployment is already running: say when it started, as
written in the file, name `/deployment-abort`, and stop.

Otherwise create that file with the current time, then deploy.
```

**Lock cleanup:**

```markdown
---
description: Complete deployment
allowed-tools: Bash(rm .claude/deployment.lock)
---

Deployment complete.

Remove the lock with the Bash tool: `rm .claude/deployment.lock`
```

## Advanced Argument Handling

### Optional Arguments with Defaults

```markdown
---
description: Deploy with optional version
argument-hint: "[environment] [version]"
---

Environment: $0
Version: $1

If a value above is still a literal placeholder, the argument was not passed. Use the default:
- Environment defaults to 'staging'
- Version defaults to 'latest'
```

Commands have no shell-style `${1:-staging}` defaults. A positional argument that was not passed stays as literal text.

### Argument Validation

```markdown
---
description: Deploy to validated environment
argument-hint: [environment]
---

Environment: $0

Go on only if the environment is exactly dev, staging or production. Otherwise deploy nothing and
name the three.
```

### Argument Transformation

```markdown
---
description: Deploy with shorthand
argument-hint: [env-shorthand]
---

Input: $0

Expanding shorthand:
- d/dev → development
- s/stg → staging
- p/prod → production

Say which full name you understood, then deploy to it. For anything else, ask.
```

## Error Handling in Workflows

### Graceful Failure

```markdown
---
description: Resilient deployment workflow
---

# Deployment Workflow

Running steps with error handling...

## Step 1: Tests
Run `npm test` with the Bash tool (an inline command that fails would abort the whole command).

If the tests fail:
  ERROR: Tests failed

  Options:
  1. Fix tests and retry
  2. Skip tests (NOT recommended)
  3. Abort deployment

  What would you like to do?

  [Wait for user input before continuing]

## Step 2: Build
[Continue only if Step 1 succeeded]
```

### Rollback on Failure

```markdown
---
description: Deployment with rollback
allowed-tools: Bash(current-version.sh)
---

# Deploy with Rollback

Saving current state for rollback...
Previous version: !`current-version.sh`

Deploying new version...

Run `deploy.sh` with the Bash tool. Say that the deployment is complete only if it succeeds.

If it fails:
  DEPLOYMENT FAILED

  Initiating automatic rollback...
  Run `rollback.sh` with the Bash tool.

  Rolled back to previous version (say so only if `rollback.sh` succeeded).
  Check logs for failure details.
```

### Checkpoint Recovery

```markdown
---
description: Workflow with checkpoints
---

# Multi-Stage Deployment

## Checkpoint 1: Validation
Run `validate.sh` with the Bash tool. Only if it succeeds, add the line `checkpoint:validation` to
`.claude/deployment-checkpoints.log`.

## Checkpoint 2: Build
Run `build.sh` with the Bash tool. Only if it succeeds, add the line `checkpoint:build` to the same
file.

## Checkpoint 3: Deploy
Run `deploy.sh` with the Bash tool. Only if it succeeds, add the line `checkpoint:deploy` to the
same file.

If any step fails, resume with:
/deployment-resume [last-successful-checkpoint]
```

## Best Practices

### Workflow Design

1. **Clear progression**: Number steps, show current position
2. **Explicit state**: Don't rely on implicit state
3. **User control**: Provide decision points
4. **Error recovery**: Handle failures gracefully
5. **Progress indication**: Show what's done, what's pending

### Command Composition

1. **Single responsibility**: Each command does one thing well
2. **Composable design**: Commands work together easily
3. **Standard interfaces**: Consistent input/output formats
4. **Loose coupling**: Commands don't depend on each other's internals

### State Management

1. **Persistent state**: Use .local.md files
2. **Atomic updates**: Write complete state files atomically
3. **State validation**: Check state file format/completeness
4. **Cleanup**: Remove stale state files
5. **Documentation**: Document state file formats

### Error Handling

1. **Fail fast**: Detect errors early
2. **Clear messages**: Explain what went wrong
3. **Recovery options**: Provide clear next steps
4. **State preservation**: Keep state for recovery
5. **Rollback capability**: Support undoing changes

## Example: Complete Deployment Workflow

### Initialize Command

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

### Validation Command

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

### Execution Command

```markdown
---
description: Execute deployment
allowed-tools: Read, Bash(./deploy.sh:*), Write
---

Reading state: @.claude/deployment-state.local.md

Executing deployment to [environment]...

Run `deploy.sh` with that environment, using the Bash tool.

Only if it succeeds, set `stage: completed` in the state file with the Write tool, say that the
deployment is complete and name `/deployment-cleanup`. Otherwise report the error.
```

### Cleanup Command

```markdown
---
description: Clean up deployment
allowed-tools: Bash(rm .claude/deployment-state.local.md)
---

Remove the state with the Bash tool: `rm .claude/deployment-state.local.md`

Then say that the deployment workflow is complete.
```

This complete workflow demonstrates state management, sequential execution, error handling, and clean separation of concerns across multiple commands.
