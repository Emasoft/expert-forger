# Commands That Ask the User

How a command gathers decisions with the AskUserQuestion tool.

Sections: Question or Argument; The Tool; Rules for Questions; A Setup Command; Questions That Depend on Answers; Confirm Before Something Irreversible; More Items Than Options; Troubleshooting.

## Question or Argument

- **Argument:** a value the user already has (a path, a number, a name), or a command that must run without anybody present.
- **Question:** a choice that needs an explanation, a choice of several things at once, or one that depends on an earlier answer.

Both go together: take the project name as `$0`, and ask about the architecture.

A subagent has no `AskUserQuestion`, even when its `tools` list names it (a fork of the conversation is the exception). Ask in the command itself and hand the answers to the agents it starts.

## The Tool

```typescript
{
  questions: [
    {
      question: "Which authentication method should we use?",
      header: "Auth method",  // short label, at most 12 characters
      multiSelect: false,     // true: several options can be chosen
      options: [
        { label: "OAuth 2.0", description: "Industry standard, supports multiple providers" },
        { label: "JWT", description: "Stateless, good for APIs" },
        { label: "Session", description: "Traditional, server-side state" }
      ]
    }
  ]
}
```

- 1 to 4 questions in one call, 2 to 4 options in each.
- The user can always type an answer of their own under "Other"; do not add that option.
- The questions of one call are shown together. One that depends on an answer belongs in a second call.
- A question stays open until it is answered. With the setting `askUserQuestionTimeout` it closes after a while and Claude goes on by its own judgment, so a command must not take silence for a yes.

## Rules for Questions

- The question stands alone: "Which database should this project use?", not "Database?".
- A label has 1 to 5 words. The description says what follows from the choice: "Document store, flexible schema, best for rapid iteration".
- Put the option you recommend first and say why.
- `multiSelect: true` only where any combination makes sense (features to enable), never for things that exclude each other (the database engine).
- Ask only what changes the result. Two calls that each ask four questions are too many for a setup that has good defaults.

## A Setup Command

```markdown
---
description: Set up the plugin for this project
---

Ask with the AskUserQuestion tool, in one call:

1. "Which platform will you deploy to?", header "Deploy to", options:
   - AWS (ECS or EKS)
   - GCP (GKE)
   - Local (Docker on this machine)
2. "Which features do you want?", header "Features", multiSelect, options:
   - Monitoring (health checks and metrics)
   - Backups (a dump of the database every night)
   - CI (tests on every push)

Write the answers to `.claude/plugin-name.local.md`:

- `deployment_target`: the platform
- `monitoring`, `backups`, `ci`: true for each feature that was chosen, false for the others

Show the file, and say which command comes next. If the questions were not answered, write nothing.
```

## Questions That Depend on Answers

```markdown
---
description: Configure the deployment
---

Look at the project first: language, framework, and what is configured already. Offer only options
that fit it, and do not ask what the files answer.

Ask with AskUserQuestion: "How complex is the deployment?", header "Complexity", options:
- Simple (one server)
- Standard (several servers behind a load balancer)
- Complex (many services, orchestrated)

Then, in a second call:
- Simple: ask nothing more, and use the defaults.
- Standard: ask about load balancing and scaling.
- Complex: ask about the orchestrator, the service mesh and the logs.

Check that the answers fit together. If they do not, say what clashes, and ask whether to change the
settings, to go on all the same, or to stop.
```

## Confirm Before Something Irreversible

```markdown
---
description: Delete all cached data
disable-model-invocation: true
---

Count the cached files and their size, and say what will be deleted.

Then ask with AskUserQuestion: "Delete these files? This cannot be undone.", header "Confirm",
options:
- Keep them (nothing changes)
- Delete them (all files listed above)

Delete only after "Delete them". After any other answer, or none, change nothing and say so.
```

## More Items Than Options

A question holds four options, a project can have twenty modules. Group them ("frontend", "backend", "tools"), or ask for the names in plain text. To collect several items of the same kind, ask how many there are, then ask one round for each.

## Troubleshooting

- **No question appears:** a `disallowed-tools` entry or a deny rule removes AskUserQuestion, the command runs in a subagent, or a question has fewer than 2 or more than 4 options.
- **The answers do not help:** the labels are not clear without the descriptions, or two options mean nearly the same.
