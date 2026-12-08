# Implementation Plan: Autonomous Scope Control & Issue Triage

**Branch**: Current checkout; no branch created | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Status**: Revised plan approved by owner on 2026-12-08; implementation proceeds subject to story checkpoints

**Input**: Owner-approved revised Feature 019 specification, approved on 2026-12-08.

## Summary

Integrate a defined, evidence-based scope decision procedure into the existing Factory Lead and specialist workflows. Factory Lead distinguishes required acceptance fixes, direct implementation or verification blockers, unrelated work to defer, and material risks or scope changes. Routine in-scope corrections and necessary localized blockers proceed without an additional owner gate; consequential, destructive, materially ambiguous, and materially out-of-scope work retains the existing owner gate. Apply the same procedure across feature development, story implementation, bug fixing, QA remediation, and Code Review.

## Technical Context

**Language/Version**: Markdown agent and skill instructions; Python 3.11+ for existing profile and package tests.

**Primary Dependencies**: Existing Spec Kit feature and bug workflows, VS Code Copilot specialist profiles, and the shared `factory-handoff` guidance. No new runtime or third-party dependency.

**Storage**: Existing Markdown instructions and tests; existing project-level issue mechanism for applicable findings. No new database or issue store.

**Testing**: `unittest` profile and package-parity tests, specialist-profile validation, `git diff --check`, and representative scope-triage workflow scenarios where the runtime permits.

**Target Platform**: Spec Factory repository and supported projects using the existing Spec Kit and Copilot workflows.

**Project Type**: Packaged agent instructions and Python test/installation tooling.

**Performance Goals**: No quantitative performance target was requested.

**Constraints**: Preserve owner authority, permissions, existing bug-fixing and story-delivery behavior, source/package parity, and unrelated work except for the approved routing clarifications. Do not create a new permanent agent, separate workflow layer, executable controller, mandatory scope artifact, issue platform, database, complex approval matrix, or retry limit. Additional infrastructure is not authorized by this plan; if evidence shows the existing mechanisms cannot meet the approved requirements, pause and seek a further owner decision. Static instruction tests do not establish live agent behavior.

**Scale/Scope**: Five existing role profiles, their managed packaged copies, and focused profile/workflow tests and representative role-behavior probes. The shared handoff skill changes only if an actual common rule cannot be expressed clearly in the existing profiles.

## Constitution Check

*Gate: evaluated against the current draft constitution as planning guidance; the constitution has not been ratified.*

- **Spec Kit and approval**: Pass. The revised specification and plan were approved by the owner on 2026-12-08. Task regeneration and implementation may proceed subject to applicable story checkpoints.
- **Owner authority and scope**: Pass. Factory Lead resolves routine in-scope corrections and necessary localized blockers without an additional owner gate. Consequential, destructive, materially ambiguous, and materially out-of-scope work retains owner approval gates.
- **Roles and delegation**: Pass. Reuse the existing Factory Lead, Architect, Engineer, QA Engineer, and Code Reviewer. No permanent scope-control agent or ceremonial delegation is introduced.
- **Evidence-based quality**: Pass. Preserve acceptance impact, origin evidence, baseline uncertainty, actual QA results, and review of the relevant final change. Static tests and probes are reported according to what they actually establish, not as proof of universal runtime enforcement.
- **Safety and permissions**: Pass. Critical risks are surfaced and handled through existing safety and approval behavior. No bypass of native permissions or repair authorization through issue recording.
- **Simplicity**: Pass, subject to the approved feasibility gate. Use existing profiles, packaged mirrors, test suites, and issue mechanisms; do not add a new agent, layer, executable controller, database, approval matrix, or parallel tracker.
- **Traceability and delivery**: Pass. Report tests and runtime evidence actually observed, along with limitations. Do not claim completion where required acceptance or meaningful verification remains blocked.
- **Conditional pause**: If representative behavior cannot meet the approved routing rules with existing workflow mechanisms, stop and present evidence and a narrowly scoped infrastructure proposal for owner approval before proceeding.
- **Exceptions**: None currently authorized.

## Project Structure

### Documentation (this feature)

```text
specs/019-autonomous-scope-triage/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── checklists/
│   └── requirements.md
├── stories/
│   ├── us-001/quickstart.md
│   ├── us-002/quickstart.md
│   ├── us-003/quickstart.md
│   └── us-004/quickstart.md
└── tasks.md              # Generated after plan approval
```

### Product and verification surfaces

```text
.github/agents/
├── factory-lead.agent.md
├── architect.agent.md
├── engineer.agent.md
├── qa-engineer.agent.md
└── code-reviewer.agent.md
.github/skills/factory-handoff/SKILL.md       # Only if shared wording is necessary
src/specfactory/assets/.github/agents/        # Mirrors of changed managed profiles
src/specfactory/assets/.github/skills/        # Mirror only if the shared skill changes
tests/unit/test_story_delivery_profiles.py
tests/unit/test_agent_profiles.py
test-app/                                     # Existing local app; test target, not a feature edit
```

**Structure Decision**: Keep behavior in the five existing role profiles, sharing only genuinely common handoff guidance. Mirror every changed managed profile or skill. Add focused tests to the existing profile and package-parity suites. Do not change installer inventories or runtime code unless implementation evidence shows a necessary approved requirement cannot otherwise be met. No external interface is introduced, so no `contracts/` directory is required.

## Approved Story Sequence and Dependencies

The approved specification retains four stories. Objectives and acceptance outcomes below summarize the approved story scenarios; the story guides give the manual exercise steps.

| Story | Objective and acceptance outcomes | Dependencies |
|---|---|---|
| US-001 | Keep work within approved scope. Existing artifacts define the boundary; handoffs include criteria, dependencies, and exclusions; the Lead applies the same routine-autonomy and retained-gate rules across feature work, story work, bug fixing, QA remediation, and Code Review; autonomy does not waive Feature 012 checkpoints. | None of the other Feature 019 stories. Requires applicable approved source artifacts and available role workflows. |
| US-002 | Classify findings and choose bounded action. Distinguish required acceptance fixes, direct blockers, unrelated findings, and material risks; preserve origin uncertainty and acceptance impact separately; keep Feature 012 origin/story classifications distinct. | US-001 boundary and decision routing. |
| US-003 | Coordinate remediation and verify completion. Assign bounded corrections, repeat affected checks and review, preserve existing retry/reassessment rules, and report incomplete evidence honestly. | US-001 routing and US-002 finding dispositions. |
| US-004 | Keep meaningful unrelated findings visible without a parallel system. Reuse a suitable existing issue mechanism where available; preserve evidence and exclusion rationale; recording does not authorize repair. | US-002 unrelated-finding classification; independent of US-003. |

The planned dependency graph is **US-001 → US-002 → {US-003, US-004}**. This ordering does not authorize progression past the current US-001 checkpoint. US-001 is currently INCOMPLETE (QA PARTIAL; Code Review INCOMPLETE); task generation and later story selection must preserve that status and the owner's checkpoint rules.

## Design and Execution Sequence

1. **Establish the decision procedure.** For each finding, assess evidence and approved criteria; identify acceptance failures and direct implementation/verification blockers; distinguish unrelated defects or optional improvements; assess the minimum remedy against scope, ambiguity, and consequential/destructive risk; then authorize within existing authority, defer unrelated work, or pause for the required owner decision. Keep Feature 019 action categories separate from Feature 012 origin/story-relationship classes.
2. **Apply one routing rule across roles and workflows.** Update existing Factory Lead and specialist profiles to consistently represent the Lead's routing authority across feature development, story implementation, bug fixing, QA remediation, and Code Review. Keep role responsibilities and native permissions unchanged.
3. **Preserve approval and remediation behavior.** Permit routine in-scope corrections and necessary localized blockers without additional owner approval. Retain owner approval for consequential, destructive, materially ambiguous, and materially out-of-scope changes. Reuse Feature 011's configurable bug retry behavior and Feature 012's reassessment signal and checkpoints; add no retry count and do not treat the reassessment signal as a cap.
4. **Preserve unrelated-finding visibility without expanding issue management.** Reuse a suitable existing project-level mechanism when available, retaining evidence, exclusion rationale, origin confidence, and reasonably assessable impact or priority. Recording is not repair authorization. Add no discovery, lifecycle, deduplication, or parallel registry.
5. **Keep completion criteria evidence-based.** Required acceptance fixes and direct blockers are not deferred as unrelated. Unrelated failures that do not block approved behavior or meaningful verification are disclosed but do not automatically block completion. Required checks, review, and limitations are reported accurately.
6. **Keep shipped content aligned and test decisions.** Mirror changed managed files in package assets. Extend focused tests for decision outcomes, cross-role consistency, routine autonomy, retained gates, evidence/origin distinctions, issue-record boundaries, existing retry/checkpoint behavior, completion evidence, and source/package parity. Do not treat text presence as proof of runtime behavior.
7. **Exercise representative behavior.** Probe the decision procedure across the five workflow contexts, including routine authorization, direct blockers, unrelated deferral, material-risk/scope pauses, and conflicting findings. Use actual native dispatch only if available and report observed results and limitations. Any live Factory workflow test targets repository-local `test-app/`; do not modify that app.
8. **Enforce the feasibility stop.** Existing profiles, role capabilities, static tests, and native probes support behavior guidance and representative verification but do not create an unconditional programmatic action gate. If implementation or QA evidence shows these existing mechanisms cannot meet the approved decision rules, stop and seek owner approval for any additional infrastructure before proceeding.

## Verification Plan

- Run the focused profile/workflow and packaged-profile tests after implementation; run the specialist profile validator and `git diff --check`.
- Exercise representative decisions across feature development, story implementation, bug fixing, QA remediation, and Code Review. Cover required acceptance fixes, direct blockers, unrelated findings, uncertainty, routine localized corrections, and retained owner gates.
- Confirm affected Feature 011 retry/approval rules and Feature 012 classification/checkpoint rules remain intact through focused regression assertions.
- If live native delegation is available, record the actual assignment, response, actions, and result. If it is unavailable, state that live behavior was not verified; do not use mocks or role-play as proof of dispatch.
- Run existing test-app checks only as relevant regressions; no Feature 019 change to app source, tests, or README is planned.

## Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Conflating action-oriented triage with origin/story-impact classification loses baseline uncertainty. | Test and document both dimensions separately. |
| Routine dependency autonomy weakens existing approval gates. | Explicitly retain gates for material scope changes and consequential, destructive, or materially ambiguous work. |
| Scope instructions diverge across roles or packaged assets. | Keep role responsibilities distinct and test source/package parity. |
| The profile and test architecture cannot reliably produce the approved routing behavior. | Exercise representative decisions across the workflows; stop and seek owner approval before adding any separate infrastructure if evidence is insufficient. |
| Profile tests are mistaken for proof of runtime enforcement. | Report static and live evidence separately; disclose unavailable native dispatch. |
| Recording an unrelated finding is interpreted as authorization to fix it. | State the non-authorization boundary in triage, issue recording, and handoffs. |

## Complexity Tracking

No constitution violations or added subsystems are proposed.
