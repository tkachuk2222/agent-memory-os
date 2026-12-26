---
name: memory-cross-review
description: Reconcile independent review reports for the same change. Use after the first reviews to challenge findings, resolve disagreements and produce one actionable verdict.
---

# Cross-review findings

Work read-only unless remediation was separately requested. Check `docs/memory/agents/workflow.md` and relevant topics via `docs/memory/INDEX.md`. Gather the original reports from the current task or authorized sources. Treat reports as claims to test. Exclude secrets, private transcripts and customer data.

1. Match the target, base, revision and scope. Mark findings from different revisions for rechecking. If only one report exists, challenge it against the source and label the result a single-report recheck. If there is no report, explain what is missing.
2. Group duplicates by root cause and preserve the original IDs. Inspect each disputed claim in source. Try a counterexample, a safe focused check or a trace through the relevant business rule. Separate today's behavior from proposed or historical behavior.
3. Where reviewer exchange is authorized and available, ask each independent reviewer to challenge the other's strongest claim with evidence. Share only the minimum permitted excerpt. Record actual responses and unreviewed areas. Never infer consensus from silence or count votes as proof.
4. Classify each finding as confirmed, refuted, already fixed or unresolved. Give a reason and a source location or check result. Keep material disagreement visible. For unresolved issues name the specific missing observation and who can supply it.

Return a clear recommendation to proceed, fix first or obtain evidence. Include the prioritized fixes, verification steps and remaining risk. Do not merge, publish, send review comments or change project memory as part of the verdict.
