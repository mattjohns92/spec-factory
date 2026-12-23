# Feature Specification: Risk-Based Testing and Verification Levels

**Feature Branch**: `027-verification-levels` (local, not pushed)
**Created**: 2026-12-23
**Status**: Specification approved by the owner on 2026-12-23, as written; plan approved 2026-12-24
**Input**: The owner brief "Feature Request - Risk-Based Testing & Verification Optimisation" (2026-12-23), with the execution reports for Lyniq Studio `006-outline-development/us-004` and `us-001`, and Doodle Quest `004-private-family-release/us-001`.

**Governing principle**: Test at the right stage, not less thoroughly. An ordinary story is verified for itself and for what it could plausibly affect. The broader regression pass happens when the feature is complete. Release verification follows the application's own policy and risk. Risk, project rules and security obligations always override the defaults.

## Relationship to Feature 026

Feature 026 (released in v0.7.0) already introduced staged verification: focused checks while implementing, "the broader verification the project and story require" once at story completion, affected checks in remediation, failure investigation before reruns, sequential expensive suites, and QA reliance on current Engineer evidence. This feature does not repeat that work. It closes the gap that 026 left open: the instructions never say **how broad** story-completion verification should be, so agents read "broader verification" as "every suite, including the full application E2E suite", once per story and often again in QA.

## Evidence Baseline (inspected 2026-12-23, read-only)

| # | Finding | Evidence | Basis |
| --- | --- | --- | --- |
| E1 | Lyniq Studio received the 026 staged guidance before Outline US-004 started, and the story still ran the whole E2E suite five times. | Installed Factory files modified 2026-12-22 16:00 local; story started 19:28 UTC the same day. Whole-suite `run-e2e` runs: Engineer 37m, 26m and 25m; QA 22m and 16m. About 2h 06m in total. | observed |
| E2 | Two of those five runs were QA repeating the full E2E suite, once in the first QA pass and once in the first re-check after a small remediation. | Same report, QA runs at 22:14 and 00:45 UTC | observed |
| E3 | Two Engineer full E2E runs failed after 37 and 26 minutes. Each was followed by targeted runs that located the problem in minutes. | Same report | observed |
| E4 | Targeted commands already exist and were used: the E2E launcher accepts spec files and name filters, and the unit and integration runners accept paths. Tooling did not prevent focused runs in Lyniq Studio. | Same report; Lyniq `package.json` | observed |
| E5 | Doodle Quest has one test command, `npm test`, that runs everything. It ran 21 times in one story (about 1h 43m), mostly during Engineering. | Doodle Quest US-001 report; `package.json` | observed (run counts from the owner brief) |
| E6 | Doodle Quest US-001 ran on 2026-12-22 from 00:35 UTC. Whether it had the 026 guidance at that time is unknown. | Report header | unknown |
| E7 | The existing report already shows derived scope (whole-suite or targeted), E2E run counts and the role for each run. It has no place to record why a broad run happened, and no count of full-application E2E runs as distinct from all E2E runs. | `factory_events.py`; US-004 report section D | observed |
| E8 | No distributed instruction mentions a feature-level or release-level verification. | Distributed Lead, Engineer, QA, Code Reviewer profiles, shared policy and handoff skill, both providers | observed |

The totals in the owner brief (91 runs and 4h 29m for Outline US-004; 44 E2E runs, 3h 38m) match the report.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Three verification levels in the distributed Factory (Priority: P1)

In an application repository with an updated Factory, Factory Lead decides which verification level applies and states it in each assignment. For an ordinary story, Engineer and QA verify the story and what it could plausibly affect, using focused unit, component and integration checks and targeted E2E journeys, and do not run the full application E2E suite or other expensive whole-application suites by habit. When the final story of the feature is coherently implemented, the broader feature and regression verification runs as part of that story's readiness, and its result is recorded. Before a consequential release, verification follows the application's release policy and risk. Risk, project rules and security obligations pull broader verification earlier whenever they apply.

**Why this priority**: This is the behaviour change the owner asked for, and E1 shows that the current wording does not produce it.

**Independent Test**: Read the updated shared policy and the Lead, Engineer, QA and Code Reviewer instructions for both providers against the scenarios below. Then, in a disposable installed copy of `test-app/`, give the instructions representative assignments (ordinary story, risky story, final story, small remediation, release preparation, project rule requiring a full suite) and inspect which checks are chosen and what is recorded.

**Acceptance Scenarios**:

1. **Given** an ordinary story that is not the last in its feature, **When** Engineer completes it, **Then** Engineer has run the affected unit, component and integration checks, targeted E2E for the story's journeys where the application has E2E tests, and essential smoke checks for critical shared behaviour, and has not run the full application E2E suite or another expensive whole-application suite unless a stated risk or project rule required it.
2. **Given** any story, **Then** every approved acceptance criterion has verification evidence, and the checks cover affected dependencies and plausible regressions, not only the files that were edited.
3. **Given** an inexpensive whole-project check such as typecheck, lint or a fast unit suite, **Then** running it at story level is acceptable. The story-level default restricts expensive broad runs, and is judged by cost and breadth, not by the name of the command.
4. **Given** the final story of a feature, **When** it is coherently implemented, **Then** feature-completion verification runs once on the delivered tree before that story is presented for acceptance: the relevant feature tests, the feature's E2E workflows, cross-story interactions, the application's broader regression suites, and build, typecheck and lint, as applicable. No extra owner approval is requested for it.
5. **Given** the final story's records, **Then** they state that feature-completion verification ran, with the commands and outcomes, or state plainly that it has not run and that the feature is therefore not complete. A feature is never reported complete without one or the other.
6. **Given** a feature that ends early, has stories added, or has a single story, **Then** feature-completion verification applies to whichever story turns out to be the last one delivered; a single-story feature gets it at that story's readiness.
7. **Given** a story that changes authentication or authorisation, security-sensitive behaviour, payments or billing, data migrations or destructive operations, shared infrastructure, architecture or major dependencies, a critical user workflow, or the test infrastructure itself, **Then** Lead and Engineer broaden verification for that story as the risk requires, up to the full suites, and say which risk applied.
8. **Given** a failure that suggests a wider problem, **Then** verification is broadened before readiness rather than deferred to feature completion.
9. **Given** an application constitution, approved requirement, project rule or security obligation that requires a full suite at a given point, **Then** that requirement is followed in full. Nothing in the Factory guidance removes a required check or caps how often a suite may run.
10. **Given** a required check that fails, **Then** the story is not ready. The failure is never deferred to feature completion or to release.
11. **Given** QA receives current Engineer evidence for the same tree, **Then** QA reviews that evidence, independently verifies the acceptance-critical behaviour and important user journeys, adds focused checks where coverage is missing, and expands testing when the risk or a suspicious result justifies it. QA does not repeat expensive broad suites merely because Engineer ran them.
12. **Given** a remediation, **Then** Engineer and QA verify that the defect is corrected, check the affected regression paths, and rerun broader suites only where the correction or its consequences justify it. A small correction does not restart the whole formal QA pass.
13. **Given** a Code Review, **Then** the reviewer assesses the diff, the relevant tests, the verification evidence, untested behaviour and material risk, names any additional check that would add meaningful confidence, and after remediation reviews the focused diff. Starting a review is never by itself a reason to run a suite.
14. **Given** an Engineer assignment, **Then** Lead states the verification level and the expected scope, preserves valid existing evidence, does not order a duplicate broad run without a reason, and makes these choices without asking the owner.
15. **Given** an application whose default test command runs everything, **Then** Engineer looks for and prefers the test runner's existing targeting and filtering, reports the commands it used so they can be reused, and reports an overly broad default command to Lead as a finding. It does not introduce a new framework or restructure the application's tests on its own initiative.
16. **Given** preparation for a production deployment, public distribution or another consequential release, **Then** verification follows the application's release policy and risk profile. Where the application has no stated release policy, Lead says so, proposes the checks and reports what ran. Mandatory release verification is never reduced.
17. **Given** a failing check, **Then** the cause is investigated (code, environment, flakiness or tooling) before a rerun, and expensive suites are not run concurrently where that overloads the machine. These 026 rules stay in force.

---

### User Story 2 - Analytics show focused and broad runs and why broad runs happened (Priority: P2)

When an agent runs an expensive whole-application suite during ordinary story work, it records a few words saying why, such as "shared authentication change", "database migration", "critical regression found", "feature-completion verification" or "project policy". The story's execution report shows focused and broad runs separately, counts full-application E2E runs, shows which role ran each check and the reason given for each broad run, and marks a broad run that has no recorded reason. Stories can then be compared before and after this feature.

**Why this priority**: The owner wants to measure whether the strategy works. It depends on Story 1 for the behaviour it measures, and most of the data already exists (E7).

**Independent Test**: Generate reports from fixture event records that contain targeted runs, broad runs with reasons, broad runs without reasons, and records made before this feature, and compare them with the expected values.

**Acceptance Scenarios**:

1. **Given** a broad run recorded with a reason, **Then** the report lists the run with its role, command, duration, outcome and reason.
2. **Given** a broad run recorded without a reason, **Then** the report shows "no reason recorded". Nothing is blocked, and no approval is requested.
3. **Given** a story's check runs, **Then** the report states the total runs, cumulative check time, focused and broad run counts and time, the number of full-application E2E runs, check time by role (Engineering and QA at least), repeated commands, and failed checks with the runs that followed them.
4. **Given** a targeted run, **Then** no reason is expected and none is asked for.
5. **Given** event records made before this feature, **Then** reports still generate, and reasons are shown as not recorded rather than invented.
6. **Given** several stories, **Then** the existing comparison output includes the focused and broad counts and the full-application E2E count, so that the next three to five real stories can be compared with the baseline.

---

### Edge Cases

- **The final story is not known in advance.** Lead treats the last planned story as final. If the owner later adds a story, the earlier feature-completion result still stands for what it covered, and the new final story gets its own.
- **The application has no E2E or integration tests.** The levels still apply to whatever checks exist; nothing is invented, and the gap is reported once as a limitation.
- **The application's only test command is broad and fast.** It may simply be run; the default restricts expensive broad runs.
- **The application's only test command is broad and slow, with no targeting available.** Engineer runs it at coherent milestones rather than after each task, records the reason, and reports the tooling limitation to Lead.
- **A targeted run cannot give trustworthy evidence** (for example, tests that depend on one another). Engineer uses the narrowest run that is trustworthy and says why.
- **Feature-completion verification fails.** It is a failing required check on the final story: the story is not ready, and the normal remediation applies.
- **Feature-completion verification finds a defect in an earlier, accepted story.** It is triaged under the existing severity and origin rules. A blocking defect in behaviour this feature delivered is corrected before the feature is reported complete; anything outside the feature goes to the owner.
- **A flaky test.** One deliberate rerun is legitimate; repeated attempts must not hide a real failure (unchanged from 026).
- **The owner asks for a full run.** It is run. A reason is recorded like any other.
- **An older installation.** It behaves as before until refreshed.

## Requirements *(mandatory)*

### Verification levels (US-001)

- **FR-001**: The shared Factory policy for both providers MUST define three verification levels (story, feature-completion and release), state that story verification is the default during a story, and state that the levels are defaults that risk, project rules and security obligations override.
- **FR-002**: Story verification MUST be defined as focused verification of the story and what it could plausibly affect: affected unit, component and integration checks, regression checks for directly affected behaviour, targeted E2E for the story's journeys where appropriate, and essential smoke checks for critical shared behaviour, with evidence for every approved acceptance criterion.
- **FR-003**: The instructions MUST state that an ordinary story does not by default require the full application E2E suite or other expensive whole-application suites, and that inexpensive whole-project checks remain acceptable at story level.
- **FR-004**: The instructions MUST define feature-completion verification, require it once on the delivered tree when the final story of a feature is coherently implemented, and place it inside that story's existing readiness, with no additional owner approval.
- **FR-005**: The final story's existing records MUST state that feature-completion verification ran, with commands and outcomes, or that it has not run. Lead MUST NOT report a feature complete without that statement, and MUST treat a failed or missing feature-completion verification as not ready.
- **FR-006**: The instructions MUST define release verification as whatever the application's release policy and risk profile require before a consequential release, and MUST NOT weaken any mandatory release check. The Factory's existing prohibition on deploying or publishing without authorisation is unchanged.
- **FR-007**: The instructions MUST list the risks that justify broader verification within a story (authentication and authorisation, security-sensitive behaviour, payments and billing, data migrations and destructive operations, shared infrastructure, architectural or major dependency changes, critical user workflows, significant test-infrastructure changes, and failures that suggest a broader problem), and MUST require the agent to state which applied.
- **FR-008**: The instructions MUST state that application constitutions, approved requirements, project rules and security obligations that require a full suite prevail, that no instruction caps how often a suite runs, and that a failing required check is never deferred to a later level.
- **FR-009**: Engineer instructions MUST direct the Engineer to hand off a complete, coherent story with story-level evidence, stating what was tested, at which level, on what code state, and why any expensive broad run was or was not made. The 026 rules on failure investigation, flakiness reruns and concurrent expensive suites MUST remain.
- **FR-010**: QA instructions MUST keep QA independent and responsible for acceptance-critical behaviour, allow reuse of trustworthy evidence for the same tree, direct QA to add focused checks for missing coverage and to expand when risk or a suspicious result justifies it, and direct that a re-check after remediation covers the corrected defect, the affected regression paths and the actual change, not the whole formal pass.
- **FR-011**: Code Reviewer instructions MUST direct the reviewer to assess the diff, the relevant tests, the verification evidence, untested behaviour and material risk; to name any additional check that would add meaningful confidence; to prefer a focused diff review after remediation; and to keep distinguishing blocking defects from optional improvements. Reviewer permissions are unchanged.
- **FR-012**: Lead instructions MUST direct Lead to choose the verification level, state it and the expected scope in Engineer and QA assignments, preserve valid existing evidence, avoid ordering duplicate broad runs without a reason, recognise when broader regression testing is required, and ensure feature-completion verification happens, all without new owner interruptions for routine test selection.
- **FR-013**: The instructions MUST give short guidance on test selection: prefer the application's existing targeted commands and the runner's filtering, report the commands used, and report an overly broad default command as a finding for Lead. No new test framework is introduced, and an application's test configuration is changed only as scoped, authorised work in that application.
- **FR-014**: No instruction may move all testing to the end of a feature. Every story MUST meet its own acceptance requirements before it is presented to the owner.

### Analytics (US-002)

- **FR-015**: The existing check-run recording MUST accept an optional brief reason for a run, and agents MUST be instructed to give one when they make an expensive broad run during story work. The reason is metadata; it is never an approval request and never blocks a run.
- **FR-016**: The story execution report MUST show focused and broad runs separately (count and time), the number of full-application E2E runs, the role that ran each check, check time by role, repeated commands, failed checks with the runs that followed, and the recorded reason for each broad run, with "no reason recorded" where none was given.
- **FR-017**: The existing multi-story comparison MUST include the focused and broad counts and the full-application E2E count.
- **FR-018**: The changes MUST be backwards compatible with existing event records, MUST NOT estimate or reconstruct any value, and MUST NOT add a new analytics subsystem, store or service.

### Distribution and preservation (both stories)

- **FR-019**: All changes MUST be made in the authoritative installable Factory assets for both Claude Code and GitHub Copilot and MUST reach new and existing application repositories through the existing install and refresh mechanism. The generated provider files MUST stay consistent with one another.
- **FR-020**: Install and refresh MUST NOT change application constitutions, project instructions or user settings. No constitution is changed by this feature, and no new governance document is added.
- **FR-021**: The feature MUST NOT add agents, a QA framework, a workflow controller, a dashboard, a database, an approval gate, a cap on test runs, suppression of failing tests, or a new application test framework. Existing quality gates, owner acceptance authority and security requirements MUST remain intact.

### Key Entities

- **Verification level**: story, feature-completion or release; chosen by Lead and stated in assignments and in the story records.
- **Broad run**: a whole-suite run of an expensive test suite, as already derived by the execution report.
- **Broad-run reason**: a few words recorded with a broad run.
- **Feature-completion record**: the statement, in the final story's existing records, of what feature-completion verification ran and its outcome.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For both providers, the distributed shared policy and the Lead, Engineer, QA and Code Reviewer instructions name the three levels and their triggers, and contain no sentence that implies a full application E2E run or every suite for each story.
- **SC-002**: In representative assignment checks in a disposable installed copy of `test-app/`, the chosen verification matches the level in every case: an ordinary story gets focused checks and no expensive broad run; a risky story gets broader checks with the risk named; the final story gets feature-completion verification with a record; a small remediation gets affected checks only.
- **SC-003**: In the same checks, feature-completion verification is never absent without an explicit "not run, feature not complete" statement; a failing required check is never reported as ready or deferred; and a project rule requiring a full suite on every story is followed.
- **SC-004**: Generated reports for fixture records show the focused and broad split, the full-application E2E count, the role for each check, and the reason or "no reason recorded" for each broad run, with exact expected values. Reports from records made before this feature still generate.
- **SC-005**: In a disposable installed copy of `test-app/`, install and refresh deliver the updated assets for both providers; the application constitution and user settings are byte-identical before and after; and this repository's own test suite has no new failure.
- **SC-006** (post-release evaluation, not an acceptance gate): the next three to five real application stories are compared with the baseline reports on time to readiness, cumulative check time, full-suite runs, E2E runs and their duration, Engineering remediation time, QA and Code Review cycles, first-pass acceptance, and defects found during or after acceptance. Success is not claimed from fewer test runs alone; escaped defects must not increase.

## Out of Scope

- New agents, QA frameworks, workflow controllers, dashboards, databases, approval gates, test-run caps, suppression of failing tests, new application test frameworks, and any redesign of Factory orchestration.
- Changes to any constitution, in this repository or in an application.
- Changing an application's test scripts or configuration. Doodle Quest's single broad `npm test` (E5) is noted as a candidate for scoped work in that application, to be authorised there.
- Refreshing Lyniq Studio, Doodle Quest or any other application; that remains the owner's action after release.
- Version bump, commit, push and release, unless separately directed.
- A broad refactor of unrelated skills or of the 026 wording that already works.

## Assumptions

- Agent compliance with instructions is probabilistic. The changes are verified by text inspection, tests on the packaged assets and representative assignments in one provider runtime; live effect is measured by SC-006. A provider runtime that is not exercised is reported as unverified.
- "Expensive" is judged by the agent from the application's own run times and breadth; no numeric threshold is set, because none has been approved and applications differ widely.
- Feature-completion verification is performed by Engineer on the final story's delivered tree and relied on by QA under the existing evidence rule, so it adds one broad pass per feature and no new role or gate.
- Release verification is guidance for when the owner asks for release preparation. The Factory still does not deploy or publish on its own.
- This repository's constitution treats changes to verification rules as high risk; the risk tier and the resulting safeguards are set in the plan and authorised with plan approval.
- The evidence is small (three stories in two applications). It is sufficient to act on and is not re-established here.
