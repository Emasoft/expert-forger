# Plugin Command Examples

Practical examples of commands designed for Claude Code plugins, demonstrating plugin-specific patterns and features.

## Table of Contents

1. [Simple Plugin Command](#1-simple-plugin-command)
2. [Script-Based Analysis](#2-script-based-analysis)
3. [Template-Based Generation](#3-template-based-generation)
4. [Multi-Script Workflow](#4-multi-script-workflow)
5. [Configuration-Driven Deployment](#5-configuration-driven-deployment)
6. [Agent Integration](#6-agent-integration)
7. [Skill Integration](#7-skill-integration)
8. [Multi-Component Workflow](#8-multi-component-workflow)
9. [Validated Input Command](#9-validated-input-command)
10. [Environment-Aware Command](#10-environment-aware-command)

---

## 1. Simple Plugin Command

**Use case:** Basic command that uses plugin script

**File:** `commands/analyze.md`

```markdown
---
description: Analyze code quality using plugin tools
argument-hint: [file-path]
allowed-tools: Bash(node ${CLAUDE_PLUGIN_ROOT}/scripts/quality-check.js:*), Read
---

Analyze @$0 using plugin's quality checker. Use the Bash tool to run `node ${CLAUDE_PLUGIN_ROOT}/scripts/quality-check.js` on $0, quoted as one argument.

Review the analysis output and provide:
1. Summary of findings
2. Priority issues to address
3. Suggested improvements
4. Code quality score interpretation
```

**Key features:**
- Uses `${CLAUDE_PLUGIN_ROOT}` for portable path
- Combines file reference with script execution
- Simple single-purpose command

---

## 2. Script-Based Analysis

**Use case:** Run comprehensive analysis using multiple plugin scripts

**File:** `commands/full-audit.md`

```markdown
---
description: Complete code audit using plugin suite
argument-hint: [directory]
allowed-tools: Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/security-scan.sh:*), Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/perf-analyze.sh:*), Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/best-practices.sh:*)
model: sonnet
---

Run a complete audit on $0. Use the Bash tool, with the directory as one quoted argument, for each of:

- **Security scan:** `bash ${CLAUDE_PLUGIN_ROOT}/scripts/security-scan.sh`
- **Performance analysis:** `bash ${CLAUDE_PLUGIN_ROOT}/scripts/perf-analyze.sh`
- **Best practices check:** `bash ${CLAUDE_PLUGIN_ROOT}/scripts/best-practices.sh`

Analyze all results and create comprehensive report including:
- Critical issues requiring immediate attention
- Performance optimization opportunities
- Security vulnerabilities and fixes
- Overall health score and recommendations
```

**Key features:**
- Multiple script executions
- Organized output sections
- Comprehensive workflow
- Clear reporting structure

---

## 3. Template-Based Generation

**Use case:** Generate documentation following plugin template

**File:** `commands/gen-api-docs.md`

```markdown
---
description: Generate API documentation from template
argument-hint: [api-file]
---

Template structure: @${CLAUDE_PLUGIN_ROOT}/templates/api-documentation.md

API implementation: @$0

Generate complete API documentation following the template format above.

Ensure documentation includes:
- Endpoint descriptions with HTTP methods
- Request/response schemas
- Authentication requirements
- Error codes and handling
- Usage examples with curl commands
- Rate limiting information

Format output as markdown suitable for README or docs site.
```

**Key features:**
- Uses plugin template
- Combines template with source file
- Standardized output format
- Clear documentation structure

---

## 4. Multi-Script Workflow

**Use case:** Orchestrate build, test, and deploy workflow

**File:** `commands/release.md`

```markdown
---
description: Execute complete release workflow
argument-hint: [version]
allowed-tools: Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/pre-release-check.sh:*), Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/build-release.sh:*), Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/run-tests.sh), Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/package.sh:*), Read
---

Release version $0. If that is no version such as 1.4.0, stop and say so.

Run these with the Bash tool, one after the other, with the version as one quoted argument where a step takes it. Stop at the first step that fails:

1. **Pre-release validation:** `bash ${CLAUDE_PLUGIN_ROOT}/scripts/pre-release-check.sh` with the version
2. **Build artifacts:** `bash ${CLAUDE_PLUGIN_ROOT}/scripts/build-release.sh` with the version
3. **Run test suite:** `bash ${CLAUDE_PLUGIN_ROOT}/scripts/run-tests.sh`
4. **Package release:** `bash ${CLAUDE_PLUGIN_ROOT}/scripts/package.sh` with the version

Review all step outputs and report:
1. Any failures or warnings
2. Build artifacts location
3. Test results summary
4. Next steps for deployment
5. Rollback plan if needed
```

**Key features:**
- Multi-step workflow
- Sequential script execution
- Clear step numbering
- Comprehensive reporting

---

## 5. Configuration-Driven Deployment

**Use case:** Deploy using environment-specific plugin configuration

**File:** `commands/deploy.md`

```markdown
---
description: Deploy application to environment
argument-hint: [environment]
allowed-tools: Read, Bash(git rev-parse:*), Bash(${CLAUDE_PLUGIN_ROOT}/scripts/deploy.sh:*)
---

Deployment configuration for $0: @${CLAUDE_PLUGIN_ROOT}/config/$0-deploy.json

Current git state: !`git rev-parse --short HEAD`

Build info: name and version in @package.json

Deploy with the Bash tool: `${CLAUDE_PLUGIN_ROOT}/scripts/deploy.sh`, with $0 as one quoted argument, using the configuration above.

Deployment checklist:
1. Validate configuration settings
2. Build application for $0
3. Run pre-deployment tests
4. Deploy to target environment
5. Run smoke tests
6. Verify deployment success
7. Update deployment log

Report deployment status and any issues encountered.
```

**Key features:**
- Environment-specific configuration
- Dynamic config file loading
- Pre-deployment validation
- Structured checklist

---

## 6. Agent Integration

**Use case:** Command that launches plugin agent for complex task

**File:** `commands/deep-review.md`

```markdown
---
description: Deep code review using plugin agent
argument-hint: [file-or-directory]
---

Initiate comprehensive code review of @$0 using the code-reviewer agent.

The agent will perform:
1. **Static analysis** - Check for code smells and anti-patterns
2. **Security audit** - Identify potential vulnerabilities
3. **Performance review** - Find optimization opportunities
4. **Best practices** - Ensure code follows standards
5. **Documentation check** - Verify adequate documentation

The agent has access to:
- Plugin's linting rules: ${CLAUDE_PLUGIN_ROOT}/config/lint-rules.json
- Security checklist: ${CLAUDE_PLUGIN_ROOT}/checklists/security.md
- Performance guidelines: ${CLAUDE_PLUGIN_ROOT}/docs/performance.md

Note: This uses the Agent tool to launch the plugin's code-reviewer agent for thorough analysis.
```

**Key features:**
- Delegates to plugin agent
- Documents agent capabilities
- References plugin resources
- Clear scope definition

---

## 7. Skill Integration

**Use case:** Command that leverages plugin skill for specialized knowledge

**File:** `commands/document-api.md`

```markdown
---
description: Document API following plugin standards
argument-hint: [api-file]
---

API source code: @$0

Generate API documentation following the plugin's API documentation standards.

Use the api-documentation-standards skill to ensure:
- **OpenAPI compliance** - Follow OpenAPI 3.0 specification
- **Consistent formatting** - Use plugin's documentation style
- **Complete coverage** - Document all endpoints and schemas
- **Example quality** - Provide realistic usage examples
- **Error documentation** - Cover all error scenarios

The skill provides:
- Standard documentation templates
- API documentation best practices
- Common patterns for this codebase
- Quality validation criteria

Generate production-ready API documentation.
```

**Key features:**
- Invokes plugin skill by name
- Documents skill purpose
- Clear expectations
- Leverages skill knowledge

---

## 8. Multi-Component Workflow

**Use case:** Complex workflow using agents, skills, and scripts

**File:** `commands/complete-review.md`

```markdown
---
description: Comprehensive review using all plugin components
argument-hint: [file-path]
allowed-tools: Bash(node ${CLAUDE_PLUGIN_ROOT}/scripts/analyze.js:*), Read
---

Target file: @$0

Execute comprehensive review workflow:

**Phase 1: Automated Analysis**
Use the Bash tool to run the plugin analyzer `node ${CLAUDE_PLUGIN_ROOT}/scripts/analyze.js` on $0, quoted as one argument.

**Phase 2: Deep Review (Agent)**
Launch the code-quality-reviewer agent for detailed analysis.
Agent will examine:
- Code structure and organization
- Error handling patterns
- Testing coverage
- Documentation quality

**Phase 3: Standards Check (Skill)**
Use the coding-standards skill to validate:
- Naming conventions
- Code formatting
- Best practices adherence
- Framework-specific patterns

**Phase 4: Report Generation**
Template: @${CLAUDE_PLUGIN_ROOT}/templates/review-report.md

Compile all findings into comprehensive report following template.

**Phase 5: Recommendations**
Generate prioritized action items:
1. Critical issues (must fix)
2. Important improvements (should fix)
3. Nice-to-have enhancements (could fix)

Include specific file locations and suggested changes for each item.
```

**Key features:**
- Multi-phase workflow
- Combines scripts, agents, skills
- Template-based reporting
- Prioritized outputs

---

## 9. Validated Input Command

**Use case:** Command with input validation and error handling

**File:** `commands/build-env.md`

```markdown
---
description: Build for specific environment with validation
argument-hint: [environment]
allowed-tools: Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/build.sh" *), Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/validate-build.sh" *), Bash(test:*), Bash(echo:*), Bash(ls:*), Bash(true)
---

Environment: $0. It is valid only if it is exactly one of dev, staging and prod.

Check build script exists: !`test -x ${CLAUDE_PLUGIN_ROOT}/scripts/build.sh && echo "EXISTS" || echo "MISSING"`

Configurations available: !`ls ${CLAUDE_PLUGIN_ROOT}/config || true`

If all validations pass (inline commands all run before Claude reads this, so run the conditional steps with the Bash tool):

**Configuration:** @${CLAUDE_PLUGIN_ROOT}/config/$0.json

**Execute build:** run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/build.sh"` with the environment

**Validation results:** run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/validate-build.sh"` with the environment

Report build status and any issues.

If validations fail:
- Explain which validation failed
- Provide expected values/locations
- Suggest corrective actions
- Document troubleshooting steps
```

**Key features:**
- Input validation
- Resource existence checks
- Error handling
- Helpful error messages
- Graceful failure handling

---

## 10. Environment-Aware Command

**Use case:** Command that adapts behavior based on environment

**File:** `commands/run-checks.md`

```markdown
---
description: Run environment-appropriate checks
argument-hint: [environment]
allowed-tools: Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/test-full.sh"), Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/security-scan.sh"), Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/perf-check.sh"), Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/compliance.sh"), Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/test-basic.sh"), Bash(bash "${CLAUDE_PLUGIN_ROOT}/scripts/lint.sh"), Read
---

Environment: $0

Load environment configuration: @${CLAUDE_PLUGIN_ROOT}/config/$0-checks.json

**For production environment** (run with the Bash tool, not inline, because inline commands always run):
- Full test suite: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/test-full.sh"`
- Security scan: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/security-scan.sh"`
- Performance audit: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/perf-check.sh"`
- Compliance check: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/compliance.sh"`

**For non-production environments:**
- Basic tests: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/test-basic.sh"`
- Quick lint: `bash "${CLAUDE_PLUGIN_ROOT}/scripts/lint.sh"`

Analyze results based on environment requirements:

**Production:** All checks must pass with zero critical issues
**Staging:** No critical issues, warnings acceptable
**Development:** Focus on blocking issues only

Report status and recommend proceed/block decision.
```

**Key features:**
- Environment-aware logic
- Conditional execution
- Different validation levels
- Appropriate reporting per environment

---

## Common Patterns Summary

### Pattern: Plugin Script Execution
```markdown
Use the Bash tool to run `node ${CLAUDE_PLUGIN_ROOT}/scripts/script-name.js` on $0, quoted as one argument.
```
Use for: Running plugin-provided Node.js scripts. An argument never goes into an injected command: whatever stands in it would run as shell text.

### Pattern: Plugin Configuration Loading
```markdown
@${CLAUDE_PLUGIN_ROOT}/config/config-name.json
```
Use for: Loading plugin configuration files

### Pattern: Plugin Template Usage
```markdown
@${CLAUDE_PLUGIN_ROOT}/templates/template-name.md
```
Use for: Using plugin templates for generation

### Pattern: Agent Invocation
```markdown
Launch the [agent-name] agent for [task description].
```
Use for: Delegating complex tasks to plugin agents

### Pattern: Skill Reference
```markdown
Use the [skill-name] skill to ensure [requirements].
```
Use for: Leveraging plugin skills for specialized knowledge

### Pattern: Input Validation
```markdown
If $0 is not one of [allowed values], stop and say which values are allowed.
```
Use for: Validating command arguments

### Pattern: Resource Validation
```markdown
Check exists: !`test -f ${CLAUDE_PLUGIN_ROOT}/path/file && echo "YES" || echo "NO"`
```
Use for: Verifying required plugin files exist

---

## Development Tips

### Testing Plugin Commands

1. **Test with the plugin loaded for one session:**
   ```bash
   claude --plugin-dir /path/to/plugin
   # then type: /plugin-name:command-name args
   ```

2. **Verify ${CLAUDE_PLUGIN_ROOT} expansion:**
   ```bash
   # Add debug output to command
   !`echo "Plugin root: ${CLAUDE_PLUGIN_ROOT}"`
   ```

3. **Test across different working directories:**
   ```bash
   cd /tmp && claude --plugin-dir /path/to/plugin
   cd /other/project && claude --plugin-dir /path/to/plugin
   ```

4. **Validate resource availability:**
   ```bash
   # Check all plugin resources exist
   !`ls -la ${CLAUDE_PLUGIN_ROOT}/scripts/`
   !`ls -la ${CLAUDE_PLUGIN_ROOT}/config/`
   ```

### Common Mistakes to Avoid

1. **Using relative paths instead of ${CLAUDE_PLUGIN_ROOT}:**
   ```markdown
   # Wrong
   !`node ./scripts/analyze.js`

   # Correct
   !`node ${CLAUDE_PLUGIN_ROOT}/scripts/analyze.js`
   ```

2. **Forgetting to allow required tools:**
   ```markdown
   # Missing allowed-tools
   !`bash script.sh`  # Will fail without Bash permission

   # Correct
   ---
   allowed-tools: Bash(bash ${CLAUDE_PLUGIN_ROOT}/scripts/script.sh)
   ---
   !`bash ${CLAUDE_PLUGIN_ROOT}/scripts/script.sh`
   ```

3. **Not validating inputs:**
   ```markdown
   # Risky - no validation
   Deploy to $0 environment

   # Better - with validation
   If $0 is not exactly one of dev, staging and prod, stop and say so.
   Deploy to $0 environment
   ```

4. **Hardcoding plugin paths:**
   ```markdown
   # Wrong - breaks on different installations
   @/home/user/.claude/plugins/my-plugin/config.json

   # Correct - works everywhere
   @${CLAUDE_PLUGIN_ROOT}/config.json
   ```

---

For detailed plugin-specific features, see `references/plugin-features-reference.md`.
For general command development, see main `SKILL.md`.
