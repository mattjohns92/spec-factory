# F012 US5 QA Evidence

**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead<br>
**Date:** 2026-12-04<br>
**Requested QA override:** `gpt-6.1-terra`; runtime model telemetry unknown

## Scope

QA assessed the US5 Stage A registry behavior, T021 profile tests, and T022-T025 source/package guidance. The approved [US5 quickstart](quickstart.md) requires independent registry checks and keeps Stage B final integration separate.

The owner selected disposable repository fixtures. The in-repository `test-app/` was neither run nor changed. The fixture findings are synthetic test data, not product issues.

## Checks and results

| Action | Expected | Actual |
|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles` | Focused US5 profile rules and packaged-content parity pass | **35 tests passed**, `OK`, exit 0. QA ran the command. The suite verifies profile text and mirror equality, not live agent behavior. |
| Inspect `f012-us5-known-issues.code-workspace` | Both disposable projects are listed as workspace roots | `repo-with-registry` and `repo-without-registry` are listed. |
| `git -C .test-workspaces/f012-us5-known-issues/repo-with-registry rev-parse --show-toplevel` and the equivalent command for `repo-without-registry` | Each fixture resolves to its own Git root | The commands returned distinct roots for the two disposable repositories, exit 0. |
| Inspect the initial recording handoff and resulting registries | Reuse the suitable existing registry; create fallback under the affected repository when none exists | The parent-observed Factory Lead result reported `repo-with-registry: KI-002` appended beside the existing seed, and `repo-without-registry: KI-001` written to its fallback registry. Current files contain those entries. |
| Inspect the separate-root Factory Lead handoff and resulting registries | Record a finding for each independent repository with repository identity | The parent-observed result reported `repo-with-registry: KI-003` and `repo-without-registry: KI-002` appended to their existing registries. Current files contain the entries with the respective repository identities. |
| Inspect the two registry files and recursively enumerate fixture registry paths | Required fields and initial Open status; no duplicate project registry or feature-local registry | Each new record includes the required fields, `Open`, and its affected repository. Exactly two `docs/known-issues.md` registry files exist in the fixture; none exists under either feature directory. |
| Inspect all referenced synthetic evidence files and `repo-with-registry/src/legacy.py` | Supporting evidence exists and does not overstate the synthetic observations | All evidence paths exist and support their fixture entries. No performance measurement or real product defect is claimed. |
| Inspect Lead, QA Engineer, and Code Reviewer instructions and T021 tests | ID-only report references, no copied issue records, no repair authority; approved exclusions retained | **Passed:** profiles and tests cover these boundaries, including all eight Code Reviewer exclusions. Recording alone neither blocks current-story work nor authorizes repair. |
| `Get-FileHash -Algorithm SHA256` for each source/package profile pair | Each managed source profile matches its packaged copy | **Passed**, exit 0. Factory Lead: `F1D92C647847860B50B341722D4165235DBBE358640D374BA585C5A0C42877B5`; QA Engineer: `AE5941F1E8F809A6D39785E56451BF15584265D76325F0EDD70E1C278C664D4D`; Code Reviewer: `4A0EAE1D9B4F0134109714F038B20053880009D5FBEC8F9AB03BDF348C123067`. |
| Inspect `test-app/` state | Test app remains untouched | No app test was run and no app file was changed by this story work. |

### Fixture issue references (IDs only)

- `repo-with-registry`: KI-002, KI-003
- `repo-without-registry`: KI-001, KI-002

These are references to synthetic fixture entries only; the full records remain in their disposable registries.

## Evidence provenance and limitations

- The parent observed two native Factory Lead task dispatches and their returned summaries. Those summaries report the initial reuse/fallback operation and the later separate-root recording pass; raw transcripts are unavailable. QA inspected the resulting files but did not independently dispatch either task.
- The initial reuse/fallback dispatch occurred before the two fixture directories had separate Git roots. The directories were subsequently initialized as independent roots, and the later multi-root pass recorded additional entries in both.
- The evidence check verifies the current fixture state and the reported native task results; it is not a recording of a raw Copilot transcript.
- The profile suite verifies instructions and packaged parity, not every possible live agent behavior.
- The QA handoff before these story artifacts existed returned **PARTIAL** solely because the report-reference check was pending.
- Stage B root-guide and cross-story integration checks remain deferred to the final phase. They were not run as part of US5 Stage A.

## Initial QA verdict before report artifacts existed

**PARTIAL pending final artifact-reference check.** The focused tests and Stage A registry checks passed within the evidence described above. After the US5 QA, review, and summary artifacts are prepared, QA must inspect them to confirm they reference issue IDs without duplicating records or authorizing repairs. This is not a failure of the profile tests.

**Inspected:** F012 spec, plan, tasks, root quickstart, US5 quickstart, T021 tests, three source profiles and packaged mirrors, and the disposable fixture.<br>
**QA changes:** None.<br>
**Runtime model telemetry:** unknown.

## Artifact-reference QA and follow-up

**Initial artifact-reference check:** QA read `qa.md`, `review.md`, `summary.md`, the US5 quickstart, and the fixture registries. It returned **PASS** for ID-only references, no copied issue records, synthetic labeling, no repair authority, deferred Stage B, and the T020 limitation. The referenced IDs were:

- `repo-with-registry`: KI-002, KI-003
- `repo-without-registry`: KI-001, KI-002

QA identified one wording ambiguity in `review.md`: it could imply the Code Reviewer had inspected the completed story reports. Factory Lead clarified that the Code Reviewer assessed profile instructions only and that the artifact check was performed by QA.

**Documentation-consistency follow-up:** QA then returned **FAIL** because `review.md` said the artifact check was recorded in this file while this file still contained only the preliminary PARTIAL. This section records that prior check and follow-up result. A final focused QA recheck is pending to confirm the correction and the complete report set.

**Status-wording recheck:** QA returned **FAIL** because `review.md` still described the final recheck as recorded, and `summary.md` called the current QA status preliminary PARTIAL without mentioning the later documentation-consistency failure. Factory Lead corrected both statements; this final focused recheck is pending.

## Final artifact-reference recheck

**Verifier:** QA Engineer<br>
**Action:** Read the final US5 QA, review, summary, and quickstart artifacts; compared referenced IDs with both fixture registries; searched for status, provenance, scope, and repair-authority wording.

| Expected | Actual |
|---|---|
| Current chronology distinguishes the initial PARTIAL, artifact-reference PASS, both follow-up FAILs, Lead corrections, and the final check | **Passed.** Reports describe the chronology consistently and do not claim this final check before it occurred. |
| Issue references match the fixture registries and do not duplicate records | **Passed.** The reports cite `repo-with-registry: KI-002, KI-003` and `repo-without-registry: KI-001, KI-002`; no descriptions, severity, evidence, or full records are copied. |
| Fixture entries are labeled synthetic and do not grant repair authority | **Passed.** All reports identify the references as synthetic and preserve the no-repair boundary. |
| Stage B and T020 remain outstanding | **Passed.** Stage B is deferred and T020 remains open with its accepted US4 limitation. |

**Final artifact-reference verdict: PASS.** This documentation-only check did not rerun code tests or Stage B. At the time QA inspected the reports, T026 was still open; Factory Lead marked it complete after receiving this handoff. No files were edited by QA.

## Final QA verdict

**PASS for F012 US5 T026 Stage A and artifact-reference checks, with the provenance limitations above.** The focused profile suite and required Stage A outcomes passed; the report-reference condition is now verified. Stage B remains separate and incomplete.

## Phase 8 integration assessment

These are parent-run checks reported for T027 and T028 after the owner accepted the US5 checkpoint. QA assessed the recorded results and did not rerun the suites.

| Action | Expected | Actual |
|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles tests.unit.test_installer tests.unit.test_readiness_check tests.unit.test_specialist_models tests.unit.test_refresh tests.unit.test_public_package tests.unit.test_public_cli` | Required unit/profile regressions pass | **96 tests**, `OK`, exit 0; completed in 321.380s. |
| `python -B -m unittest tests.integration.test_install_workflow tests.integration.test_refresh_workflow tests.integration.test_public_distribution` | Install, refresh, and public-distribution regressions pass | **427 tests**, `OK (skipped=6)`, exit 0; completed in 247.114s. |
| Inspect the environment and root quickstart prerequisites for T029 | A live authorized Copilot Chat session is available at a disposable project root | **Initially blocked / not performed:** no evidence of an authenticated VS Code Copilot Chat session at that root, working Spec Kit Copilot integration, or discoverable profiles. No simulated delegation was substituted. See the dated fixture update below. |

During T028, a child process printed `error: --root must be an existing directory: C:\Users\matt\AppData\Local\Temp\tmpy8wuh371\checkout\missing`; the suite still exited 0. QA confirmed the implementation emits this diagnostic for a missing root, but could not attribute this exact line to a specific test. The six skipped tests' reasons were not independently inspected.

At this initial assessment, T027 and T028 passed based on parent-run outputs. T029, the native one-story delegation, and final Stage B/root-guide integration remained incomplete. The root guide could not be reported complete.

## T029 disposable test-app update

On 2026-12-04, the owner supplied an F015 US2 checkpoint reporting that the native Engineer handoff was run in `.test-workspaces/f012-t029-test-app/`. At the time this update was written, the checkpoint had not yet been accepted. The owner-provided checkpoint and the fixture's `stories/us-002/qa.md`, `review.md`, and `summary.md` report US2 ready for owner decision, with US3 unstarted.

The parent verified the fixture's actual source/test diff and reran:

| Command or action | Expected | Actual |
|---|---|---|
| From `.test-workspaces/f012-t029-test-app/`, `python -B -m unittest tests.unit.test_test_app` | Eight focused tests pass | **PASS:** 8 tests, `OK`, exit 0. |
| From the fixture root, `git diff --check` | No whitespace errors | **PASS:** exit 0, no output. |
| Inspect the fixture's unstaged source/test diff against its staged US1 baseline | US2 positional-input behavior only; no US3 batch output | **Observed:** `test-app/app.py` implements one-argument display and multi-argument rejection; `tests/unit/test_test_app.py` adds three-argument rejection coverage. The app/test diff is 25 insertions and 12 deletions. |

The owner-reported checkpoint states QA and Code Review passed; their fixture reports were inspected. Raw native task assignment and direct evidence of authenticated-session and profile discovery were not available to this session, so native dispatch remains owner-reported rather than independently observed here. The owner accepted the F015 US2 checkpoint on 2026-12-04 at 14:42 (+10:30). No US3 work was started, and US3 remains outside the T029 replay scope.

The owner waived the separate automatic-continuation check on 2026-12-04 at 16:19 (+10:30), after initially selecting it for a separate run. It was not performed and remains unverified, not passed.

## Final Stage B QA reassessment

**Verdict: PARTIAL.** The available test-app fixture and cross-story evidence supports the bounded behaviors below, but does not establish a complete T029/root-guide pass. The actual native assignment and authentication telemetry were unavailable to QA. Code Review later returned PASS for the staged diff snapshot with no residual findings, but that review did not supply the missing native-session evidence or establish a complete live root-guide run.

| Action | Expected | Actual |
|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles tests.unit.test_constitution_governance tests.unit.test_test_app` | Focused F012/F015 regressions pass | **PASS:** 83 tests, `OK`, exit 0. |
| `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles` | Test-app and profile coverage pass | **PASS:** 43 tests, `OK`, exit 0. |
| F012 US3 fixture story subset | In-scope pricing cases pass | **PASS:** 7 tests, exit 0. |
| F012 US3 fixture full test discovery | No unrelated fixture regression | **FAIL:** 8 tests ran; the documented unrelated DEMO-001 baseline failure remained. US3 QA remains PARTIAL because the intermediate faulty snapshot and uncertain-origin file hash were not retained; the owner accepted this evidence limitation. |
| Four managed agent source/package profile pairs | Each packaged profile matches its source | **PASS:** all four SHA-256 pairs matched. |
| `git diff --cached --check` after staging | No whitespace errors in the PR patch | **PASS** after converting Markdown hard-break trailing spaces to explicit `<br>` tags. |

T027 (96 unit tests) and T028 (427 integration tests, 6 skipped) remain parent-reported passing runs; QA did not rerun them. The T028 missing-root diagnostic could not be attributed to an exact test, and skip reasons were not independently inspected. The test-app fixture's eight tests and diff check passed in the prior parent verification. F015 US2 was owner-accepted, but the raw native dispatch and authentication evidence remain unavailable to this QA. The owner-waived automatic-continuation check was not run. T029 remains open / partial and must not be reported as fully verified.
