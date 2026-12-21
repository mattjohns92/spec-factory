# Feature Specification: Factory Efficiency Optimisation and Retrospective Intelligence

**Feature Branch**: none (to be worked on the `main` checkout, as for Feature 025, unless the owner directs otherwise)
**Created**: 2026-12-22
**Status**: Specification approved by the owner on 2026-12-22 (plan approved the same day)
**Input**: The owner brief "Feature Request - Factory Efficiency Optimisation & Retrospective Intelligence" (2026-12-22), with the Lyniq Studio execution records `005-personalisation-research/us-004`, `005-personalisation-research/us-005` and `006-outline-development/us-001` as the starting evidence.

**Governing principle**: Act on the existing evidence. Remove unnecessary work and improve first-pass quality without reducing correctness, essential testing, security or user experience. Prefer targeted corrections to the existing instructions, skills and recorder over new agents, gates or systems.

## Evidence Baseline (inspected 2026-12-22)

This is what the records and the installed Factory assets show. Causes are marked as observed or suspected.

| # | Finding | Evidence | Basis |
| --- | --- | --- | --- |
| E1 | Engineer prompt says "Run relevant local checks continuously while developing". It does not say when broader suites are appropriate. | Distributed `engineer.md` and `engineer.agent.md` | observed |
| E2 | Each Engineer part of a story ran typecheck, lint and the full unit suite. Most also ran full integration, and the final part ran full E2E, even when Lead had split the story into parts A, B and C. | US-004: 48 runs. US-001: 54 runs, 2h 27m | observed |
| E3 | Lead's remediation assignments themselves asked for "then all suites". | US-005 dispatch summaries | observed |
| E4 | Typecheck, lint and full unit were started at the same moment. Suites run in parallel overloaded the machine. | US-001: identical start times, and full integration took 17m 18s against 7m earlier. US-005: a tooling-failure cycle where results were discarded | observed (cause of the 17m is suspected) |
| E5 | A failing suite was rerun on an unchanged tree with the same failure. A 35-minute full E2E run failed and was followed by targeted reruns. | US-001, section F | observed |
| E6 | Lead's triage rule classifies findings by **origin** but not by **severity**. Low findings in new code were therefore assigned as `incorrect-implementation`. | US-005: "Low points P1-P4", "Last minor points X1-X4, K1…". Five of eight reviews were PASS WITH FINDINGS with only low items | observed (rule gap); suspected (as the cause) |
| E7 | UX found genuine majors after Engineering declared the work complete: unconfirmed discard, browser Back, loss of the reader's place, focus, and per-row markers. | US-004: 3 UX FAIL rounds. US-001: 2 UX FAIL rounds | observed |
| E8 | UX Designer declares Playwright MCP browser tools, but the application had no browser MCP server available. Each first UX review returned LIMITED and was dispatched again another way. | US-004, US-001 (`tooling-failure` cycle) | observed |
| E9 | The test class is chosen by the agent. `npm run test:unit` was recorded as both `full-suite` and `focused-unit`, and the full integration suite as both `integration` and `full-suite`. | US-004, US-001, section D | observed |
| E10 | US-005 recorded no check runs, although Engineer reported counts for unit, integration and browser tests. | US-005: 0 `run` events | observed; cause unknown |
| E11 | One Engineer dispatch-to-return interval of 12h 15m included a usage-limit stop. The report counted it as specialist time (19h 36m in total). | US-005 | observed |
| E12 | The counts of cycles and remediation dispatches differ without explanation (US-004: 4 against 3; US-001: 3 against 2). Purposes were sometimes recorded wrongly, for example a UX re-review recorded as `initial`. | US-004, US-001 | observed |
| E13 | Factory Retro reviews one session. It may cite reports, but has no method for multi-story comparison. | `factory-retro/SKILL.md` | observed |

A separate issue, outside this feature: in US-005 an Engineer script overwrote 49 uncommitted files, which were then recovered. The records do not show the cause. It is logged as a separate issue rather than fixed here (see Out of Scope).

## Owner Decisions

1. 2026-12-22: Specification approved.
2. 2026-12-22: Browser path for UX review is Option A (configure the browser tools; readiness check detects and prints opt-in setup; LIMITED until configured). UX Designer stays tool-enforced read-only; no shell fallback.
3. 2026-12-22: Plan approved. Fixtures neutralise Lyniq-specific wording (D1 Option B). US-001 and US-002 are High risk tier (D2).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Risk-based verification during Engineering (Priority: P1)

In an application repository with an updated Factory, Engineer runs fast, focused checks for the code being changed while implementing. It runs the broader verification required by the project and story once, when the coherent story implementation is complete. During remediation it runs only the affected checks, plus whatever broader checks the change, an earlier failure or the risk justifies. It investigates a failure before rerunning the same command, and runs expensive suites one at a time unless the project says otherwise. Lead's assignments state the verification scope instead of asking for "all suites" by default.

**Why this priority**: Automated checks took 58% of US-001's wall clock. This is the largest measured cost, and the instructions behind it can be corrected directly.

**Independent Test**: Read the updated Engineer, QA, Lead and shared-policy instructions for both providers against the scenarios below. Then give the instructions representative implementation, remediation and readiness assignments in an installed disposable copy of `test-app/`, and inspect which checks Engineer chooses and why.

**Acceptance Scenarios**:

1. **Given** Engineer is part-way through a story, or Lead split the story into several Engineer parts, **When** a part completes, **Then** Engineer runs focused checks for that part and does not treat the part as a reason to run every full suite, unless the project's own rules require it.
2. **Given** the final part of a coherent story implementation, **When** Engineer hands off, **Then** the broader verification the project and story require has run against the delivered tree, including required integration, regression and E2E checks, and the handoff says which checks ran on which tree.
3. **Given** a remediation, **Then** Engineer runs the affected tests and relevant regression coverage, and runs broader suites only when the change, an earlier failure or the risk justifies it. It says which of these applied.
4. **Given** a failing check, **When** nothing has changed since it failed, **Then** Engineer investigates or narrows the run, for example to the failing file or test, instead of rerunning the same command.
5. **Given** several expensive suites, **Then** Engineer runs them one at a time by default, unless the project's configuration states that parallel runs are safe.
6. **Given** QA receives current Engineer evidence for the same tree, **Then** QA concentrates on acceptance scenarios, and reruns broad suites only when it doubts the evidence, the tree changed, or the project requires it.
7. **Given** an application constitution or project rule that requires stronger checks, **Then** that rule prevails. Nothing in the Factory guidance limits how often a full suite may run.
8. **Given** a story at readiness, **Then** no required check result is older than the last code change it covers.

---

### User Story 2 - First-pass completeness, finding triage and targeted re-verification (Priority: P2)

For a user-facing story, Engineer receives the acceptance-critical interaction expectations from the plan. Before its first formal handoff, it checks the applicable real user journeys, in proportion to the story. These cover navigation and browser history, validation and errors, unsaved changes and destructive confirmations, state preservation, loading, failure and recovery, keyboard and focus, and criteria about actual application behaviour. When reviewers return findings, Lead separates blocking from non-blocking findings. It sends Engineer one consolidated, bounded remediation for blocking findings only, obtains focused re-verification, and stops when the requirements and quality gates are met. Non-blocking findings are reported or deferred, and they do not trigger a cycle of their own. When a browser walkthrough is needed, Lead chooses a working execution path the first time.

**Why this priority**: It addresses the remediation loops in all three stories. These are the 11 Engineer passes and 8 reviews in US-005, the three UX FAIL rounds in US-004, and the repeated UX dispatches caused by missing browser tools.

**Independent Test**: Give Lead fixture review results that mix blocking and low or optional findings, and check its triage, its remediation assignment and its stopping decision. Give Engineer a representative user-facing assignment, and check that the interaction expectations it is given are exercised before handoff. Simulate missing browser tools, and check the path Lead chooses.

**Acceptance Scenarios**:

1. **Given** a finding that shows an unmet approved criterion, a functional defect, an introduced regression, or a material security, data-integrity or reliability problem, **Then** Lead treats it as blocking and has it corrected before readiness.
2. **Given** only cosmetic, polish, optional-refactor, beyond-scope or low-priority findings, including findings in newly introduced code, **Then** Lead does not start a remediation cycle for them. It records them as deferred or optional in the story records and lists them at the checkpoint.
3. **Given** blocking findings from QA, Code Review and UX, **Then** Lead consolidates them into one coherent remediation assignment. It may include small, in-scope non-blocking items in the files already being changed.
4. **Given** a reviewer verdict of PASS WITH FINDINGS that contains a substantive defect, **Then** Lead still treats that finding as blocking. The verdict label never decides triage.
5. **Given** a re-review that returns only new non-blocking suggestions, **Then** Lead stops iterating and proceeds to readiness.
6. **Given** a user-facing story, **Then** the plan's UX design states the acceptance-critical interaction expectations, Lead passes them in the Engineer assignment, and Engineer reports which ones it exercised in the running application or through browser tests before handoff, and which it did not.
7. **Given** a trivial interface change, **Then** the expectations stay proportionate, and no fixed checklist or extra QA step is imposed.
8. **Given** that a UX review needs a browser, **When** the UX Designer's browser tools are unavailable in this environment, **Then** Lead detects this before dispatching and uses the path decided in FR-016, instead of dispatching a review that will come back LIMITED.
9. **Given** remediation of UX findings, **Then** the UX re-verification covers the affected tasks, and the UX Designer separates major usability failures from optional enhancements.

---

### User Story 3 - Multi-story Factory Retro (Priority: P3)

The owner runs `/factory-retro`, optionally naming story records or repositories. The retro finds the available story execution reports and event records, reads them, and compares the stories. It answers seven questions: what is slowing the Factory down, what the evidence is, whether the problem recurs, which part of the Factory should change, what specific change to make, what improvement to expect, and how to verify the change. It produces ranked recommendations aimed at specific agents, skills, policies or tools.

**Why this priority**: The owner wants a dependable diagnostic tool for future stories. It is also how this feature's effect will be judged.

**Independent Test**: Run the improved retro on the three supplied Lyniq Studio records, read-only from that repository, and check its findings against the Evidence Baseline.

**Acceptance Scenarios**:

1. **Given** no arguments, **Then** the retro discovers the story records in the current repository and states which ones it read. **Given** named paths, **Then** it reads those as well. It reads records outside the repository without writing to them.
2. **Given** several records, **Then** the report compares the stories and quantifies Engineering, QA, review and UX passes, remediation cycles and reasons, check time by class, full-suite and E2E frequency, reruns on unchanged trees, repeated failures, delegation failures, owner interventions and waiting.
3. **Given** review outcomes recorded in events or story records, **Then** the retro assesses whether the remediated findings were blocking or optional, and labels that assessment as inferred.
4. **Given** instrumentation gaps, such as no check runs recorded, an interrupted interval or a class mismatch, **Then** the retro reports them as instrumentation findings, separately from execution inefficiencies.
5. **Given** each material finding, **Then** the report gives its priority, the evidence and source story, the observed impact, the likely root cause with its uncertainty, the corrective action, the target agent, skill, policy or tool, and a measurable outcome. Recommendations are ranked by expected impact, confidence, implementation cost and regression risk.
6. **Given** a recommendation, **Then** it names the specific instruction or behaviour to change. Generic advice is not acceptable.
7. **Given** any run, **Then** the retro modifies no agent, skill, policy or application file. Its only write is the new report.

---

### User Story 4 - Analytics accuracy corrections (Priority: P4)

Execution reports separate the kinds of time they measure:

- measured active time;
- dispatch-to-return elapsed time;
- waiting and interruption time;
- cumulative check time;
- concurrency;
- unknown time.

Reports classify the scope of a check consistently, disclose missing check telemetry, flag a failing command that was rerun on unchanged code, and explain how the cycle and dispatch counts relate.

**Why this priority**: These corrections make the retro's and the owner's comparisons trustworthy. They are targeted fixes, not a redesign.

**Independent Test**: Regenerate reports from the three supplied event records, copied into fixtures, and from planted fixtures, and compare them with expected values.

**Acceptance Scenarios**:

1. **Given** a specialist interval that includes a recorded interruption (usage limit, session end or resume), **Then** the report shows it as elapsed time with interruption. It does not count it as active time, and it states that the active portion is unknown unless it was measured.
2. **Given** an unusually long interval with no interruption marker, **Then** the report flags it as possibly including waiting, and leaves the value unchanged.
3. **Given** the same command recorded under different declared classes, or a whole-suite command recorded as focused, **Then** the report classifies it consistently and discloses the declared class.
4. **Given** returns that report test results but no recorded check runs, **Then** the report states that check telemetry is missing, and does not report zero test time.
5. **Given** a failing check rerun on an unchanged tree, **Then** the report flags it with the evidence. This flag already exists and must stay correct.
6. **Given** cycles and remediation dispatches with different counts, **Then** the report explains the difference, for example a tooling-failure cycle with no Engineer dispatch.
7. **Given** older event records, **Then** reports still generate, and any value the records cannot support is unknown.

---

### Edge Cases

- **Project requires a full suite on every change** (constitution or project rule): the project rule wins, and the guidance does not argue with it.
- **Flaky test**: one deliberate rerun to establish flakiness is legitimate. Further identical reruns on an unchanged tree are not.
- **High-risk story** (security, data integrity, destructive actions): broader verification during remediation is justified, and the guidance says so.
- **Reviewer gives no severity**: Lead classifies the finding itself, from its content against the approved criteria. When genuinely unsure, it treats the finding as blocking.
- **Owner explicitly asks for a non-blocking improvement**: it becomes an authorised refinement under the existing refinement rule.
- **No browser tooling at all**: the existing LIMITED rule applies, and this is disclosed. No source-only "walkthrough" is claimed.
- **Retro given a record from another repository**: read only, and nothing is written there.
- **Retro given one story**: it still runs, and states that recurrence cannot be assessed.
- **Event records with unrecognised event types or fields**: they are ignored and counted as a limitation.
- **Older installation**: it works as before until it is refreshed.

## Requirements *(mandatory)*

### Testing efficiency (US-001)

- **FR-001**: Engineer instructions for both providers MUST state a staged verification approach. While implementing, Engineer runs focused checks for the changed code after meaningful changes. At completion of the coherent story, it runs the broader verification the project and story require. During remediation, it runs affected checks and regression coverage, with broader suites when the change, an earlier failure or the risk justifies them. At readiness, it has current results for every required check.
- **FR-002**: Engineer instructions MUST say to investigate or narrow a failing check before rerunning it unchanged. By default, run expensive suites sequentially, not in parallel, unless the project states otherwise.
- **FR-003**: Engineer handoffs MUST state which checks ran, on what state of the code, and why any broader suite was or was not run.
- **FR-004**: Lead instructions MUST tell Lead to state the verification scope in Engineer assignments, and not to request every suite by default. Intermediate Engineer parts of one story are treated as intermediate.
- **FR-005**: QA instructions MUST allow QA to rely on current Engineer evidence for the same tree for broad suites, while QA independently verifies the acceptance scenarios and anything it doubts.
- **FR-006**: No instruction may cap how often a full suite runs, remove required checks, or override stronger application or project testing rules.

### First-pass quality, triage and UX verification (US-002)

- **FR-007**: Engineer instructions MUST require proportionate interaction checks for user-facing work before the first formal handoff, covering whichever of these apply: navigation and browser history, validation and error handling, unsaved changes and destructive confirmations, state preservation, loading, failure and recovery, keyboard and focus, and behavioural acceptance criteria. The checks use the existing test and browser capabilities. They add no QA step inside Engineering and no fixed checklist for trivial changes.
- **FR-008**: The UX design skill MUST return a short list of acceptance-critical interaction expectations. Lead MUST record that list in the plan and pass it to Engineer.
- **FR-009**: Reviewer instructions (QA, Code Review, UX) MUST label each finding as blocking or non-blocking, with a one-line reason tied to the approved criteria, the risk or the defect.
- **FR-010**: Lead's triage MUST use both severity and origin. Blocking findings are unmet approved criteria, functional defects, introduced regressions, material security, data-integrity or reliability problems, and anything else that prevents acceptance. Non-blocking findings are cosmetic issues, polish, optional refactors, beyond-scope suggestions and low-priority issues. A non-blocking finding never starts a remediation cycle on its own. Low severity in newly introduced code does not make a finding blocking.
- **FR-011**: Lead MUST consolidate blocking findings into one bounded remediation. It may include small, in-scope non-blocking items only in files that the remediation is already changing. Lead MUST stop iterating once the requirements and quality gates are met.
- **FR-012**: Non-blocking findings that were not addressed MUST be recorded in the story's existing `summary.md` as deferred or optional, and listed at the checkpoint. Nothing is discarded silently, and a reviewer's verdict label never overrides a substantive defect.
- **FR-013**: UX re-verification after remediation MUST cover the affected tasks. UX findings MUST separate major usability failures from optional enhancements.
- **FR-014**: Lead MUST confirm, before dispatching a browser-dependent UX review, that a supported browser path is available. It MUST NOT dispatch a review that predictably returns LIMITED because tools are missing.
- **FR-015**: The readiness check MUST report whether the browser tooling the UX Designer declares is configured for each provider. Configuration remains the owner's choice.
- **FR-016**: When the UX Designer's browser tools are unavailable, Lead MUST NOT substitute another agent with shell access. It tells the owner once that the browser tooling is missing, points to the readiness check's opt-in setup, and runs the review as LIMITED with that cause disclosed, which remains an acceptable limitation under the existing readiness rule (owner decision 2, Option A).

### Factory Retro (US-003)

- **FR-017**: `/factory-retro` MUST remain manually invoked, read-only except for its new report, and evidence-based. It MUST need no database, dashboard, telemetry server or transcript.
- **FR-018**: The retro MUST discover the story records in the current repository and accept named records or repositories. It MUST read the reports and their event records, and it may use the analytics script's read-only summary.
- **FR-019**: The retro MUST compare stories, distinguish recurring problems from one-off problems, and separate instrumentation problems from execution inefficiencies.
- **FR-020**: The retro report MUST answer the brief's seven questions. For each material finding, it gives the priority, the evidence and source story, the impact, the likely root cause with its uncertainty, the corrective action, the target agent, skill, policy or tool, and a measurable outcome. Recommendations are ranked by impact, confidence, cost and regression risk.
- **FR-021**: The retro MUST keep its existing safeguards: no invented values, unknown values stay unknown, potentially redundant checks are candidates rather than confirmed waste, and recommendations are not authorisation to act.

### Analytics accuracy (US-004)

- **FR-022**: The recorder MUST let Lead mark a return as interrupted, with a reason such as usage limit or session end. Reports MUST then show the elapsed time and the interruption separately from active time.
- **FR-023**: Reports MUST label each duration as measured active time, dispatch-to-return elapsed time, waiting or interruption time, cumulative check time, concurrent time, or unknown. Intervals that are unusually long and unmarked are flagged, not altered.
- **FR-024**: Reports MUST derive a consistent scope for check commands. The scope is whole-suite when a suite script or runner runs without targets, and targeted otherwise. The declared class is still shown, and any disagreement is disclosed. Reports MUST NOT reclassify silently in a way that hides the declared value.
- **FR-025**: Reports MUST state that check telemetry is missing when a story has specialist returns but no recorded runs, and MUST NOT present this as zero check time.
- **FR-026**: Reports MUST explain the difference between remediation cycles and remediation dispatches, and flag a recorded purpose that conflicts with the sequence of events, for example a re-review recorded as `initial`.
- **FR-027**: The corrections MUST be backwards compatible with existing event records. No new storage, service or redesign is introduced.

### Distribution and preservation (all stories)

- **FR-028**: All changes MUST be made in the authoritative installable assets for both Claude Code and GitHub Copilot, covering Lead, Engineer, QA, Code Review, UX Designer, the shared policy, the retro and UX skills, and the analytics script. They MUST reach applications through the existing install, refresh and readiness paths, and the generated provider files MUST stay consistent.
- **FR-029**: Install and refresh MUST NOT change application constitutions, project instructions, user settings or customized files. Stronger project quality and security rules continue to govern.
- **FR-030**: The feature MUST NOT add permanent agents, dashboards, databases, telemetry services or owner approval gates.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For both providers, the distributed Engineer, Lead, QA and shared-policy text contains no instruction that implies running every suite after each task or part. It contains the staged approach, and no full-suite frequency cap.
- **SC-002**: In representative assignment checks covering intermediate, final, remediation and readiness cases, the chosen checks match the staged approach in every case. A planted blocking defect still leads to remediation, and the required broader checks still run at completion.
- **SC-003**: Given fixture findings, Lead starts a remediation for every blocking finding and for no finding that is only non-blocking. Every deferred finding appears in the story record.
- **SC-004**: When browser tools are missing, the readiness check reports it and Lead's documented path avoids a predictable LIMITED dispatch.
- **SC-005**: Run on the three Lyniq Studio records, the retro identifies at least these findings with cited evidence: repeated broad suites per Engineer part (E2), a failing suite rerun on an unchanged tree (E5), remediation of low or optional findings (E6), UX delegation failure (E8), missing check telemetry in US-005 (E10), and the inflated 12h interval (E11). It classifies E10 and E11 as instrumentation findings and names a specific target for each recommendation.
- **SC-006**: Regenerated fixture reports show the following: the US-005 interval is shown as elapsed with interruption once marked, or flagged as possibly including waiting when it is unmarked; `npm run test:unit` gets one consistent scope; US-005 states that check telemetry is missing; and the difference between cycles and dispatches is explained.
- **SC-007**: In a disposable installed copy of `test-app/`, install and refresh deliver the updated assets for both providers. The application constitution and user settings are byte-identical before and after. The existing test suite has no new failure compared with the baseline.
- **SC-008** (post-release evaluation, not a gate for acceptance): the next three to five real application stories are compared with this baseline using the measures in the brief: time to readiness, initial Engineering time, remediation frequency and duration, passes by role, check time, full-suite and E2E frequency, defects found after the first handoff, owner interventions, first-pass acceptance and post-acceptance defects. Story size and complexity are accounted for, and no improvement is claimed without that evidence.

## Out of Scope

- New agents, dashboards, databases, telemetry servers, transcript capture, or new approval gates.
- A redesign of the analytics, the policy-distribution mechanism, or the reviewer roles.
- Changes to application constitutions, or to this repository's constitution.
- Running two Factories on the same story to manufacture a benchmark.
- The 49-file overwrite in US-005. Its cause is not shown in the records, so it is logged as a separate safety issue for investigation.
- Refreshing Lyniq Studio itself. That remains the owner's action after release; this feature only reads Lyniq's records.
- Version bump, commit, push and release, unless separately directed.

## Assumptions

- The three Lyniq records are representative but small (n = 3). Recurrence claims are limited to what they show.
- Agent compliance with instructions is probabilistic. Instruction changes are verified by text inspection and representative assignments, not by guaranteed live behaviour. The live effect is measured by SC-008.
- Risk tiers: instruction and skill changes are low risk, and recorder and report changes are medium risk. No reviewer permission changes are made (Option A).
- Lead's records already show the cause of a UX delegation failure. No other provider runtime is exercised unless the plan says so; anything not exercised is reported as unverified.
