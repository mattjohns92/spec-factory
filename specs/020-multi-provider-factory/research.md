# Research: Multi-Provider Software Factory

**Date**: 2026-12-09

**Feature**: [spec.md](spec.md)

## Decision 1: Share policy through native project instructions

**Decision**: Maintain provider-independent Factory policies and workflows in one canonical source, then render managed provider-native instruction files: `.github/instructions/` for the supported VS Code Copilot Chat path and `.claude/rules/` for Claude Code. Keep role definitions native to each provider and keep them focused on role-specific responsibilities and tool declarations.

**Rationale**:

- VS Code documents that Copilot custom agents receive repository custom instructions in the Copilot Chat harness. Claude Code documents that non-path-scoped project rules load at startup and are inherited by ordinary custom subagents.
- Provider-native instruction files avoid modifying or replacing project-root `AGENTS.md`, `CLAUDE.md`, or user settings.
- Native agent frontmatter and delegation declarations differ between providers, so a single provider-neutral agent definition is not appropriate.
- Plain Markdown links to a separate policy file are not a reliable inclusion mechanism in the VS Code Copilot harness.
- Keep a stable source-to-generated parity check so the packaged native rules do not become independent policy copies.

**Alternatives considered**:

- One root `AGENTS.md`: both runtimes document support, but existing project files and Claude's `CLAUDE.md` precedence make this a conflict-prone install location.
- Markdown links from provider instructions to a policy document: contents are not guaranteed to be included by Copilot.
- Independently author full policy text in every agent profile: rejected because it creates multiple policy sources.
- One universal agent file: rejected because native frontmatter, permissions, and delegation are provider-specific.

**Sources**:

- [Claude Code memory and project rules](https://code.claude.com/docs/en/memory)
- [Claude Code subagents, startup context](https://code.claude.com/docs/en/sub-agents)
- [VS Code custom agents](https://code.visualstudio.com/docs/copilot/customization/custom-agents)
- [VS Code custom instruction reference](https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference)
- [VS Code custom-agent file reference](https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference)

**Limitations**:

- The Copilot instruction-inheritance evidence applies to VS Code Copilot Chat. The documented SDK-conversion path does not necessarily forward `include-custom-instructions`; it is not included in the supported runtime target.
- Claude subagents with `omitClaudeMd: true` do not inherit the full project instruction hierarchy. Factory adapters must not omit project instructions.
- Instructions guide model behavior; file presence alone does not prove runtime compliance. Live role and delegation checks remain necessary.

## Decision 2: Use Spec Kit's sequential provider switch

**Decision**: Keep one Spec Kit integration installed/selected at a time. The owner may use `specify integration switch <key>` to change providers between accepted features. Do not force-install both integrations and do not make Factory agents or installation commands switch Spec Kit.

**Rationale**:

- The repository pins Specify CLI 1.0.6. Source inspection confirms the native `integration install`, `use`, `switch`, and `status` commands and multi-install safety checks exist at that version.
- Claude is marked multi-install safe; Copilot is not. Spec Kit requires `--force` to co-install a combination containing Copilot.
- The owner chose sequential switching without forced co-installation. Spec Kit owns its integration files and provider transition.
- **Owner clarification (2026-12-11)**: provider changes are for the boundary between accepted features; same-feature continuation across providers is not required or claimed.

**Alternatives considered**:

- Force-install both Spec Kit integrations and toggle the default with `integration use`: excluded by the owner-approved scope.
- Implement a Factory-specific Spec Kit switcher: unnecessary duplication of upstream functionality and contrary to the approved boundary.

**Sources**:

- [Spec Kit v1.0.6 integration commands](https://github.com/github/spec-kit/tree/v1.0.6/src/specify_cli/integrations)
- [Spec Kit v1.0.6 integration safety defaults](https://github.com/github/spec-kit/blob/v1.0.6/src/specify_cli/integrations/base.py#L115-L138)
- [Claude integration safety declaration](https://github.com/github/spec-kit/blob/v1.0.6/src/specify_cli/integrations/claude/__init__.py#L42-L54)
- [Copilot integration implementation](https://github.com/github/spec-kit/blob/v1.0.6/src/specify_cli/integrations/copilot/__init__.py)
- [Spec Kit integration CLI guide](https://github.com/github/spec-kit/blob/main/docs/integrations/cli.md)

**Observed behavior and limitation**:

At v1.0.6, switching to a not-installed integration tears down the outgoing integration, preserves detected customized files, and refreshes shared integration files according to recorded fingerprints. The command does not provide an interactive confirmation prompt. Static source inspection and the earlier disposable US-003 round trip observed the native behavior. That earlier same-feature test is historical evidence only; current Factory QA does not invoke switching and verifies the owner-operated feature-boundary guidance instead.

## Decision 3: Preserve cumulative installed-provider state without a parallel tracker

**Decision**: Keep the existing installation-manifest path/fingerprint model. Extend the allowed managed paths and retain existing records when adding provider assets. Derive installed-provider state from complete, validated provider-specific asset groups; do not record only the most recent requested mode.

**Rationale**:

- The existing manifest already tracks managed paths and fingerprints and the installer already has ownership/conflict safeguards.
- Deriving the provider set from validated paths preserves legacy Copilot installations and avoids a new tracking file or schema field.
- Unknown manifest versions, unrecognized paths, and customized destinations remain conflicts rather than being silently adopted.
- Existing refresh semantics are additive and do not delete assets that are no longer selected.

**Alternatives considered**:

- Add a separate provider-state file: rejected as duplicate state.
- Replace the existing manifest format immediately: unnecessary unless tests show the current file set cannot express cumulative provider assets.
- Delete assets not in the latest requested mode: rejected by owner decision.

**Repository evidence**:

- [Installer source](../../scripts/install_factory.py)
- [Readiness and managed-file inventory](../../scripts/check_factory_readiness.py)
- [Refresh implementation](../../src/specfactory/refresh.py)
- [Package and sdist allowlists](../../pyproject.toml)
- [Feature 010 managed-file design](../010-managed-file-refresh/plan.md)

## Decision 4: Keep existing workspace installation behavior

**Decision**: Apply new provider modes to standard application Git repositories. Preserve the existing Gitless workspace install behavior as Copilot-only; adding Claude/Both workspace modes is deferred by the owner.

**Rationale**: This follows the confirmed application-repository scope and avoids expanding a separate workspace installation path. Existing workspace regression coverage remains required.

## Verification state

- Claude Code, VS Code Copilot, and Spec Kit documentation/source were researched.
- Spec Kit v1.0.6 integration behavior was inspected statically.
- No live Claude Code session, live Copilot workflow, or Spec Kit integration switch was executed during research.
- Runtime versions and live-provider availability must be recorded only when observed during verification.
