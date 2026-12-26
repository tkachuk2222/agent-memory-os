# Privacy in Agent Memory OS

Agent Memory OS is a set of instructions and a local Python installer. It includes no hosted backend, analytics, tracking, remote MCP server, automatic execution hooks or account sign-in. The publisher receives no project data from the installer.

The Claude Code plugin under `plugins/agent-memory-os` contains Markdown instructions and no installer. On request, Claude can create or update memory under `docs/memory/`. The Python installer is distributed separately for project-local setup and can also add project instructions.

## What the installer reads and writes

When you ask to initialize a project, the installer checks project instructions, existing memory, skill files, recognized filenames and local Git HEAD history. It records file counts, up to five abbreviated commit IDs with dates, and any answers you choose to provide. It can write Markdown, project instructions and skills under the project root. Preview and check modes leave the target project unchanged.

## What the assistant can see

The skills ask your assistant to review relevant repository files, history, tests and your answers, and to edit project memory when authorized. Your assistant can process content using its provider's services according to your plan and settings. Review modes can involve other agents only when separately authorized. The plugin itself has no network client. Installation and updates use your chosen distribution service.

## Your choices

Omit private customer data and credentials. Inspect proposed changes and review what you share through version control. Files stay until you edit or remove them. Removing a local file does not erase copies already shared, committed or processed by an assistant.

For questions, use the [project issue tracker](https://github.com/tkachuk2222/agent-memory-os/issues). Do not post private information.
