# Feature Specification: UX Engineering and Usability Assurance

**Feature Branch**: none (worked on `main` checkout; no branch created)
**Created**: 2026-12-17
**Status**: Approved by the owner on 2026-12-17 (specification and plan together, including the four decisions below)
**Input**: The owner brief "Roadmap Proposal - UX Engineering & Usability Assurance" (2026-12-17).

**Governing principle**: A feature is not finished simply because the user can complete a task. The user should be able to work out how to complete that task without being told how.

## Owner Decisions (2026-12-17)

1. Extend `test-app/` with a small local web page containing deliberate usability flaws, with no new dependencies, as the rendered test target. A separate app is a possible pilot that the owner runs separately.
2. `specfactory refresh` offers files that are new in the package for providers already installed, behind its existing confirmation. This replaces the Feature 020 rule that refresh never adds unrecorded files. It still never adds a provider.
3. Critical and major usability findings block story acceptance unless the owner waives them. The UX Designer receives browser access. The feature is High risk.
4. The constitution is not amended. Project guidelines get their authority from the shared Factory policy and rank below the project's constitution.

## User Story 1 - UX design and independent review in feature delivery (Priority: P1)

When a feature materially changes what people see or do, Factory Lead involves a UX Designer during planning and again once the story is built. The owner receives a feature whose users can find their way through it, with no extra approvals. Backend work is unaffected.

**Why first**: It improves the next user-facing feature in any project, using general usability principles until that project has approved guidelines.

**Independent Test**: Follow [stories/us-001/quickstart.md](stories/us-001/quickstart.md).

### Acceptance Scenarios

1. **Given** an approved specification that materially changes the interface, **When** Lead plans it, **Then** the UX Designer and Architect contribute, Lead reconciles them, and `plan.md` describes how the user reaches their goal, without a separate approval.
2. **Given** a coherent story and a running app, **When** Lead requests the UX review, **Then** a fresh UX Designer context attempts goal-only tasks before reading the design or source code.
3. **Given** a working feature with needless friction, **Then** the review reports it with evidence and a severity, and after correction only the affected tasks are repeated.
4. **Given** an unresolved critical or major finding, **Then** the story is not presented as ready unless the owner waives that finding.
5. **Given** a backend-only feature, **Then** there is no UX design, review or document.
6. **Given** no browser tools or no running app, **Then** the review is labelled limited and the rendered experience is reported as unverified.
7. **Given** an existing installation, including one with customized profiles, **When** the owner runs refresh and confirms, **Then** the new files for its installed providers are added and customized files are kept.

## User Story 2 - Governed project UX guidelines (Priority: P2)

The owner asks for UX guidelines in ordinary language. The Factory drafts them, or a precise amendment, and they govern user-facing work once the owner approves.

**Independent Test**: In a disposable copy of `test-app/`, create guidelines from an app with planted flaws, approve them, then amend one convention.

### Acceptance Scenarios

1. **Given** a new project, **Then** the proposal is based on existing documents, and the owner is asked only what those cannot settle.
2. **Given** an existing app, **Then** it is inspected first, and patterns are sorted into keep, inconsistent, harmful, proposed and insufficient evidence. No harmful pattern becomes a rule.
3. **Given** approved guidelines, **When** the owner requests a change, **Then** the exact change, reason, conflicts and affected features are shown before approval, and unaffected text stays unchanged.
4. **Given** no owner approval, **Then** nothing becomes authoritative, and approved guidelines are never replaced by a new draft.
5. **Given** approved guidelines, **When** Factory files are installed or refreshed, **Then** the guidelines and constitution are byte-identical afterwards.

## User Story 3 - On-demand usability audit (Priority: P3)

The owner asks for an audit of an application or workflow, independently of any feature, and receives a prioritized improvement backlog.

**Independent Test**: Audit the `test-app/` web page and compare the backlog with its planted flaws.

### Acceptance Scenarios

1. **Given** an audit request, **Then** the backlog is prioritized, evidence-based and grouped by root cause, and separates isolated defects from systemic ones.
2. **Given** audit findings, **Then** neither the application nor the guidelines change. Guideline changes are recommended through the guidelines skill.

## Edge Cases

- **UX Designer not installed** (an older or customized installation): Lead reports the missing review as a limitation and recommends refresh. It does not claim that a review happened.
- **App needs sign-in**: a test account is used. Without one, the affected screens are unverified.
- **Only production data is available**: the review does not change records. Tasks that need writes are unverified.
- **Existing problem outside the story**: it is recorded separately, unless it prevents the story's own workflow.
- **Guidelines conflict with the constitution**: the conflict goes to the owner and neither is silently ignored.

## Requirements

### Workflow and gate

- **FR-001**: Lead MUST decide once per feature whether it materially affects users and record a one-line reason in the plan. Small interface corrections get a proportionate check only.
- **FR-002**: UX design MUST happen during planning, alongside architecture, and be recorded in `plan.md`. It adds no approval gate.
- **FR-003**: UX review MUST run once per coherent user-facing story, in a context separate from design and implementation, and may run in parallel with QA and Code Review.
- **FR-004**: Walkthrough tasks MUST state the user's goal and situation without naming controls, pages or navigation.
- **FR-005**: Each material finding MUST state the user goal, location, observed behaviour, why it causes friction, evidence, severity, recommended fix and any guideline breached. Observations and inferences are labelled separately.
- **FR-006**: Severity is critical, major, minor or enhancement as the owner brief defines them. Critical and major findings block acceptance unless fixed or explicitly waived by the owner. Preferences never block, and no numeric UX score is used.
- **FR-007**: After correction, only affected tasks are repeated. The existing limit on automatic correction cycles applies.
- **FR-008**: A review without a rendered app MUST be labelled limited. No report may claim validation by real users unless it occurred.

### Specialist and browser

- **FR-009**: Provide one `ux-designer` specialist per provider, with read, search, skill and browser tools only. It MUST NOT have file editing or shell tools, nor browser tools that run arbitrary code or upload files.
- **FR-010**: Browser support is optional and configured by the project owner. The Factory MUST NOT install or configure it.
- **FR-011**: Reviews use local or isolated environments, test accounts and representative data.

### Guidelines

- **FR-012**: Guidelines are stored at `.specify/memory/ux-guidelines.md`, with version, approval date, last amendment date and a short change history. Versions follow the constitution's scheme.
- **FR-013**: Initial guidelines, material amendments and material deviations require owner approval. Compliant routine design does not. A deviation does not set a precedent.
- **FR-014**: Roles doing user-facing work MUST consult approved guidelines. Each role is pointed to the file, not given a copy.
- **FR-015**: Where guidelines are absent, general usability principles apply and Lead recommends creating them once, recording that it did. Work is never blocked for this reason.
- **FR-016**: Creating or amending guidelines MUST NOT change application code or authorize a redesign. Resulting remediation is listed as separate work.

### Audit and distribution

- **FR-017**: The audit runs only on the owner's request and changes neither the app nor the guidelines.
- **FR-018**: Both providers receive identical skills through the existing install, refresh, readiness and package paths. Older installations remain valid without the new files.
- **FR-019**: Refresh offers new files for installed providers behind its confirmation, keeps customized files and never adds a provider. Guidelines are never a managed file.

## Success Criteria

- **SC-001**: A review that is told nothing about the planted flaws identifies at least the critical and major ones in the `test-app/` page, and the record shows which of them separate QA and Code Review runs missed.
- **SC-002**: A backend-only run produces no UX activity or document.
- **SC-003**: A user-facing run adds no owner approval beyond the existing ones.
- **SC-004**: Install, refresh, customized-profile and older-version checks pass, and the full suite has no failure that was absent from the baseline.
- **SC-005**: Guidelines and constitution are byte-identical across install and refresh.

## Out of Scope

Section 22 of the owner brief, automatic browser installation, changes to the constitution or to Spec Kit's own skills and templates, third-party UX skills, and any version bump, commit, push or release.

## Assumptions

- Agent behaviour is probabilistic. Text checks prove that instructions are present, and live runs show representative behaviour only.
- AI walkthroughs complement feedback from real users and do not replace it.
- Copilot runtime behaviour is unverified unless it is actually observed.
