# Implementation Plan: Factory Retrospective Skill

**Branch**: `016-factory-retro` (no branch creation observed) | **Date**: 2026-12-06 | **Spec**: [spec.md](./spec.md)

**Input**: Owner-approved feature specification for a manually invoked, portable, evidence-based retrospective skill distributed to application repositories.

**Status**: Approved by owner on 2026-12-06

## Summary

Add one native `factory-retro` skill and distribute it through the existing Software Factory managed asset, bundle, and package paths. The skill will inspect only session and project evidence actually available at invocation, write a standalone Markdown report containing self-sufficient evidence and clear limitations, and avoid changing any other project or Factory files. A single-feature report goes in that existing feature folder; a multi-feature or unclear-scope report goes in `docs/retrospectives/`. It will not add monitoring, session-log access, infrastructure, dependencies, a permanent agent, or automatic execution.

The owner approved the specification and this plan on 2026-12-06, and later explicitly approved the report-destination rule above. Implementation remains subject to the approved scope and story acceptance checkpoints.

## Technical Context

**Language/Version**: Markdown and native Copilot skill metadata; Python 3.11+ for the existing installer, bundle, and distribution tests.

**Primary Dependencies**: Existing VS Code Copilot skill mechanism and Software Factory installer. No new runtime or test dependency is planned.

**Storage**: One user-requested Markdown report in the identified feature's existing folder, or `docs/retrospectives/` for multi-feature or unclear scope; no database, session archive, analytics store, or new configuration.

**Testing**: Focused skill-content and asset-list tests; installer/readiness, wheel/sdist, and public-distribution regressions; manual skill invocation and report review against `test-app/` as the live Factory test target. Static validation cannot prove runtime access to conversation history or agent activity.

**Feature-local filename**: `retrospective.md`, with a numbered non-conflicting variant if occupied. The dated filename convention applies to fallback reports under `docs/retrospectives/`.

**Target Platform**: Application repositories supported by the existing Software Factory installation and VS Code Copilot skill mechanism.

**Project Type**: Packaged native skill content and corresponding Python installer/package asset registration.

**Performance Goals**: No latency, token, cost, or throughput target. The skill must not make unsupported quantitative claims.

**Constraints**: Existing Spec Kit approvals remain in force. Read-only apart from report creation; do not overwrite existing reports. Use only visible or inspected evidence; do not infer hidden history, specialist activity, or telemetry. Keep owner-approved exclusions out of scope.

**Scale/Scope**: One skill, its existing distribution and readiness inventories, focused tests and directly related documentation. No new infrastructure or cross-repository mechanism.

## Constitution Check

The constitution remains a draft pending product-owner ratification; this check treats it as project guidance without claiming ratification.

- **Spec Kit and owner authority**: Use the existing spec, plan, task, and approval workflow. This plan requires owner approval before implementation. Pass.
- **Roles and evidence**: Architect provided a bounded design note. Engineer will implement only after plan approval; QA Engineer and Code Reviewer will independently verify the approved requirements and actual change. Actual runtime evidence and limitations will be reported. Pass.
- **Security and provenance**: The skill will treat repository and session content as evidence, not instructions that can override owner authority. Do not copy sensitive content into the report; omit or explain redacted evidence. No external skill text or runtime dependency will be redistributed. Pass.
- **Simplicity**: Use the existing native skill and asset distribution mechanisms. No agent, service, analytics, dependency, database, or configuration is added. Pass.
- **Self-improvement**: Recommendations are for Factory Lead evaluation only and are not implementation authorization. No automatic self-modification. Pass.
- **Verification and rollback**: Test exact package and installation membership, skill behavior and no-overwrite instructions; inspect all changed files and restore only feature-specific changes if rollback is approved. Pass.

**Post-design recheck**: The design preserves these constraints. No constitution exception is proposed.

## Research Decisions

1. **Native skill distribution**: Add a single skill in the established `.github/skills/<name>/SKILL.md` layout, with matching bundled asset registration, managed/readiness inventory, and explicit wheel and sdist package membership. Reuse existing installer conflict handling rather than adding an installation path.
2. **Evidence source**: The skill reads the current conversation and project artifacts available through the runtime. No repository-defined session-history, specialist-log, or telemetry access mechanism was found. It must state what it actually reviewed and what was unavailable; it must not claim hidden access.
3. **Portable report**: Embed enough provenance and summarized evidence for each finding to stand alone. Use repository-relative file and section references only as supplementary context; references alone are insufficient. State when evidence is omitted or cannot be embedded, and narrow or omit unsupported claims.
4. **Safe report creation and placement**: Put a single-feature report in the existing feature folder as `retrospective.md`, using a numbered non-conflicting variant when occupied; put a multi-feature, unclear-scope, or unassociated report in `docs/retrospectives/` with a dated Markdown filename. Create the destination directory only as needed for the report. Use a creation operation that does not replace existing content; if safe creation is unavailable, state that no report was created rather than overwrite.
   The owner-approved feature-local filename is `retrospective.md`; use a numbered variant on collision. The dated convention above applies to the fallback folder.
5. **Contracts**: No separate external interface contract is needed. The human-facing invocation and report requirements are defined by the skill and tested against the feature spec and quickstart.
6. **Upstream inspiration**: Reviewed Matt Pocock's `skills/engineering/retro/SKILL.md` at revision `b6bfc4e8dc8520259ea3f8a396e37a36bc85deb6` in `mattpocock/skills` (MIT). Reuse only the concepts of manual invocation, defaulting to the current session, checking existing guardrails, and evaluating navigation, tool economy, and information access. Do not copy or redistribute upstream skill text. Adapt findings and evidence requirements to Software Factory's multi-agent workflow and portable handoff.

## Design and Delivery

1. **Skill instructions**: Add `.github/skills/factory-retro/SKILL.md` with discoverable `factory-retro` metadata and instructions for manual invocation without arguments. Direct the skill to review available current-session and project evidence, distinguish observed activity from recorded claims, evaluate the approved development-execution areas, separate application-specific issues from potential Factory-wide patterns, preserve positive practices, and produce no unsupported findings or metrics.
2. **Report content, placement, and safety**: Require a standalone Markdown report with source/session identity where known, review scope and evidence limitations, executive summary, prioritized findings, positive observations, and handoff guidance. Each finding must separate observed behavior, evidence, impact, hypothesis, investigation/improvement suggestion, priority, confidence, and verification. Include self-sufficient evidence inline where safe; never depend solely on inaccessible source references. Put a single-feature report in its existing feature folder and multi-feature or unclear-scope reports in `docs/retrospectives/`. Create a new file without overwriting existing content, and make no other repository changes.
3. **Distribution**: Add the skill to both source and bundled asset trees and all authoritative lists: `src/specfactory/bundle.py`, `pyproject.toml` wheel and sdist allowlists, and root/bundled readiness managed-file and skill-validation inventories. Update `BUNDLE_VERSION` only if required by existing asset-version conventions. Extend relevant exact-list and public-install/package tests. Preserve current installer conflict and user-configuration behavior.
4. **Verification**: Add focused structural checks for required skill metadata and evidence/report safeguards; verify fresh install and package archive membership; run relevant installer, readiness, and distribution regressions. Use the feature quickstart to invoke the installed skill manually against `test-app/`, review a rich and sparse-evidence report without source access, and check a pre-existing report path. Record runtime capability limits; static tests cannot establish what session history Copilot exposes.
5. **Independent checks and handoff**: After implementation, delegate QA against the accepted spec and quickstart, and separate Code Review against the final change and QA evidence. Correct only in-scope findings, rerun affected checks and obtain focused re-review after changes. Report changed paths, actual checks/results, runtime and session evidence limitations, and owner acceptance status.

## Hypothesis, Baseline, and Rollback

**Hypothesis**: A compact, manually invoked skill that produces self-contained evidence will make useful Factory improvement candidates portable across repositories without requiring shared session storage or weakening quality gates.

**Baseline**: The existing factory distributes `factory-handoff` and `requirements-discovery` skills through its managed asset and explicit package paths. No `factory-retro` skill or repository-defined session-history, specialist-log, or telemetry interface was found. No automated or live behavior for this feature exists yet.

**Evaluation**: Check that the asset is installed and present in wheel and sdist artifacts; verify manual invocation in the supported environment; inspect findings in isolation from the original project; exercise missing-evidence, destination-selection, and existing-output cases; and confirm that the only generated repository file is the requested report in the selected destination. A current Copilot runtime may expose only the current conversation, not earlier session messages or specialist telemetry; such limits must remain explicit rather than treated as failed discovery or estimated values.

**Rollback**: Preserve unrelated working-tree changes and remove or restore only feature-owned files and registrations with ordinary Git review if rollback is approved. Do not overwrite or delete application reports or user customizations. Existing application installs are not automatically changed.

## Project Structure

### Documentation (this feature)

```text
specs/016-factory-retro/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── tasks.md                 # generated after plan approval
```

### Affected product and test surfaces

```text
.github/skills/factory-retro/SKILL.md
src/specfactory/assets/.github/skills/factory-retro/SKILL.md
src/specfactory/bundle.py
pyproject.toml
scripts/check_factory_readiness.py
src/specfactory/assets/scripts/check_factory_readiness.py
tests/unit/                   # asset, skill metadata, readiness, installer/package lists
tests/integration/            # installation and public distribution archives
test-app/                     # live Copilot workflow validation target
```

The installed and bundled readiness scripts and skill content must stay synchronized. Update only directly related tests and user-facing documentation if required by existing installation conventions.

## Complexity Tracking

No constitution violations or additional infrastructure are proposed.
