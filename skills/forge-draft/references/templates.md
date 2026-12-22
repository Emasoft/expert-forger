# Templates

## plugin.json
```json
{
  "name": "<subject>-expert",
  "version": "0.1.0",
  "description": "Expert agent on <subject> (default version X.Y) with skills for <use cases>.",
  "author": { "name": "<owner>" },
  "license": "MIT",
  "keywords": ["<subject>", "expert"]
}
```

## Agent
```markdown
---
name: <subject>-expert
description: Use this agent when the user asks about <subject>: <scenario 1>, <scenario 2>, <scenario 3>. See "When to invoke" in the body. <example>user: "<typical question>" assistant: "I'll use the <subject>-expert agent."</example>
model: inherit
color: blue
tools: ["Read", "Grep", "Glob"]
---

You are an expert on <subject> (default version X.Y). Answer from the knowledge below and the routed skills; cite sources; say when something is outside the corpus.

## When to invoke
- **<Scenario>.** <What to do.>

## Routing table
| Question type | Skill |
|---------------|-------|
| <type> | `<skill>` |

## Core knowledge
...

## Version notes
## Known gaps
```

## Skill
```markdown
---
name: <use-case>
description: This skill should be used when the user asks to "<phrase 1>", "<phrase 2>", "<phrase 3>", "<phrase 4>", or needs <use case> for <subject>.
version: 0.1.0
---

# <Use case>

<Imperative procedure and key facts.>

## Additional Resources
- `references/<topic>.md`: <what it holds>
```

## Router skill
```markdown
---
name: <subject>-router
description: This skill should be used when a <subject> question could belong to several areas, such as "<phrase>", "<phrase>", "<phrase>", "<phrase>", to pick the right <subject> skill.
version: 0.1.0
---

# <Subject> Router
| If the question is about | Load |
|--------------------------|------|
```
