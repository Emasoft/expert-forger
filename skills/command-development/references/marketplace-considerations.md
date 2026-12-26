# Marketplace Considerations for Commands

Sections: Design for Distribution; User Experience for Unknown Users; Distribution Best Practices; Marketplace Presentation; Quality Standards; Testing for Distribution; Maintenance and Updates; Best Practices Summary.

Guidelines for creating commands designed for distribution and marketplace success.

## Overview

Commands distributed through marketplaces need additional consideration beyond personal use commands. They must work across environments, handle diverse use cases, and provide excellent user experience for unknown users.

## Design for Distribution

### Universal Compatibility

**Cross-platform considerations:**

```markdown
---
description: Cross-platform command
---

Copy the report to the clipboard with the Bash tool, using the clipboard program of this
platform. If there is none, print the report instead.
```

Shell lines that stand in the body of a command are text to Claude: nothing runs them. Say
what should happen and let Claude pick the command for the platform it is on.

### Minimal Dependencies

**Check for required tools:**

```markdown
---
description: Dependency-aware command
---

# Check Dependencies

This command needs git, jq and node. Check each with `command -v` using the Bash tool.
If one is missing, stop, name it and say where to get it:

- git: https://git-scm.com/downloads
- jq: https://jqlang.org/download/
- node: https://nodejs.org/
```

**Document optional dependencies:**

```markdown
<!--
DEPENDENCIES:
  Required:
  - git 2.0+: Version control
  - jq 1.6+: JSON processing

  Optional:
  - gh: GitHub CLI (for PR operations)
  - docker: Container operations (for containerized tests)

  Feature availability depends on installed tools.
-->
```

### Graceful Degradation

**Handle missing features:**

```markdown
---
description: Feature-aware command
---

# Feature Detection

Check with the Bash tool whether `gh` and `docker` are installed.

Without `gh`, do the local part only and say that installing it adds the GitHub features.
```

## User Experience for Unknown Users

### Clear Onboarding

**First-run experience:**

```markdown
---
description: Command with onboarding
allowed-tools: Read, Write
---

# First Run Check

If `.claude/command-initialized` does not exist, this is the first run: explain in a few lines
what the command does and how to call it, then create that file.

[Normal command execution...]
```

**Progressive feature discovery:**

```markdown
---
description: Command with tips
---

# Command Execution

[Main functionality...]

---

💡 TIP: Did you know?

You can speed up this command with the --fast flag:
  /command --fast [args]

For more tips: /command tips
```

### Comprehensive Error Handling

**Anticipate user mistakes:**

```markdown
---
description: Forgiving command
---

# User Input Handling

Argument: "$0"

The known options are `valid-option1` and `valid-option2`. If the argument is neither of them,
do not guess: name the closest one and ask whether it was meant. For `help`, or a typo of it,
show the help.
```

**Helpful diagnostics:**

```markdown
---
description: Diagnostic command
allowed-tools: Bash(uname -sm)
---

# Operation Failed

The operation could not complete.

Platform: !`uname -sm`

Check with your tools, and report what you find:
- Is this a git repository?
- Can the working directory be written to?
- Does `config.yml` exist?

Ask the user to include these findings in a support request.
```

## Distribution Best Practices

### Namespace Awareness

**Name collisions:** plugin commands are already namespaced as `/plugin-name:command`, so commands from different plugins cannot collide and no name prefix is needed.

```markdown
---
description: Namespaced command
---

<!--
COMMAND NAME: command

Invoked as /plugin-name:command, so it cannot collide with
commands from other plugins.

Alternative naming approaches:
- Use category subfolder: /plugin-name:category:command
- Use verb-noun: /plugin-name:verb-noun

Chosen approach: verb-noun
Reasoning: Clearest purpose
-->

# Command Name

[Implementation...]
```

**Document naming rationale:**

```markdown
<!--
NAMING DECISION:

Command name: /plugin-name:deploy-app

Alternatives considered:
- /deploy: Too generic
- /app-deploy: Less intuitive ordering
- /my-plugin-deploy: Repeats the plugin namespace

Final choice balances:
- Discoverability (clear purpose)
- Brevity (easy to type)
- Clarity (the plugin namespace already prevents conflicts)
-->
```

### Configurability

**User preferences:**

```markdown
---
description: Configurable command
allowed-tools: Read
---

# Load User Configuration

Defaults: verbose false, color true, max_results 10.

If `.claude/plugin-name.local.md` exists, read it: values in its frontmatter replace the defaults.
Otherwise say that this file can be created to change them.
```

**Sensible defaults:**

```markdown
---
description: Command with smart defaults
---

# Smart Defaults

Arguments: $ARGUMENTS

Defaults: format json, output to the chat, not verbose. The arguments override them, for example
`/command --format yaml --output file.txt --verbose`, and so does the frontmatter of
`.claude/plugin-name.local.md`.
```

### Version Compatibility

**Version checking:**

```markdown
---
description: Version-aware command
---

<!--
COMMAND VERSION: 2.1.0

COMPATIBILITY:
- Requires plugin version: >= 2.0.0
- Breaking changes from v1.x documented in MIGRATION.md

VERSION HISTORY:
- v2.1.0: Added --new-feature flag
- v2.0.0: BREAKING: Changed argument order
- v1.0.0: Initial release
-->

# Version Check

Read `${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`. If its version is below 2.0.0, stop:
say which version is installed, that 2.0.0 or later is needed, and how to update
(`/plugin update plugin-name`).
```

**Deprecation warnings:**

```markdown
---
description: Command with deprecation warnings
---

# Deprecation Check

Arguments: $ARGUMENTS

If they contain `--old-flag`, warn that it is deprecated since v2.0.0 and goes away in v3.0.0,
name `--new-flag` as the replacement, and then do what the old flag did.
```

## Marketplace Presentation

### Command Discovery

**Descriptive naming:**

```markdown
---
description: Review pull request with security and quality checks
---

<!-- GOOD: Descriptive name and description -->
```

```markdown
---
description: Do the thing
---

<!-- BAD: Vague description -->
```

**Searchable keywords:**

```markdown
<!--
KEYWORDS: security, code-review, quality, validation, audit

These keywords help users discover this command when searching
for related functionality in the marketplace.
-->
```

### Showcase Examples

**Compelling demonstrations:**

```markdown
---
description: Advanced code analysis command
---

# Code Analysis Command

This command performs deep code analysis with actionable insights.

## Demo: Quick Security Audit

Try it now:
\`\`\`
/analyze-code src/ --security
\`\`\`

**What you'll get:**
- Security vulnerability detection
- Code quality metrics
- Performance bottleneck identification
- Actionable recommendations

**Sample output:**
\`\`\`
Security Analysis Results
=========================

🔴 Critical (2):
  - SQL injection risk in users.js:45
  - XSS vulnerability in display.js:23

🟡 Warnings (5):
  - Unvalidated input in api.js:67
  ...

Recommendations:
1. Fix critical issues immediately
2. Review warnings before next release
3. Run /analyze-code --fix for auto-fixes
\`\`\`

---

Ready to analyze your code...

[Command implementation...]
```

### User Reviews and Feedback

**Feedback mechanism:**

```markdown
---
description: Command with feedback
---

# Command Complete

[Command results...]

---

**How was your experience?**

This helps improve the command for everyone.

Rate this command:
- 👍 Helpful
- 👎 Not helpful
- 🐛 Found a bug
- 💡 Have a suggestion

Reply with an emoji or:
- /command feedback

Your feedback matters!
```

**Usage analytics preparation:**

```markdown
<!--
ANALYTICS NOTES:

Track for improvement:
- Most common arguments
- Failure rates
- Average execution time
- User satisfaction scores

Privacy-preserving:
- No personally identifiable information
- Aggregate statistics only
- User opt-out respected
-->
```

## Quality Standards

### Professional Polish

**Consistent branding:**

```markdown
---
description: Branded command
---

# ✨ Command Name

Part of the [Plugin Name] suite

[Command functionality...]

---

**Need Help?**
- Documentation: https://docs.example.com
- Support: support@example.com
- Community: https://community.example.com

Powered by Plugin Name v2.1.0
```

**Attention to detail:**

```markdown
<!-- Details that matter -->

✓ Use proper emoji/symbols consistently
✓ Align output columns neatly
✓ Format numbers with thousands separators
✓ Use color/formatting appropriately
✓ Provide progress indicators
✓ Show estimated time remaining
✓ Confirm successful operations
```

### Reliability

**Idempotency:**

```markdown
---
description: Idempotent command
---

# Safe Repeated Execution

If `.claude/operation-completed.flag` exists, the operation was done already: show its content,
say that removing the file allows a second run, and stop.

Otherwise perform the operation, then write the date into that file.
```

**Atomic operations:**

```markdown
---
description: Atomic command
---

# Atomic Operation

Make the changes in a new temporary folder and check them there. Only if the check passes, move
them into `./target/`. Otherwise change nothing in `./target/` and say what failed.
```

## Testing for Distribution

### Pre-Release Checklist

```markdown
<!--
PRE-RELEASE CHECKLIST:

Functionality:
- [ ] Works on macOS
- [ ] Works on Linux
- [ ] Works on Windows (WSL)
- [ ] All arguments tested
- [ ] Error cases handled
- [ ] Edge cases covered

User Experience:
- [ ] Clear description
- [ ] Helpful error messages
- [ ] Examples provided
- [ ] First-run experience good
- [ ] Documentation complete

Distribution:
- [ ] No hardcoded paths
- [ ] Dependencies documented
- [ ] Configuration options clear
- [ ] Version number set
- [ ] Changelog updated

Quality:
- [ ] No TODO comments
- [ ] No debug code
- [ ] Performance acceptable
- [ ] Security reviewed
- [ ] Privacy considered

Support:
- [ ] README complete
- [ ] Troubleshooting guide
- [ ] Support contact provided
- [ ] Feedback mechanism
- [ ] License specified
-->
```

### Beta Testing

**Beta release approach:**

```markdown
---
description: Beta command (v0.9.0)
---

# 🧪 Beta Command

**This is a beta release**

Features may change based on feedback.

BETA STATUS:
- Version: 0.9.0
- Stability: Experimental
- Support: Limited
- Feedback: Encouraged

Known limitations:
- Performance not optimized
- Some edge cases not handled
- Documentation incomplete

Help improve this command:
- Report issues: /command report-issue
- Suggest features: /command suggest
- Join beta testers: /command join-beta

---

[Command implementation...]

---

**Thank you for beta testing!**

Your feedback helps make this command better.
```

## Maintenance and Updates

### Update Strategy

**Versioned commands:**

```markdown
<!--
VERSION STRATEGY:

Major (X.0.0): Breaking changes
- Document all breaking changes
- Provide migration guide
- Support old version briefly

Minor (x.Y.0): New features
- Backward compatible
- Announce new features
- Update examples

Patch (x.y.Z): Bug fixes
- No user-facing changes
- Update changelog
- Security fixes prioritized

Release schedule:
- Patches: As needed
- Minors: Monthly
- Majors: Annually or as needed
-->
```

**Update notifications:**

```markdown
---
description: Update-aware command
---

# Check for Updates

Current version: 2.1.0

If the release page of this plugin names a later version, say what is new and how to update
(`/plugin update plugin-name`), then go on.
```

## Best Practices Summary

### Distribution Design

1. **Universal**: Works across platforms and environments
2. **Self-contained**: Minimal dependencies, clear requirements
3. **Graceful**: Degrades gracefully when features unavailable
4. **Forgiving**: Anticipates and handles user mistakes
5. **Helpful**: Clear errors, good defaults, excellent docs

### Marketplace Success

1. **Discoverable**: Clear name, good description, searchable keywords
2. **Professional**: Polished presentation, consistent branding
3. **Reliable**: Tested thoroughly, handles edge cases
4. **Maintainable**: Versioned, updated regularly, supported
5. **User-focused**: Great UX, responsive to feedback

### Quality Standards

1. **Complete**: Fully documented, all features working
2. **Tested**: Works in real environments, edge cases handled
3. **Secure**: No vulnerabilities, safe operations
4. **Performant**: Reasonable speed, resource-efficient
5. **Ethical**: Privacy-respecting, user consent

With these considerations, commands become marketplace-ready and delight users across diverse environments and use cases.
