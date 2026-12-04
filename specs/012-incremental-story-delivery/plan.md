# Implementation Plan: Incremental Story Delivery and Acceptance

**Branch**: `main` (current checkout; no branch created) | **Date**: 2026-12-04 | **Spec**: [spec.md](spec.md)

**Status**: Approved by owner on 2026-12-04; implementation is authorized within this plan.

**Input**: Owner-approved Feature 012 specification and scope amendment.

## Summary

Extend the existing Factory Lead-led Spec Kit workflow so an approved feature is prepared and delivered one user story at a time, with story-specific acceptance guides, bounded specialist handoffs, independent story QA and review, issue classification and initial project-level recording, and a clear owner checkpoint. Preserve current Spec Kit artifacts and specialist boundaries. Implement primarily through the existing agent profiles and their packaged copies; add no controller, database, new workflow engine, or general issue-management system.

## Technical Context

**Language/Version**: Markdown agent and skill instructions; Python 3.11+ for the existing installer, package, and test tooling.

**Primary Dependencies**: Existing Spec Kit workflow and VS Code Copilot Chat specialist delegation. No new runtime or third-party dependency is planned.

**Storage**: Ordinary Markdown feature artifacts and, in affected project repositories, an existing suitable project-level issue registry or `docs/known-issues.md`. No database or feature-local known-issues registry.

**Testing**: Existing Python `unittest` profile, installer, refresh, readiness, and distribution tests; disposable single- and multi-repository workflow fixtures; and an actual native Factory Lead-to-Engineer delegation in an authorized interactive Copilot session. Per the owner's 2026-12-04 direction, the in-repository F015 test app is the bounded-handoff target for F012 US2; this does not replace the other disposable-project checks.

**Target Platform**: Existing Spec Kit projects and supported repositories/workspaces using VS Code Copilot Chat.

**Project Type**: Packaged agent instructions and skills with a Python installer and refresh CLI.

**Performance Goals**: No quantitative performance target was requested.

**Constraints**: Preserve existing Spec Kit, Requirements Discovery, Bug Fixing, permissions, model preferences, and no-story feature behavior. Keep the existing source and packaged managed profiles aligned. Do not change real customer applications, add arbitrary size limits, or perform out-of-scope issue management. Live specialist discovery and dispatch are not established by static repository evidence and must be verified in the authorized runtime; mocks are not a substitute.

**Scale/Scope**: Five approved user stories and feature-level final integration. No quantitative workload or capacity targets were requested. The known-issues portion records initial Open entries only.

## Constitution Check

*Gate: evaluated against the current draft constitution as planning guidance.*

- **Spec Kit remains authoritative**: Pass. The existing specification, plan, task list, and feature quickstart remain authoritative; story artifacts add bounded evidence without duplicating the feature task list.
- **Owner authority**: Pass. The specification and this plan are approved; implementation is authorized within scope. Material scope expansion remains gated, each story pauses for owner acceptance by default, and automatic continuation requires explicit selection.
- **Roles and permissions**: Pass. Engineer implements the selected story, QA verifies independently, and Code Reviewer reviews the actual change. Existing role tools and permission boundaries remain unchanged.
- **Evidence-based quality**: Pass with a runtime verification gate. Focused automated and disposable-project checks are planned. At least one actual native delegation must be observed; profile declarations, mocks, or role-play cannot satisfy that requirement.
- **Safety and provenance**: Pass. Findings preserve origin confidence and supporting evidence. Serious risks are reported; unrelated work and configuration are preserved. Missing live capabilities or evidence are reported as blockers or limitations.
- **Simplicity**: Pass. Reuse agent profiles, existing handoff guidance, ordinary Markdown, and current packaging/test paths. No controller, additional approval framework, database, generic artifact manager, or new specialist is proposed.
- **Known-issue scope**: Pass. Reuse a suitable project-level register or write the initial record to the affected repository's `docs/known-issues.md`. Do not add a registry to the feature directory or implement Feature 013 capabilities.
- **Constitution exceptions**: None identified.

## Project Structure

### Documentation (this feature)

```text
specs/012-incremental-story-delivery/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── checklists/
│   └── requirements.md
└── stories/
    ├── us-001/quickstart.md
    ├── us-002/quickstart.md
    ├── us-003/quickstart.md
    ├── us-004/quickstart.md
    └── us-005/quickstart.md
```

### Product and verification surfaces

```text
.github/agents/
├── factory-lead.agent.md
├── engineer.agent.md
├── qa-engineer.agent.md
└── code-reviewer.agent.md
.github/skills/factory-handoff/SKILL.md   # Change only if shared handoff guidance needs a common rule
src/specfactory/assets/.github/           # Packaged mirrors of changed managed profiles/skills
tests/unit/                               # Focused profile, installer, refresh, readiness, package tests
tests/integration/                        # Install, refresh, and public-distribution regressions
```

No public API or external service contract is introduced; a `contracts/` directory is not needed. Installer, refresh, readiness, and packaging code should not need changes for content-only profile updates because the existing assets are already managed and packaged. Revisit that assumption only if implementation discovers a concrete inventory change is required.

**Structure Decision**: Keep behavior in the existing Factory Lead and specialist instructions and reuse `factory-handoff` where shared guidance is warranted. Mirror every changed managed file under `src/specfactory/assets/`. Do not change upstream Spec Kit commands, Requirements Discovery, Bug Fixing, installer logic, model preferences, or managed-file inventories without evidence that an approved requirement cannot otherwise be met.

## Design and Execution Sequence

1. **Prepare story acceptance guides before implementation.** Use the approved user stories and criteria to create `stories/us-NNN/quickstart.md` for US-001 through US-005. Include prerequisites, data/configuration, steps, expected results, edge checks, later-story exclusions, and genuine dependencies. Retain the root `quickstart.md` for whole-feature integration. US-005's project-registry checks are independently testable; its final integration checks are a later, dependent verification stage after applicable stories finish. Keep US-005 intact and report these stages separately.
2. **Update the existing coordination instructions.** Teach Factory Lead to select only the current story after the prior checkpoint, make a bounded Engineer handoff, assess scope and risks, distinguish justified size from material deviation, and pause for owner authorization on material expansion. Describe run-local progression selection, default owner review, concise milestone updates, and final integration without creating persistent settings or a controller.
3. **Define specialist boundaries and evidence.** Give Engineer the selected story and its approved criteria, tasks, guide, plan, constraints, and completion evidence. Have QA and Code Reviewer independently inspect the current story and classify the five finding types. Preserve QA read-only behavior and reviewer independence. Correct introduced regressions and repeat affected checks/review; reassess after approximately two substantial corrections involving the same underlying design problem.
4. **Record applicable findings without expanding issue management.** Factory Lead records relevant deferred or unrelated findings in a suitable existing project-level registry or the affected repository's `docs/known-issues.md`. Each new record has the required stable ID, description, severity, affected area, evidence, origin confidence, originating story, initial `Open` status, and affected repository where relevant. Story artifacts refer to the ID only. Do not implement issue discovery, deduplication, lifecycle transitions, resolution, Bug Fixing ID integration, resolved history, or reporting.
5. **Add concise checkpoints and the feature integration guide.** Record completed or blocked story outcomes in `stories/us-NNN/summary.md` when produced. Keep owner review as default; automatic continuation is per-run and only after explicit owner selection and a successful, non-blocked checkpoint. At feature completion, run the root guide and applicable cross-story checks without broadening the repair scope.
6. **Keep source and packaged profiles consistent.** Apply only necessary edits to existing source profiles and any justified shared handoff guidance, then mirror changed managed files under `src/specfactory/assets/.github/`. Do not add a new skill or modify distribution inventories unless the final change actually requires it.
7. **Verify locally and in disposable repositories.** Add/update focused structural and packaged-content tests. Run existing unit and relevant install/refresh/distribution regressions. Exercise scope classification, known-issue records, both progression modes, dependency/legacy-feature handling, and final integration in disposable single- and multi-repository fixtures.
8. **Run the required native delegation test.** In an authorized, authenticated VS Code Copilot Chat session opened at a disposable workspace root with Spec Kit Copilot integration, confirm actual specialist availability and observe a real Factory Lead-to-Engineer handoff for the first of multiple stories, its bounded assignment, returned result, and resulting diff. If discovery, permissions, model availability, dispatch, or evidence is insufficient, report the blocker; do not substitute mocks, role-play, a picker entry, another runtime, or a headless runner.

## Owner Decisions and Boundaries

- The owner approved the specification, its known-issues amendment, and this implementation plan on 2026-12-04.
- Review each story by default. Automatic continuation is allowed only after explicit selection for the current feature run.
- A recorded issue starts with `Open`; ongoing lifecycle management and integration with other workflows are excluded. Feature 013 remains roadmap-only.
- If execution requires a material story split/order change, a new architectural decision, or unrelated work, stop and request owner direction rather than silently changing the approved scope.
- No commits, pushes, tags, releases, publication, real customer application changes, or external operations are authorized by this plan.

## Verification Gates

1. Focused tests confirm source/packaged instruction parity, required boundary language, and no regressions in existing profile and distribution behavior.
2. The owner-directed in-repository F015 app exercises F012 US2's bounded current-story handoff and later-story exclusion. Other disposable-project checks demonstrate pre-implementation story guides, finding classification, initial issue records and ID-only story references, checkpoint modes, and backward compatibility.
3. The actual native delegation scenario is observed and reported independently of automated tests. If it cannot be performed, the feature cannot be reported fully verified.
4. QA and Code Reviewer assess the actual implementation against this approved plan and the relevant story guides; any post-review change receives affected re-verification and re-review.
5. Root-level feature integration is run only after applicable stories are complete; the owner retains final acceptance.

## Complexity Tracking

No constitution violations are proposed; no complexity exception is required.
