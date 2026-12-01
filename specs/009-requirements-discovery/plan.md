# Implementation Plan: Requirements Discovery and Scope Control

**Branch**: `main` (actual Git branch; Spec Kit resolves the feature as `009-requirements-discovery`) | **Date**: 2026-12-01 | **Spec**: [spec.md](./spec.md)

**Status**: Approved by owner on 2026-12-01

## Summary

Introduce one native, reusable Requirements Discovery skill and connect it to Factory Lead and specialist handoffs. Adapt the upstream dependency-aware interview to short, material-decision-focused rounds. Preserve confirmed scope and owner exclusions in the existing Spec Kit workflow, with no new controller or parallel tracker. Distribute the skill and required attribution through the existing managed asset and package paths.

The owner approved the specification and this plan on 2026-12-01.

## Technical Context

**Language/Version**: Markdown and native Copilot customization files; Python 3.11+ for the existing installer and tests.

**Primary Dependencies**: Existing Spec Kit and Copilot integration; existing Python standard-library tests and offline build tooling. No new runtime dependency.

**Storage**: Existing conversation and Spec Kit artifacts; no new database, schema, controller record, or scope file.

**Testing**: Focused `unittest` cases, existing installer/readiness/package and distribution regressions, and scenario-based behavioral checks; actual Copilot interaction must be reported separately from static and simulated evidence.

**Target Platform**: Supported Spec Factory installations in VS Code Copilot projects, including fresh single-project and workspace installation.

**Project Type**: Native skill and agent guidance, distributed by the existing Python installer.

**Performance Goals**: No new service or throughput target; keep interviews short and proportional.

**Constraints**: Existing specification and plan approval gates remain; preserve local configuration and installer conflict behavior; no new automatic upgrade, agent, model routing, story-by-story delivery, external publication, or central enforcement.

**Scale/Scope**: One skill, its existing lead/handoff integration, distribution wiring, related documentation, and focused regression coverage.

## Constitution Check

The current constitution is a draft and has not been ratified; it is assessed as project guidance without claiming ratification.

- **Spec Kit and owner authority**: Use the existing spec, plan, tasks and approvals; scope confirmation does not authorize implementation. Pass.
- **Roles and evidence**: Delegate implementation to Engineer; QA and Code Reviewer inspect the actual change and approved requirements. Report real outcomes and distinguish live behavior from static checks. Pass.
- **Security and provenance**: Preserve the upstream copyright and complete MIT permission notice with the adapted skill, record the pinned source and modifications, and use only project-local operations unless separately authorized. Pass.
- **Simplicity**: Use a native skill and current packaging/installer paths; no infrastructure, new configuration, specialist, or parallel tracker. Pass.
- **Self-improvement**: The hypothesis, baseline, repeatable scenarios, and rollback approach are recorded below and in [quickstart.md](./quickstart.md). Pass.

**Post-design recheck**: The design and contracts below retain these boundaries. No constitution exception is proposed.

## Project Structure

### Documentation (this feature)

```text
specs/009-requirements-discovery/
  spec.md
  plan.md
  research.md
  data-model.md
  contracts/discovery.md
  quickstart.md
  tasks.md                 # generated only after plan approval
```

### Affected product surfaces

```text
.github/skills/requirements-discovery/SKILL.md
.github/agents/factory-lead.agent.md
.github/skills/factory-handoff/SKILL.md
src/specfactory/assets/.github/        # matching distributed copies
scripts/check_factory_readiness.py    # managed-file inventory
src/specfactory/bundle.py
pyproject.toml                        # wheel and sdist allowlists
tests/unit/ and tests/integration/    # targeted and existing regressions
README.md                             # concise user-facing guidance
```

Keep the installed and bundled readiness script synchronized. Update other directly affected fixtures and documentation only where necessary. Carry confirmed scope and exclusions through existing Factory Lead and handoff guidance; modify specialist profiles only if the existing handoff contract proves insufficient.

## Design and Delivery

1. **Skill and source provenance**: Add a discoverable, explicitly invocable skill using the existing native skill layout. Record the upstream repository, pinned revision, license and adaptations. Place the full upstream MIT copyright and permission notice in the distributed skill itself, avoiding an extra installed asset. Use decision-dependent rounds, normally 2–4 related questions, with options, recommendations and trade-offs, and stop once material decisions are resolved.
2. **Scope and workflow**: Direct Factory Lead to assess discovery proportionately, use it when useful, obtain owner confirmation of the requested summary before specification generation, and carry confirmed requests, accepted recommendations, safeguards, exclusions, deferrals and unresolved decisions to the normal Spec Kit workflow and handoffs. Do not equate scope confirmation with specification, plan or implementation approval. Avoid repeating approvals for ordinary implementation details. Later optional additions require owner acceptance.
3. **Distribution**: Add the skill to the existing managed-file inventory, source/bundle asset list, wheel and sdist allowlists, and affected exact-membership fixtures. Ensure fresh single-project and workspace installs carry the skill and MIT notice, with fingerprints and existing dry-run and collision behavior. Preserve existing installs and configuration; do not introduce a migration or automatic upgrade.
4. **Verification and review**: Add focused structural and distribution tests and run relevant existing regressions. Use the four concrete scenarios in [quickstart.md](./quickstart.md), recording observable evidence and its limits. QA verifies against the approved spec and final change; Code Reviewer independently reviews it. Address findings, then obtain focused re-review if reviewed code changes.
5. **Handoff**: Report paths, commands, actual outcomes, any skipped or unavailable checks and review limitations; request final acceptance. Release and publication require separate owner approval.

## Hypothesis, Baseline, and Rollback

**Hypothesis**: A focused interview and explicit scope classification reduce unapproved feature additions without imposing an extensive interview on clear small changes.

**Baseline**: The current Factory Lead profile requires specification and plan approval but does not provide a Requirements Discovery skill or a scope-confirmation handoff. Current tests validate installer and bundle structure, not the four new interview scenarios.

**Evaluation**: Repeat the four specified requests, confirm scope and approval ordering, and inspect installation and packaged artifacts as described in [quickstart.md](./quickstart.md). Prompt text and simulated transcripts alone cannot establish that a real agent follows the instructions.

**Rollback**: Before rollout, preserve any existing local customizations and use ordinary Git inspection to identify this feature's changes. If the owner chooses to revert, revert only the approved feature changes and restore any affected managed assets and inventories consistently; do not overwrite existing project files or use destructive Git commands without approval. Existing installations are not automatically modified.

## Complexity Tracking

No constitution violations or additional infrastructure are proposed.
