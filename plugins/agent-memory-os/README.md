# Agent Memory OS

Give a new session the context to answer **“Can we promise this feature to a customer today?”** Claude compares product decisions with tests, implementation and rollout evidence. It keeps business rules, exceptions and handoffs in a small set of Markdown files that your team can review in Git.

## First session

If you are installing directly from GitHub, use this command in Claude Code 2.1.275 or later.

```text
/plugin install agent-memory-os --marketplace tkachuk2222/agent-memory-os
```

Open a project and ask Claude to use the onboarding skill.

> /agent-memory-os:onboard Trace one user journey. Show where the README disagrees with the code. Ask only about missing facts. Preview the changes before writing.

Solo mode works with Claude alone. For shared memory, request Codex support too. Both clients can then read the same files through their own project instructions. You can also request two independent reviews or assign specialist reviews when those agents are available and authorized.

## Next session

- **memory-audit** · Check for unsupported promises, stale facts and contradictory guidance.
- **memory-remember** · Save a decision, the alternatives you rejected and when to revisit it.
- **memory-sync** · Reconcile relevant facts after a code change.
- **memory-handoff** · Save the current task, checks, blockers and next safe step.
- **memory-review** · Assess a change independently against the source and agreed behavior.
- **memory-cross-review** · Compare reports and test disagreements against the evidence.

Use the plugin prefix in Claude Code, for example `/agent-memory-os:memory-audit`. In a read-only session ask for a proposed update in chat.

## Data handling

The plugin contains instructions only. It has no executable, hook, external server, account, analytics or background process. With your permission, Claude reads relevant project files, tests and history, interviews you and writes Markdown under `docs/memory/` plus short project instructions. Your AI provider can process that information under your account settings. The plugin itself sends nothing to the publisher. Review the diff before sharing. Omit credentials and customer records.

[Privacy](https://github.com/tkachuk2222/agent-memory-os/blob/main/PRIVACY.md) · [Support](https://github.com/tkachuk2222/agent-memory-os/issues) · MIT
