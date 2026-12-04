# F012 US4 QA Evidence

**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead<br>
**Date:** 2026-12-04<br>
**Requested QA override:** `gpt-6.1-terra`; runtime model telemetry unknown

## Scope

QA assessed the US4 Factory Lead checkpoint and progression guidance, focused profile tests, and the repository-local `test-app/` probe. The user selected option 1 to proceed with approved F012 US4, including support for the feature's run-local automatic-continuation mode. This authorizes implementing the mode; it is not an explicit selection to enable it for this feature run. No current-run auto selection is established.

The approved US4 guide is [quickstart.md](quickstart.md). No source changes were made to `test-app/app.py`.

## Test-first and implementation sequence

Engineer added the five US4 profile assertions before changing the profile. `python -B -m unittest tests.unit.test_story_delivery_profiles` then ran 29 tests: 24 passed and the five new US4 assertions failed as expected, exit 1. The pre-US4 suite had 26 passing tests.

After T018/T019, Engineer ran the same command: **29 tests passed**, exit 0. Initial QA also ran it and reported **29 passed**, exit 0. Code Review identified two low-priority false-positive risks in broad paragraph matching. Engineer narrowed the default, automatic, and blocked checkpoint assertions to their specific paragraphs. QA reran the suite after that correction:

| Action | Expected | Actual |
|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles` | Profile instructions and packaged-content parity pass | **29 tests passed**, `OK`, exit 0 |
| Inspect US4 tests and source/profile instructions | Assertions and instructions are aligned to the US4 rules | Current tests isolate the default, automatic, and blocked paragraphs; the profile describes the same gates |

The profile suite verifies instruction text and packaged parity; it does not prove live agent behavior.

## Manual and package checks

| Action | Expected | Actual |
|---|---|---|
| `python .\test-app\app.py "US4 checkpoint QA probe"` | Repository-local app prints the supplied task | `Task: US4 checkpoint QA probe`, exit 0 |
| Compare Factory Lead source and packaged mirror | Files are identical | QA measured SHA-256 `6291F159D4363DC93A2723DD4C5047F3BD7727A87752AE3ADDFA624C76D521B0` for both; byte comparison `True`, exit 0 |
| `git --no-pager diff --check -- .gitignore .github/agents/factory-lead.agent.md src/specfactory/assets/.github/agents/factory-lead.agent.md tests/unit/test_story_delivery_profiles.py` | No tracked diff whitespace errors | Exit 0; the untracked test file is not covered by Git's diff check |
| Lead's `Select-String -Path 'tests\unit\test_story_delivery_profiles.py' -Pattern '[\t ]+$'` check | No trailing whitespace in untracked tests | No matches, exit 0 |

The app probe verifies only that the repository-local app ran; it is not evidence of checkpoint progression. A prior handoff transcribed the measured hash without its final `0`; the value above is the exact hash reported by QA's direct comparison.

## Checkpoint and progression evidence

- The previous US3 checkpoint had QA **PARTIAL** and was reported as blocked. Factory Lead requested explicit owner acceptance. The owner replied, “yes i do, lets move on to us4.” The US3 summary was updated to record that acceptance. This demonstrates the manual/default path and a response to incomplete evidence; it does not demonstrate automatic continuation.
- The US4 source profile explicitly defaults to owner acceptance. No automatic-continuation mode was selected for this feature run.
- **Not exercised:** the guide's separate clean run with explicit automatic-continuation selection, including its continuation to the next story.
- **Not exercised at QA time:** the final US4 checkpoint. It must be prepared and presented after the QA and review findings are recorded; the owner-acceptance pause will then be observed.
- The blocked-evidence case is represented by the prior US3 partial QA checkpoint and the observed request for owner acceptance. It is not a live auto-selected blocked-run test.

## Final QA verdict

**PARTIAL.** The focused profile tests, source/package comparison, and app probe passed. The separate auto-selected progression run is a required guide outcome but was not run; the final US4 checkpoint also remained to be prepared and presented at the time of this QA handoff. No US4 implementation defect was established.

The missing run-local selection is a verification limitation, not permission to assume automatic mode. A feature approval, the option-1 scope decision, or an instruction to implement US4 does not select it.

**Inspected:** F012 spec, plan, tasks, root quickstart, US4 quickstart, US3 summary, source and packaged Factory Lead profiles, US4 tests, and `test-app/app.py`.<br>
**QA changes:** None.<br>
**Runtime metadata:** QA model telemetry unknown.

## Factory Lead verification after QA handoff

After QA's final test reassessment, Factory Lead independently reran `python -B -m unittest tests.unit.test_story_delivery_profiles`: **29 tests passed**, `OK`, exit 0. This confirms the reported profile-suite result at the checkpoint. It does not exercise live progression or the separate explicit-auto run.

## Checkpoint artifact review

After the summary was created, QA inspected the complete US4 quickstart and the US4 QA, review, and summary artifacts against the US4 criteria. It found no factual contradictions and confirmed the summary accurately reports the option-1 scope decision, test results, QA/review statuses, and unrun auto scenario.

QA noted that the summary's owner-facing presentation and pause were still pending at the time of this artifact check, and that two verification-table rows could be clearer about what was observed. The summary was revised to label presentation as pending and to distinguish the prior US3 manual acceptance from the unrun US4 auto-selected scenario. QA made no edits and ran no tests during this documentation-only check.

**Artifact-check verdict:** **PARTIAL**. The report remains PARTIAL because the required separate explicit-auto run has not been performed. The Lead will present the prepared US4 checkpoint and pause for owner review; US5 has not started.

## Owner acceptance update

After the artifact check, the Lead presented the US4 checkpoint. The owner replied “yes” to the choice between accepting with the verification limitation or running the separate auto scenario first. The Lead records this as explicit manual acceptance with the limitation and authorization to proceed to US5. This does not change QA's PARTIAL verdict, close T020, or select automatic continuation.
