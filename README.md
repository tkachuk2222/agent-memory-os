# Agent Memory OS

**Give a fresh Codex or Claude Code session the product context your team already knows.** One short interview turns your repo into a shared handbook for decisions, shipped features, business rules and unfinished work.

> **Can we tell new drivers to sign up?**
>
> The old README says yes. The current signup test requires a team invite. The roadmap defers public access until abuse prevention is ready. I'd write “Ask your dispatcher for an invite” and verify the production flag before publishing.

That's the kind of answer a new session should be able to give. [Try the fictional courier project](examples/README.md) to see how to test it.

## Get started

Use [Claude Code](https://code.claude.com/docs/en/skills) with the Markdown plugin, or set up project-local skills for [Codex](https://developers.openai.com/codex/skills/) and Claude Code using Python 3.10+. No hosted memory service or separate model key is required.

### Claude Code plugin

Install the plugin from this repository's marketplace in Claude Code.

```text
/plugin marketplace add tkachuk2222/agent-memory-os
/plugin install agent-memory-os@agent-memory-os
```

In your project, open a fresh Claude Code session. The [plugin](plugins/agent-memory-os/README.md) includes seven skills, three commands and three read-only reviewers. It requires no Python or hooks.

| Claude Code command | Example request |
| --- | --- |
| `/agent-memory-os:setup-memory` | Set up both clients. Trace the checkout flow and preview the handbook. |
| `/agent-memory-os:review-project` | Review the pending change in multi mode. I authorize the three plugin reviewers to inspect the relevant public files. |
| `/agent-memory-os:end-session` | Save the checkpoint and give me a prompt for tomorrow. |

Solo is the default. Multi mode can use two independent first reviewers and a third to check the reports against the sources. The plugin does not start Codex. Dual mode needs a separate authorized review from the other client. After approval, Claude writes Markdown under `docs/memory/` and leaves project instructions unchanged. To resume in either client, ask it to read `docs/memory/INDEX.md`. The original `/agent-memory-os:onboard` skill remains available. For automatic startup guidance and the shorter commands below, choose a project-local setup method from the start. [Privacy and data handling](PRIVACY.md).

Choose just one setup method. If you already use the project skills, you can keep using them without the plugin.

### Alternative · Let your agent interview you with npx

From your **own project root**, install the [onboarding skill](skills/memory-init/SKILL.md) with Node.js and npx. Use this on a fresh install. Check for an existing skill of the same name first. The external installer has its own overwrite behavior.

```sh
npx --yes skills add tkachuk2222/agent-memory-os --skill memory-init --agent codex claude-code --copy --yes
```

For one client, keep just `codex` or `claude-code` after `--agent`. Keep `--copy` to avoid linked skill directories.

Open a fresh session in your project. Run **`$memory-init`** in Codex or **`/memory-init`** in Claude Code. Try this prompt after the command.

> Set up shared memory for Codex and Claude Code in dual mode. Trace one real user journey through the code and tests. Ask me only what you can't verify. Show me any contradictions. Don't change product code.

By default the skill sets up only the current client in solo mode. It asks about gaps across [nine topics](skills/memory-init/scripts/os_templates.py), creates the memory pages and six more skills, then checks the result. It can leave facts unknown. Start another session to pick up the new project instructions.

### Alternative · Clone and run a local wizard

Clone alongside your project. Replace `../my-project` with its existing path.

```sh
git clone https://github.com/tkachuk2222/agent-memory-os.git
cd agent-memory-os
python -I memory.py init ../my-project --agent both --mode dual
python -I memory.py check ../my-project --agent both
```

For one agent, use `--agent codex` or `--agent claude` on both commands and leave out `--mode dual`. Use `python3` or `py -3` if needed.

The local wizard asks nine skippable questions, previews changes and waits for confirmation. It counts recognizable file types and reads up to five local Git HEAD movements, excluding messages and authors. **Run the onboarding skill next** to investigate source code and distinguish owner reports from verified behavior.

| Command or flag | What it does |
| --- | --- |
| `install PROJECT` | Install only `memory-init` without npx. Supports `--agent` and preview. |
| `init PROJECT --dry-run` | Preview the paths without writing or starting the interview. |
| `questions` | Print the JSON keys and questions. |
| `init PROJECT --answers FILE` | Supply UTF-8 JSON. For stdin use `--answers - --yes` or `--answers - --dry-run`. |
| `init PROJECT --blank --yes` | Create the structure with unanswered facts marked unknown, without confirmation. |
| `check PROJECT` | Verify instructions, required pages, index links and bundled skill contents. Use an audit to verify claims. |

## Where the memory lives

The project-local Python installer adds a small marked block to [AGENTS.md](https://developers.openai.com/codex/guides/agents-md/) and [CLAUDE.md](https://code.claude.com/docs/en/memory) for the selected clients. Both point to **the same Markdown files**. The standalone plugin leaves those instructions alone. In either workflow, start with shared context, then follow the index to the relevant topics.

```text
docs/memory/
  INDEX.md                  start here
  agents/                   shared context and review workflow
  business/                 vision, customers, pricing, competitors
  product/                  capabilities and roadmap
  architecture/             system boundaries, integrations and tests
  decisions/                choices, rejected options and tradeoffs
  experiments/              hypotheses, results and limitations
  inventory.md              initial discovery hints
  handoff.md                where to resume
```

A fact has one home. Existing reference docs can keep that role. Link to them with the date, scope and supporting evidence. Mark conflicting, outdated or unverified information explicitly. A passing test alone cannot establish what is live in production.

## Seven workflows

| Codex | Claude Code | When to use it |
| --- | --- | --- |
| `$memory-init` | `/memory-init` | Onboard a new project or fill missing evidence. |
| `$memory-remember` | `/memory-remember` | Save a durable fact, decision or exception. |
| `$memory-sync` | `/memory-sync` | Update affected facts alongside a change. |
| `$memory-audit` | `/memory-audit` | Find contradictions and stale claims, read-only. |
| `$memory-handoff` | `/memory-handoff` | Leave the next session a verified checkpoint. |
| `$memory-review` | `/memory-review` | Review a change against evidence independently. |
| `$memory-cross-review` | `/memory-cross-review` | Challenge findings and resolve disagreements. |

**Solo** works with one agent and labels self-review. **Dual** asks two authorized reviewers to assess the same revision independently. **Multi** divides risks among specialists and adds a whole-change review. Set the mode at setup or edit `docs/memory/agents/workflow.md` including the accompanying instructions.

For a dual review, run `memory-review` in each client with the same base, head and requirements. Keep reports separate until both are ready. Give each reviewer the permitted findings from the other, then run `memory-cross-review` to verify disputed claims. Without access to another agent, report the gap. These are instructions for agents. The installer never starts another client or syncs in the background.

## Make it safe to share

- Answers become plain text. Omit secrets, customer records and anything the repository audience shouldn't see. The credential check catches only some patterns. Your agent's normal data handling applies when you use a skill.
- Review the diff, new files and `git status --ignored --short` before committing. Share only approved files through your project's version control. The wizard never commits or pushes.
- A nonempty `AGENTS.override.md` receives the block alongside `AGENTS.md`. An existing `.claude/CLAUDE.md` is used when root `CLAUDE.md` is absent. Check custom imports, nested overrides and instruction limits in a fresh session.
- The Python installer rejects symbolic links and junctions on managed paths, competing skill contents and unrecognized memory indexes. Review conflicts manually. If both clients share a linked instruction file, install for its real owner first and review how the other client imports it.
- Repeating `init` preserves existing pages and saved mode. Keep the index marker and required links. Each file is written separately. Avoid concurrent edits.
- If setup stops partway through writing pages, review the diff and rerun with the same options. The interview asks only about missing pages. Supply `--answers` to restore missing pages from saved answers. On Unix, use a filesystem that supports hard links for exclusive file creation.
- Updating the plugin does not update project skills. The Python installer stops on conflicting skill contents or unrecognized memory layouts. Compare versions and merge customizations deliberately. To uninstall the project skills, remove only the added instruction blocks and files identified in your setup diff. Keep your memory pages or archive them separately.

## Development

```sh
python -I -B -m unittest discover -s tests -v
```

[MIT](LICENSE). Adapted from the Codex and Claude Code workflow used to build [SDR Autopilot](https://sdrautopilot.com/).
