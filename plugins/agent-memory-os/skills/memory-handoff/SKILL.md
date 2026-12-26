---
name: memory-handoff
description: Prepare a concise checkpoint so another session or agent can resume the same task. Use when asked to hand off work, pause a task or preserve current progress.
---

# Hand off work

Read the current request, `docs/memory/INDEX.md` and any existing `docs/memory/handoff.md` in the target project. Verify the current branch, revision, relevant working changes and test evidence. Outside Git, identify the project and files directly.

Write a short dated checkpoint in `docs/memory/handoff.md` when saving is requested or required by project instructions. Otherwise return it in chat. Preserve unrelated tasks and user edits. Replace stale status for this task while retaining any unresolved constraints. If the task is complete, mark it complete.

Include only what another session needs.

- Goal, scope and explicit exclusions.
- Verified progress with file paths, branch and revision. Distinguish work in progress, committed, merged and deployed states.
- Checks run and outcomes. Call out failed or skipped checks and why.
- Open decisions, concrete blockers and the next safe step with a success criterion.
- Links to durable decisions, experiments and topic pages instead of copied history.

Remove credentials, personal details, private URLs and raw transcripts. Never carry forward an approval as authority for a new action. Ask the next agent to verify the current request and working state before acting. Check paths and report where the checkpoint is saved. Do not send it externally or run the next task.
