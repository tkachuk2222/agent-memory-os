# Agent Memory OS

Give a new session the context to answer **“Can we promise this feature to a customer today?”** Claude compares product decisions with tests, implementation and rollout evidence. It keeps business rules, exceptions and handoffs in a small set of Markdown files that your team can review in Git.

## Three commands for a project

Run these in Claude Code. The text after the command is optional.

- `/agent-memory-os:setup-memory Trace checkout and preview the handbook.` Uses **onboard** to gather missing facts and ask before writing. Checks the handbook paths and supplies a prompt for a fresh session.
- `/agent-memory-os:review-project Check the trial limits in my pending changes.` Returns evidence, disagreements and a verdict in chat. Without an explicit target, it checks branch commits and pending edits. With no changes, it can audit a documented promise.
- `/agent-memory-os:end-session Save my checkpoint.` Preserves progress and gives you a restart prompt. Without explicit save permission the checkpoint stays in chat.

## Reviewers

Solo mode reviews directly by default. Dual mode compares independent Claude Code and Codex reports when available. The plugin does not launch another client. Multi mode adds specialists to a whole-change pass when you authorize them.

> /agent-memory-os:review-project Use multi mode. I authorize the three plugin reviewers to read the public checkout example and compare their findings.

1. **behavior-reviewer** checks the user journey, exceptions and regression risks.
2. **memory-reviewer** independently checks what the next session could misunderstand.
3. **cross-reviewer** receives the completed reports and checks disputed claims against the sources.

The three reviewers can read and search files. They cannot run tests or edit files. The coordinating session supplies permitted changes and baseline excerpts. Missing reviewers and unresolved questions are reported. Additional reviews can use more of your Claude allowance.

To resume in Claude Code or Codex, start a new session with this prompt.

> Read docs/memory/INDEX.md and the relevant topic. Which features can we promise today? Cite the evidence and note any rollout gaps.

## Other skills

- **memory-audit** · Check for unsupported promises, stale facts and contradictory guidance.
- **memory-remember** · Save a decision, the alternatives you rejected and when to revisit it.
- **memory-sync** · Reconcile relevant facts after a code change.
- **memory-handoff** · Save the current task, checks, blockers and next safe step.
- **memory-review** · Assess a change independently against the source and agreed behavior.
- **memory-cross-review** · Compare reports and test disagreements against the evidence.

In a read-only session ask for a proposed update in chat.

## Data handling

The plugin contains instructions only. It has no executable, hook, external server, account, analytics or background process. With your permission, Claude reads relevant project files, tests and history, interviews you and writes Markdown under `docs/memory/`. Your AI provider can process that information under your account settings. The plugin itself sends nothing to the publisher. Review the diff before sharing. Omit credentials and customer records.

[Privacy](https://github.com/tkachuk2222/agent-memory-os/blob/main/PRIVACY.md) · [Support](https://github.com/tkachuk2222/agent-memory-os/issues) · MIT
