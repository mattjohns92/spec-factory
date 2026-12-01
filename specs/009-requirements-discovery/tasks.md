---
description: "Tasks for Requirements Discovery and Scope Control"
---

# Tasks: Requirements Discovery and Scope Control

**Input**: [spec.md](./spec.md), [plan.md](./plan.md), [research.md](./research.md), [data-model.md](./data-model.md), [discovery contract](./contracts/discovery.md), [quickstart.md](./quickstart.md)

**Approval**: The owner approved the specification and plan on 2026-12-01.

Tasks are grouped by acceptance concern for traceability, not for story-by-story delivery. Implement and verify the feature as one coordinated change.

## Phase 1: Setup

- [X] T001 Confirm the worktree baseline and existing skill, packaging and installer conventions in `.github/skills/factory-handoff/SKILL.md`, `src/specfactory/bundle.py`, `scripts/check_factory_readiness.py`, and `pyproject.toml`.

## Phase 2: Foundational

- [X] T002 Create the discoverable, explicitly invocable skill skeleton and embed pinned upstream provenance and the full MIT notice in `.github/skills/requirements-discovery/SKILL.md`.

## Phase 3: User Story 1 — Discover a focused feature (P1)

**Independent test**: For the vague sports-betting research request, inspect the interview, recommendations, confirmed scope and specification ordering.

- [X] T003 [US1] Implement dependency-aware interview rounds, significant-decision options, recommendations and rationale, material stopping criteria, eight-category scope summary, and confirmation-before-specification in `.github/skills/requirements-discovery/SKILL.md`.
- [X] T004 [US1] Integrate proportionate skill selection, scope confirmation and the unchanged specification/plan gates into `.github/agents/factory-lead.agent.md`.
- [X] T005 [US1] Add focused discovery and workflow guidance assertions in `tests/unit/test_agent_profiles.py` or a directly relevant new test module, including the vague request and confirmation ordering where behavior can actually be observed.

## Phase 4: User Story 2 — Keep optional ideas out of scope (P1)

**Independent test**: Decline historical tracking and inspect the resulting specification and specialist handoffs for explicit exclusion and no required tracking.

- [X] T006 [US2] Add requested, approved, safeguard, deferred, excluded and unresolved classifications and prohibit unapproved optional additions in `.github/skills/requirements-discovery/SKILL.md`.
- [X] T007 [US2] Preserve confirmed scope and exclusions in downstream assignments and flag new optional additions for owner decisions in `.github/skills/factory-handoff/SKILL.md` and `.github/agents/factory-lead.agent.md`.
- [X] T008 [US2] Add relevant scope-handoff and declined-recommendation verification in `tests/unit/test_agent_profiles.py` or a directly relevant new test module; distinguish structural checks from observed agent behavior.

## Phase 5: User Story 3 — Keep the process proportionate (P1)

**Independent test**: Evaluate a vehicle-delete confirmation request and an external-API-credentials request for short, proportionate discovery and safeguards.

- [X] T009 [US3] Ensure `.github/skills/requirements-discovery/SKILL.md` and `.github/agents/factory-lead.agent.md` avoid unnecessary interviews, explain proportionate safeguards and avoid repeated approval of ordinary details.
- [X] T010 [US3] Add focused guidance checks for the small-change and credential scenarios in `tests/unit/test_agent_profiles.py` or a directly relevant new test module; record any unavailable live scenarios in `specs/009-requirements-discovery/quickstart.md` or the handoff.

## Phase 6: User Story 4 — Reusable installed skill (P2)

**Independent test**: Inspect a fresh single-project and workspace installation and wheel/sdist for the skill and MIT notice; observe live discovery where available.

- [X] T011 [US4] Add the skill to managed files and bundle inventories in `scripts/check_factory_readiness.py` and `src/specfactory/bundle.py`, synchronize bundled assets under `src/specfactory/assets/`, and update wheel and sdist allowlists in `pyproject.toml`.
- [X] T012 [US4] Update exact membership, parity, fingerprint, conflict and fresh-install coverage in `tests/unit/test_public_package.py`, `tests/unit/test_installer.py`, `tests/unit/test_readiness_check.py`, `tests/integration/test_install_workflow.py`, and `tests/integration/test_public_distribution.py` as applicable.
- [X] T013 [US4] Describe discovery, explicit invocation and scope confirmation concisely in `README.md`, without promising deterministic behavior or automatic upgrades.

## Phase 7: Verification and Review

- [X] T014 Run the focused tests and relevant regression commands in `specs/009-requirements-discovery/quickstart.md`; report actual results, skips and limitations.
- [X] T015 Have QA verify the actual feature and four acceptance scenarios against `specs/009-requirements-discovery/spec.md` and `specs/009-requirements-discovery/quickstart.md`, explicitly distinguishing native sessions from simulation or static checks.
- [X] T016 Have Code Reviewer review the actual final change against `specs/009-requirements-discovery/spec.md` and `specs/009-requirements-discovery/plan.md`; address findings and obtain focused re-review if reviewed code changes.
- [X] T017 Summarize actual changes, checks, review evidence and unresolved risks for owner acceptance in the final handoff, using `specs/009-requirements-discovery/tasks.md` to record completed work.

## Dependencies and execution

- T001 precedes T002; T002 precedes the skill work in T003, T006 and T009.
- T004 and T007 share the lead profile; T003, T006 and T009 share the skill. Coordinate edits rather than running these tasks concurrently.
- T011 follows the final skill and guidance edits; T012 follows the managed asset design. T005, T008 and T010 may be combined coherently.
- T014 follows implementation and tests. T015 and T016 can run independently against the completed change. T017 follows QA and review, including any required fixes and focused re-review.
- The four user-story checks are independently assessable, but this feature is delivered and accepted as a single coordinated change. No intermediate release or story-by-story approval is required.

## Verification Status (2026-12-01)

- The Engineer reported 301 passing checks and seven skips in the focused regression command with real Specify excluded from `PATH`; the discovery module passed four tests separately. The updated distribution suite passed 56 tests with no skips, including packaged-wheel workspace installation with simulated prerequisites.
- QA independently ran structural, readiness and offline archive checks, and inspected the final workspace test. The Code Reviewer inspected the final change and reported no additional product-code findings after focused re-review.
- A later real Spec Kit installation run reported 16 tests passed with no skips. After the final guidance revision, `python -m unittest tests.unit.test_requirements_discovery tests.unit.test_agent_profiles tests.unit.test_public_package` ran 62 tests successfully without skips. A broader run immediately before that revision ran 307 tests with six skips.
- Native Factory Lead exercises used fictional owner replies. The vague-feature and credentials exercises reported invoking the skill and produced confirmation summaries; the declined-history exercise produced a response-only draft specification and proposed handoff summaries excluding history. The final small-change replay asked one bounded question and did not ask for discovery scope confirmation after the answer. An earlier replay did add an unnecessary confirmation step, prompting the routing correction. Explicit skill loading also succeeded in the main session.
- A later synthetic disposable project used the real Spec Kit workflow to create a draft specification. QA inspected it and verified that it excluded historical report tracking and external providers. Factory Lead reported actual read-only Architect and Engineer handoffs preserving the exclusion; those handoffs preceded the last fictional CSV-format clarification. No product implementation or approval was implied.
- A persistent new project at `C:\Users\matt\OneDrive\Desktop\Apps\test-project` was initialized with Spec Kit and installed from a local wheel. A real installed Copilot session automatically loaded discovery, but initially promoted unaccepted suggestions and session-only restrictions into product scope. Guidance was corrected and the newly installed managed files and their manifest fingerprints were refreshed. A fresh installed-session replay retained declined history, did not promote optional recommendations, and kept session restrictions separate from product scope. Its first round asked five questions, exceeding the preferred 2–4. A separate installed session explicitly invoked `/requirements-discovery` and discussed proportionate API credential safeguards.
- After the scope fix, 64 focused tests and all 56 offline distribution tests passed. A final offline wheel's three changed guidance assets matched the source and installed copies. The installed readiness check verified the managed manifest and both skills. A focused Code Reviewer reported no actionable findings.
- QA independently checked source/bundle/installed parity, installed manifest and profiles, and focused tests, but received the live conversations and specialist handoffs as reports rather than observing all of them. The exercises are behavioral evidence, not proof of deterministic enforcement. T015 remains open for independent end-to-end verification.
- On 2026-12-01, the owner reported that the real Factory Lead discovery conversation was useful and accepted the feature. This does not close T015 or imply independent end-to-end QA, a commit, or a release.
- The final offline `0.2.1` candidate passed the complete suite: 574 tests, seven skipped. A targeted rerun identified the seven skips as Windows symlink tests requiring a privilege unavailable to this account. The final wheel and sdist matched the exact archive allowlists, included the upstream MIT notice, and rebuilt the same wheel from the sdist outside the checkout.
- Candidate SHA-256: wheel `736d9313a3eab20b492a73425ecf56b71cc0cbe07ce64dfbf62cdb67449a2131`; sdist `6a87589b93c33221a3a47012fa9377f43e353855d727974481d5901a7152d447`. The build used Python 3.11.0, uv 0.12.13, Git 2.43.0.windows.1 and Specify 1.0.6. A focused reviewer found no actionable issues in the final version metadata and exclusion guidance; artifact and full-suite results were not available during that review.
- In an independent disposable-project test, QA installed the final wheel and observed discovery, a scope summary excluding declined history, and explicit fictional scope confirmation. Spec Kit was invoked, but the native CLI denied a directory-creation shell request; no draft or downstream handoff resulted from that attempt. QA stopped rather than bypassing the denial. T015 remains open; manual prompting and earlier reported handoffs do not establish an independently observed end-to-end workflow.
- The owner subsequently authorized creating the required directories and draft in the disposable project. QA found that the documented native shell permission is command-scoped rather than path-scoped, so it could not enforce the narrower directory limit; it did not retry or grant broader permission without further approval.
- The owner then approved command-scoped `New-Item` permission for the QA session, with the disposable-project restriction understood as instructional. QA resumed the session, but the CLI stopped at its 30-credit ceiling (reported 30.11/30) before producing a model response; no draft or handoffs were created. QA did not increase the ceiling or retry.
- After the owner approved a 60-credit session ceiling, QA observed the installed wheel create and inspected the fictional draft. The draft retained the declined-history exclusion and unresolved CSV decisions, but added an unrequested measurable target of 10,000 rows in under five seconds. This is a scope-control finding requiring correction and retest, not an accepted requirement. The session reported 37.31/60 credits; no handoffs were performed because native delegation was not exposed.
- Guidance was corrected to prevent unapproved quantitative targets from becoming confirmed requirements, and a focused reviewer found no actionable issues. The `0.2.2` wheel and sdist matched exact allowlists and included the MIT notice; the sdist rebuilt the identical wheel without the checkout. Their SHA-256 hashes are `23d6bb01cae62cfbd081a580a9dde78c4e44d3fbfe669976048a3c9888b1a12e` and `8479d649b52cafea45089fc7165346d17a26fd8823b00d60e4f0ae7d2403e061`, respectively.
- QA installed the `0.2.2` wheel in a new disposable project and verified installed guidance byte-for-byte against the wheel. The planned live retest could not start: the CLI rejected a 20-credit cap because new sessions require at least 30, which exceeds the remaining budget under QA's conservative 60-credit aggregate ceiling. No model turn occurred and T015 remains open.
- The first `0.2.2` full-suite run completed 575 tests with seven skips and one failure: a source-directory snapshot changed because a `.git/objects` file appeared during concurrent work. The distribution module then passed all 56 tests when rerun separately. A subsequent full-suite rerun passed: 575 tests, seven skips. The seven skipped symlink tests require Windows privileges unavailable to this account.
- With the owner's additional 30-credit authorization, QA observed the installed `0.2.2` wheel conduct fictional discovery, receive explicit fictional scope confirmation, and create a real Spec Kit draft. QA inspected the draft: declined history remained excluded, unresolved decisions stayed visible, and the previous invented performance target did not recur. The session reported 18.49/30 credits. The test prompts manually requested the draft, and no specialist handoffs occurred in that CLI session; QA left T015 open.
- A separate, manually initiated Factory Lead follow-up derived read-only Architect and Engineer handoffs from that draft. QA inspected the reported assignments and responses: both preserved the exclusions and unresolved decisions. QA could not independently inspect the specialist runtime records or verify enforcement of their read-only limits, and this was not automatic delegation by the installed CLI session.
- QA considers T015 complete as a bounded verification assessment, not an unqualified end-to-end acceptance pass. Earlier live exercises covered the other scenarios, but not every scenario was rerun on the final wheel; the final declined-history test supplied the decline rather than observing a fresh recommendation and rejection. Instructions are nondeterministic, and the earlier small-change replay suggested possible future reuse for an excluded view. Owner acceptance and publication remain separate decisions.
- A source-installed small-change replay suggested making a dialog reusable for a previously excluded future view. The exclusion remained explicit, but the suggestion is an observed scope-control risk; these instructions guide agent behavior and do not guarantee compliance.
