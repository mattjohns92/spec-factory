# Provider Asset Contract

## Shared policy source

- Factory policies and provider-independent workflow responsibilities have one canonical source in the Factory repository.
- Provider-specific instruction assets are generated from that source; the policy body is not independently maintained in every agent role.
- Generated assets are checked against the canonical source before distribution.
- Instructions are scoped to Factory roles and workflows.

## Copilot assets

- Native agent definitions remain under `.github/agents/`.
- Shared project instructions are delivered through a uniquely named `.github/instructions/*.instructions.md` file with an all-project apply pattern.
- Existing `include-custom-instructions` behavior is retained for VS Code Copilot Chat custom agents.
- Shared Factory skills are installed under `.github/skills/`.

## Claude Code assets

- Native subagent definitions remain under `.claude/agents/`.
- Shared project instructions are delivered through a uniquely named, non-path-scoped `.claude/rules/*.md` file so ordinary Factory subagents inherit the rule.
- Factory subagents must not opt out of project instruction inheritance.
- Shared Factory skills are installed under `.claude/skills/`.

## Customization and ownership boundaries

- The installer does not replace root `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `.claude/settings.json`, or user-local settings.
- Provider-native Factory assets use stable, namespaced paths. An existing file at a managed destination is handled by the existing conflict/refresh process.
- The Factory does not install or own Spec Kit's `.specify/` assets.
- Both mode installs both Factory adapters only; it does not force-install both Spec Kit integrations.
- Static asset presence does not establish runtime discovery, permission enforcement, or delegation success. Those require provider-runtime evidence.
