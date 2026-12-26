# Command Examples

Six complete commands for a project (`.claude/commands/`) or for yourself (`~/.claude/commands/`). Each shows another mechanism. All are written as instructions to Claude, not as messages to the user.

## 1. Read Only: `review.md`

`allowed-tools` only pre-approves; `disallowed-tools` takes the writing tools away.

```markdown
---
description: Review code for bugs and security issues
allowed-tools: Read, Grep, Bash(git diff:*)
disallowed-tools: Write, Edit
---

Changed files: !`git diff --name-only`

Review these files for logic errors, unhandled edge cases, injection, missing authorization and
secrets in the code.

For each finding give the file and line, the severity, what goes wrong with which input, and the fix.
The most serious come first. If there are none, say so.
```

Call: `/review`

## 2. One Argument for a Shell Command: `test-file.md`

The argument stays out of any injected command. Claude quotes it.

```markdown
---
description: Run tests for specific file
argument-hint: [test-file]
allowed-tools: Bash(npm test:*)
---

Use the Bash tool to run `npm test` on the file $0, quoted as one argument.

Say which tests failed and why, and suggest a fix for each. If no file stands above, explain the
usage instead: /test-file [test-file]
```

Call: `/test-file src/utils/helpers.test.ts`

## 3. State of the Project: `git-status.md`

Injected commands run before Claude reads the text. They hold no argument.

```markdown
---
description: Summarize Git repository status
allowed-tools: Bash(git:*)
---

Branch: !`git branch --show-current`
Status: !`git status --short`
Recent commits: !`git log --oneline -5`

Summarize what has changed, name anything unusual, and suggest the next step.
```

Call: `/git-status`

## 4. Two Files: `compare-files.md`

`@` puts the content of a file into the text.

```markdown
---
description: Compare two files
argument-hint: "[file1] [file2]"
---

Compare @$0 with @$1

Say what behaves differently, not which lines differ: breaking changes first, then new features,
then fixes. Name what else in the project has to change.
```

Call: `/compare-files src/old-api.ts src/new-api.ts`

## 5. Free Text and a Small Model: `quick-fix.md`

`$ARGUMENTS` is everything after the name of the command.

```markdown
---
description: Quick fix for common issues
argument-hint: [issue-description]
model: haiku
---

Fix this issue: $ARGUMENTS

Find the code, make the smallest change that solves it, and keep to the style around it. If it needs
more than a few lines, stop and say why.
```

Call: `/quick-fix button not responding to clicks`

## 6. Only by Hand: `deploy.md`

`disable-model-invocation` keeps Claude from starting it by itself.

```markdown
---
description: Deploy to specified environment
argument-hint: "[environment] [version]"
allowed-tools: Bash(kubectl:*), Read
disable-model-invocation: true
---

Cluster: !`kubectl cluster-info || echo "cluster not reachable"`

Deploy version $1 to $0. If the environment is not staging or production, or the version is missing,
deploy nothing and show the usage: /deploy [environment] [version]. If the cluster is not reachable,
stop.

1. Note the version that runs now, for a rollback.
2. Show the changes to the manifest and ask for a yes.
3. Apply them, and watch the rollout until it ends.
4. If it fails, go back to the noted version and report the error.
```

Call: `/deploy staging v1.2.3`
