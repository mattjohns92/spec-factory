# US-003 Checkpoint Summary

**Status: accepted by the owner on 2026-12-11.** US-003 passed revised-scope QA and Code Review. US-004 remains unstarted.

## Approved behavior

Provider changes are for the boundary after a feature is complete and accepted and before starting the next feature. The owner performs any Spec Kit integration change with Spec Kit's native command. Factory agents, installer commands, and QA do not invoke the switch or use `--force`. An in-progress feature is not handed off between providers; the next feature starts from its own approved artifacts. Conversation history is not transferred.

## Actual changes

- Updated Feature 020's specification, plan, research, requirements checklist, tasks, feature quickstart, and US-003 acceptance guide to the owner-clarified feature-boundary scope.
- Updated README and US-001/US-002 guide references so they no longer describe US-003 as same-feature continuation.
- Changed the install integration-test fixtures to initialize Copilot and Claude repositories directly, without `specify integration switch` or `--force`.
- Added synthetic accepted Feature 019 artifacts to the installer preservation test and asserted their bytes remain unchanged after installation.
- Updated the US-003 QA and review records; prior mid-feature switch evidence remains labeled historical and is not acceptance evidence under the revised scope.

Approximate size: about 100 documentation/specification lines revised or added and about 30 integration-test lines changed or added. No installer/runtime product code or generated provider assets changed.

## Changed paths

- `README.md`
- `tests/integration/test_install_workflow.py`
- `specs/020-multi-provider-factory/spec.md`
- `specs/020-multi-provider-factory/plan.md`
- `specs/020-multi-provider-factory/research.md`
- `specs/020-multi-provider-factory/checklists/requirements.md`
- `specs/020-multi-provider-factory/tasks.md`
- `specs/020-multi-provider-factory/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-001/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-001/summary.md`
- `specs/020-multi-provider-factory/stories/us-002/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-003/quickstart.md`
- `specs/020-multi-provider-factory/stories/us-003/qa.md`
- `specs/020-multi-provider-factory/stories/us-003/review.md`
- `specs/020-multi-provider-factory/stories/us-003/summary.md`

The Feature 020 artifacts were untracked before this clarification; no Git baseline exists for those paths, so their pre-clarification origin is unknown. The reviewer assessed their current contents against the approved scope.

## Verification

| Check | Expected | Actual result |
|---|---|---|
| `python -B -m unittest tests.unit.test_public_cli tests.integration.test_install_workflow` | Provider selection, no-switch behavior, integration preservation, and install safety pass. | Exit 0; 90 tests passed in 427.459 seconds. |
| QA focused integration checks for A2 accepted-record preservation, A1c Both-mode coexistence, and active-Claude preservation | Existing accepted records remain unchanged; both asset sets coexist; active integration stays unchanged. | Exit 0; 3 tests passed in 53.339 seconds. |
| Read-only `specify integration status --json` in `test-app/us-003-switch-check-2026-12-11b` | Report the active integration and managed-file state without changing the target. | Exit 0; Claude active, `status: ok`, zero managed-file findings. Both Factory Lead asset files were present; target was not modified. |
| `git diff --check -- README.md tests/integration/test_install_workflow.py` | No whitespace errors in changed tracked files. | Exit 0. |
| Specification checklist and scope scan | All checklist items complete; no unresolved clarification markers. | Passed; the specification checklist has no incomplete items or `[NEEDS CLARIFICATION]` markers. |

During fixture changes, one earlier full run exited 1 after 90 tests because an assertion still referenced the removed `TEMPLATE` variable. The reference was corrected to `TEMPLATES["copilot"]`; focused tests and the final full run passed. This was an introduced US-003 test-fixture regression, resolved before final verification.

## QA and review

- **QA: PASS** for the revised US-003 scope. The delegated QA Engineer ran focused tests and read-only target checks; model reported as `gpt-6-luna`. No unresolved findings remain.
- **Code Review: PASS** for the revised scope-alignment changes. The delegated Code Reviewer reported no outstanding findings; model reported as `gpt-6-luna`. The reviewer did not run commands or edit files and did not claim independent reviewer/author identity.
- Both reports explicitly state that a live owner-operated switch between accepted features and a new-feature live runtime were not exercised. This is not required by the revised US-003 verification guide; the native switch remains owner-operated.

## Limitations and outstanding work

- Customized Spec Kit integration-file behavior was not exercised.
- No new live Copilot or Claude runtime workflow was performed for this story; installed asset presence is not live-runtime evidence.
- The prior US-002 T025 runtime check remains unchecked with its accepted verification limitation.
- US-004 (refresh, package/distribution, and upgrade verification) remains unstarted and out of current story scope. Feature 020 as a whole is therefore **not ready to publish**.
- The earlier disposable test setup path `test-app\us-003-switch-check-2026-12-11` remains because targeted cleanup was denied; it was not used for verification. The active target `test-app\us-003-switch-check-2026-12-11b` remains Claude-active.
- An ancillary scan found trailing Markdown whitespace on the requirements checklist metadata lines 3-4; their origin is unknown because the feature artifacts have no Git baseline. This formatting was left unchanged; tracked-file `git diff --check` and the scan of the other updated Markdown files passed.

T030-T034 are complete. The owner explicitly accepted US-003 on 2026-12-11. No authorization to start US-004 was given.
