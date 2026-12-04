# US2 QA evidence

**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead

## Verdict

**Historical initial QA verdict: PARTIAL.** Superseded for T009 readiness by the current QA reassessment recorded at the end of this file.

## Evidence

- Inspected the approved Feature 012 spec, plan, task list, and US2 quickstart, together with the relevant Factory Lead and Engineer profiles, packaged mirrors, profile tests, and disposable fixture.
- The fixture implementation in `.test-workspaces/us2-bounded-handoff/src/inventory.py` is limited to a frozen `StockItem` and `Inventory.total_quantity()`. The fixture test expects quantities 2 + 4 to total 6 and an empty inventory to total 0.
- From the fixture root, `python -B -m unittest tests.test_inventory` — **2 tests passed**.
- `python -B -m unittest tests.unit.test_story_delivery_profiles` — **12 tests passed**.
- The reported final-profile pre-start assessment includes approved criteria, selected T001–T002, expected results, likely change area, qualitative size, risks, and the initial checkpoint state. The fixture started with 11 staged baseline files and no worktree or untracked changes; the pre-implementation test failed because `src.inventory` was absent.
- The reported assignment was bounded to US1 T001–T002 and expressly excluded SQLite/persistence and low-stock behavior without owner authorization. The fixture result was one new, untracked `src/inventory.py`; the 11 staged files remained unchanged.

## Findings and limitations

- **Bounded fixture behavior passed**, but the required native Factory Lead-to-Engineer dispatch is not verified. The reported implementation result says native delegation was unavailable and the change was made directly. The reported task ID and model are unknown. The assignment text alone does not establish a native dispatch.
- The fixture had no local Factory Lead profile, and the report says no out-of-scope profile inspection was performed. Therefore, the evidence does not establish that the pre-start assessment was performed using the final profile; it also does not clearly record the story-guide and dependency assessment required by FR-007.
- The material-scope-expansion/owner-authorization pause and justified-large-change reassessment scenarios in the US2 quickstart were not exercised. A bounded US1 diff alone does not verify these behaviors.
- QA attempted `python -B -m unittest tests.test_inventory` from the project repository root; it failed to import `tests.test_inventory` because that test belongs to the disposable fixture. Running the same command from the fixture root passed.
- The earlier 48-test focused suite and final Code Reviewer **PASS** are reported in the session history, not independently rerun during this QA reassessment. No fixture-level independent review was performed in this run.
- No files were edited by QA. The fixture's added `src/inventory.py` remains untracked; its 11 baseline files remain staged.

## Required follow-up

To complete T009, capture the authorized native Factory Lead-to-Engineer handoff and result under the final profile, and exercise both remaining US2 scenarios. Then obtain the required QA and review evidence before presenting the US2 checkpoint for owner acceptance.

**Historical note:** This follow-up predates the final reassessments below and is superseded where it conflicts with the current guide. Do not manufacture a new scope-expansion request or large change; record those scenarios as unverified when they do not genuinely arise.

## T009 in-repository test-app follow-up — 2026-12-04

**Status:** Historical initial follow-up; its PARTIAL verdict is superseded by the current QA reassessment below.
**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead<br>
**Verdict:** **PARTIAL for T009; VERIFIED for the bounded exact-echo assertion.**

The owner directed that the in-repository test app be used for F012 and asked Factory Lead to select a small exercise. The selected change adds test-only coverage for the existing Feature 015 FR-001 behavior; it does not change app behavior.

### Checks and results

- `python -B -m unittest tests.unit.test_test_app` — **5 tests passed**, exit status 0. QA observed stdout `Enter a task: Task:   Write a test  \n`, empty stderr, and exit status 0 for the input `  Write a test  `. The final assertion checks the task label and exact surrounding input spaces without depending on the prompt text.
- `python -B -m unittest tests.unit.test_story_delivery_profiles` — **17 tests passed**, exit status 0 in the earlier QA run. This suite was not rerun after the focused test-app assertion adjustment; the profile files were not in that adjustment's authorized scope.
- The Engineer reported touching only `tests/unit/test_test_app.py`; the app implementation and documentation were not changed by the assignment. Both the test file and app file are untracked in this worktree, so Git cannot independently establish the exact delta.

Factory Lead observed the native Engineer task dispatch and its result. The Engineer assignment was limited to the exact-echo assertion and focused test command. This does not establish a separate interactive VS Code Copilot Chat handoff or independently verify the authenticated session context.

### Remaining limitations

- The owner declined the illustrative `--format` probe; it is excluded from this exercise. No other genuine scope-expansion request arose, so the pause behavior remains unverified.
- No genuinely justified larger change arose; the size-reassessment behavior was not demonstrated by manufacturing extra work.
- The in-repository test app is single-story and cannot independently demonstrate withholding a distinct later story.
- The focused assertion is verified, but these limitations mean T009 and the US2 owner checkpoint are not ready.

The earlier disposable-fixture QA evidence remains historical. This follow-up supersedes its statement that no Engineer dispatch was observed for the in-repository test-app exercise.

## Final F012 T009 reassessment — 2026-12-04

**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead<br>
**Verdict:** **BLOCKED** — T009 is not ready for the owner checkpoint. This does not authorize US3.
**Model metadata:** `gpt-6.1-terra` was requested for this QA task; runtime execution telemetry was not separately exposed.
**Status:** Historical reassessment. Superseded by the current QA reassessment at the end of this file after the complete native handoff was preserved.

The owner directed use of the in-repository test app. F012's US2 independent-test description and plan now name F015's app as the bounded-handoff target; the plan retains the other disposable-project checks for broader feature coverage.

### Checks and results

| Action | Expected result | Actual result |
|---|---|---|
| `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles` | Focused app and profile tests pass | **25 tests passed**, `OK`, exit status 0 (Python 3.11.0) |
| F015 US2 PowerShell `Invoke-F015Probe` with one name at EOF and one spaced name with stdin held open | Exact task output, no prompt or wait | Both passed; stdout was respectively `'Task: Write a test\n'` and `'Task:   Write a test  \n'`, stderr empty, exit status 0 |
| The same probe with empty and whitespace-only positional arguments | Reject without task output or prompting | Both passed; stdout empty, `Task cannot be empty.`, exit status 1 |
| The same probe with two and three positional names | Reject without partial output or prompting until US3 | Both passed; stdout empty, `Only one task-name argument is allowed.`, exit status 1 |
| Fresh-process no-argument checks: valid input, second process, empty input, whitespace-only input, and EOF | Preserve the accepted US1 prompt/input behavior and do not restore an earlier task | Passed as reported by QA; valid input prompted and printed its task; invalid inputs returned the established errors without task output. The probe exited 0. This was controlled stdin, not a separate interactive prompt-timing check. |
| `git --no-pager diff --check` | No tracked whitespace errors | Passed, exit status 0; untracked files are not covered |
| Inspect F012/F015 artifacts, app, tests, and source/package profiles | Confirm current-story boundary, evidence, and parity | Inspected; source/package profile parity passed. F015 US3 remains unstarted. |

### Findings and limitations

- The recorded F015 QA verdict is **VERIFIED** and the recorded bounded F015 US2 Code Reviewer verdict is **PASS**. The app, README, and tests are untracked, so Git cannot independently establish their exact delta.
- Lead's conversation history records actual native Engineer dispatches and returned results for **F015 US2 tasks T010 and T011**. These are F015 task IDs, not F012 US3 tasks; F012 US3 T010/T011 remain unchecked and were not dispatched. QA could not independently verify the full assignment contents or authenticated Copilot Chat prerequisite from the retained reports. No separate interactive VS Code Chat session was run; current-session authentication metadata is unknown.
- The owner confirmed the original assignment/session evidence is no longer available. It cannot be recovered or reconstructed from the retained checkpoint.
- No further genuine material out-of-scope request arose after the owner authorized the positional-input expansion. The earlier `--format` idea was declined and remains excluded. No genuinely large change arose; the guide calls for recording that live size scenario as unverified, not manufacturing extra work. Focused profile tests cover the no-fixed-size-threshold language but do not prove live behavior.
- T009's broader feature-level native-runtime verification requirement remains unestablished. The recorded F012 profile review passed its bounded implementation, but it does not resolve the missing live evidence above.

No files were edited by QA. At the time of this report, T009 was unchecked and owner acceptance was pending. The owner later accepted the F012 US2 checkpoint, and T009 is now marked complete in [tasks.md](../../tasks.md); see [summary.md](summary.md) for the acceptance record.

## Current F012 T009 execution — 2026-12-04

**Factory Lead status at time of initial reports:** **Blocked; not ready for owner decision.** Later QA and review reassessments supersede the earlier blocked verdicts; see the appendices below. Do not start F012 US3 or F015 US3.

### Native Engineer handoff

The `Engineer` custom agent was dispatched using the native task tool for F015 US2 only (`description=Verify F015 US2 implementation`, `agent_type=Engineer`, sync mode). The configured Engineer override `gpt-6.2-sol` was requested; actual runtime model telemetry was not exposed and no task ID was surfaced. The full assignment payload is retained verbatim:

~~~~text
## Objective
Complete the required native Engineer handoff for F012 US2 T009 by assessing the current in-repository F015 US2 implementation against its approved acceptance. The implementation already exists: treat the current worktree as the baseline, make no edits if it passes, and make only necessary, minimal F015 US2 corrections if acceptance fails.

## Approved story and dependencies
- Current implementation scope: Feature 015, User Story 2 (F015 US2), objective: accept exactly one nonblank positional task name and display it unchanged without prompting or reading stdin, while preserving the accepted US1 zero-argument prompt/validation/EOF/no-persistence behavior.
- F015 US1 checkpoint was accepted by the owner on 2026-12-04; F015 US2 depends on that baseline.
- F015 US2 is the only authorized current story. F015 US3 is later and must not start; no multi-argument batch output, partial-batch handling, persistence, history, completion tracking, list management, CLI flags, or other app behavior is authorized. Two or more positional args must continue to be rejected without task output or prompting.
- F012 US2 T009 is the parent verification scenario. Do not start F012 US3 or F015 US3, do not claim owner checkpoint acceptance, and do not manufacture a large change.
- Owner-directed in-repository test-app expansion is recorded in F015 spec/plan. The proposed `--format` idea was declined by the owner and remains excluded. Do not re-propose or implement it.

## Exact acceptance criteria
From `specs/015-simple-test-app/spec.md`, US2 acceptance scenarios:
1. With one nonblank positional task-name arg, startup displays that exact name without prompting or reading stdin.
2. With one whitespace-only argument, startup reports an error, displays no task, and does not fall back to prompting.
3. With two or more task-name arguments before US3, reject without displaying any task or prompting.
4. With no positional args, preserve original prompt, validation, EOF handling, and no-persistence behavior.
From the F015 US2 quickstart, also check an empty positional arg as distinct from zero args and ensure leading/trailing spaces remain exact.

## Applicable tasks and guide
- F015 US2 T009-T012 in `specs/015-simple-test-app/tasks.md`: guide/contract; focused subprocess tests; exactly-one implementation plus README; guide/tests and evidence.
- F015 US2 guide: `specs/015-simple-test-app/stories/us-002/quickstart.md`.
- Parent guide: `specs/012-incremental-story-delivery/stories/us-002/quickstart.md`.
- Expected code/test/documentation paths only: `test-app/app.py`, `tests/unit/test_test_app.py`, `test-app/README.md`.

## Baseline and constraints
At handoff, the three expected paths are already untracked worktree files, and must be treated as existing user work, not as created by you. SHA-256 baseline fingerprints captured immediately before this assignment:
- `test-app/app.py`: `E697F90C5D47C0540EE981BF7B665F6290A52BFB5BC75BDDF9C6E041A7900FF9`
- `tests/unit/test_test_app.py`: `05CD9FB129C7C7056AF4598E58B20C654A5D4975CFEF071E71B74F5745749786`
- `test-app/README.md`: `919A8059D9F0B6FE68CDBB2ED0FC64500AB853E6BEA099DBE3877914269A5FCB`
Preserve all unrelated modified/untracked work. Do not edit feature specs, plans, QA/review/summary reports, model preferences, or any unrelated paths. No dependencies or files should be added.

## Work requested
1. Read the actual current app, its tests and README, the F015 US2 guide/spec/tasks, and accepted US1 checkpoint as needed.
2. Compare implementation and test coverage to each criterion and the guide. Do not rely on prior checkpoint reports as a substitute for current observation.
3. If all criteria pass, make no changes. If a criterion fails, correct only the minimum in-scope code/test/docs needed to satisfy it, without expanding behavior. Then run the focused app tests and report the exact command and outcome.
4. Return a concise but complete factual report: acceptance-by-criterion result, any edits with exact changed paths (or explicitly none), commands actually run with observed results/exit status, any limitations, and whether US3 behavior is absent. Do not claim authentication/session state or tests you did not observe. Do not edit checkpoint reports; Factory Lead will preserve your exact returned result there.

## Completion condition
Return the completed assessment/result for this F015 US2 assignment. No further story, feature, or implementation work.
~~~~

Engineer returned the following result verbatim:

~~~~markdown
**Engineer handoff — F012 US2 T009 / F015 US2: PASS.** The current worktree meets all four F015 US2 acceptance criteria. No corrections were needed. This is an Engineer assessment, not owner checkpoint acceptance.

| Criterion | Observed result |
|---|---|
| One nonblank positional name | Exit `0`, empty stderr, and exactly `Task: Write a test\n` with stdin at EOF. With stdin held open and no input sent, the app still exited `0` and printed exactly `Task:   Write a test  \n`, preserving both leading and trailing spaces. Neither run prompted. Source inspection confirms the positional path does not read stdin. |
| One whitespace-only or empty argument | Both exited `1` with empty stdout and `Task cannot be empty.` on stderr. Neither prompted or fell back to interactive input. |
| Two or more positional names | Two- and three-name calls exited `1` with empty stdout and a clear argument-count error on stderr. No prompt, batch output, or partial task output. |
| Zero arguments | Fresh processes prompted and displayed only the task entered in that run. Empty and whitespace-only input produced the blank-task error; immediate EOF produced `No task was provided.` All three error cases exited `1` without task output. No prior task was restored, and the source has no persistence path. |

I inspected the app, tests, and README against the F015 spec, plan, CLI contract, T009–T012, both US2 guides, and the accepted US1 checkpoint. The focused tests cover the positional and legacy flows; the guide probe separately checked three arguments and a bare newline on the zero-argument path. **F015 US3 batch behavior is absent**, and neither US3 was started.

**Commands and results**
- `python --version` — Python `3.11.0`, exit `0`.
- `python -B -m unittest tests.unit.test_test_app` — 8 tests, `OK`, exit `0`.
- `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles` — 25 tests, `OK`, exit `0`.
- `python -B -` via the quickstart’s `Invoke-F015Probe` PowerShell wrapper — all six positional cases and five scripted zero-argument cases matched the expected results above; harness exit `0`.
- `git --no-pager status --short --untracked-files=all` — exit `0` before and after, with identical output. `Get-FileHash -Algorithm SHA256 -Path 'test-app/app.py','tests/unit/test_test_app.py','test-app/README.md'` succeeded both times; all three hashes matched the supplied baseline.

**Changed paths: none.** The three files remain pre-existing untracked work. No reports, dependencies, or unrelated files were changed.

**Limits:** Prompt checks used controlled stdin, not a live terminal; no filesystem audit or independent QA/review was performed. Copilot authentication, dispatch telemetry, and the parent guide’s large-change scenario remain unverified.
~~~~

### Lead-run guide and focused checks

Factory Lead independently ran the F015 US2 guide's positional PowerShell probe and no-argument regressions from the repository root. Actual outputs:

| Action | Actual output/result |
|---|---|
| One name at EOF | exit 0; stdout `'Task: Write a test\n'`; stderr empty |
| Spaced name with stdin open | exit 0 without waiting; stdout `'Task:   Write a test  \n'`; stderr empty |
| Whitespace-only and empty positional argument | each exit 1; stdout empty; stderr `'Task cannot be empty.\n'` |
| Two and three valid positional arguments | each exit 1; stdout empty; stderr `'Only one task-name argument is allowed.\n'` |
| No-argument first/fresh second process | both exit 0 and prompt; output respectively `'Enter a task: Task: First task\n'` and `'Enter a task: Task: Second task\n'`; second process did not restore first task |
| No-argument newline, whitespace, EOF | each exit 1; stdout `'Enter a task: '`; stderr respectively `'Task cannot be empty.\n'`, `'Task cannot be empty.\n'`, and `'No task was provided.\n'` |
| `python -B -m unittest tests.unit.test_test_app` | 8 tests, `OK`, exit 0 |
| `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles` | 25 tests, `OK`, exit 0 |

The full PowerShell probe and regression script exited 0. Both test commands were rerun by Factory Lead after Engineer returned. `Get-FileHash -Algorithm SHA256` matched the supplied baseline for all three existing untracked app paths after Engineer and QA. Initial and post-check `git status --short --untracked-files=all` showed the same worktree paths; pre-existing unrelated changes were preserved. No app, test, or README correction was needed.

### QA Engineer handoff (verbatim)

**Status:** Historical initial QA handoff; the following BLOCKED verdict is superseded by the current QA reassessment below.<br>
The configured QA override `gpt-6.1-terra` was requested; actual runtime model telemetry was not exposed. QA returned:

~~~~markdown
## QA handoff to Factory Lead

**Verdict: BLOCKED for F012 US2 T009; not ready for owner decision.** The current F015 US2 app passed all controlled behavioral checks below. However, I did not directly observe the new Engineer assignment or result, and the supplied handoff does not include the full assignment payload or establish the authenticated interactive-session prerequisite. The existing F012 checkpoint records earlier evidence gaps; the new Lead-reported dispatch should be assessed against those gaps without treating it as my direct observation. A final review covering this handoff and QA evidence also remains a gate.

### Passed checks

I ran the F015 guide’s PowerShell probe from the repository root, followed by additional `probe` calls using the same function for the zero-argument cases. Each subprocess had a 10-second timeout. Expected and actual results matched:

| Invocation | Actual exit | Actual stdout | Actual stderr |
|---|---:|---|---|
| `probe(["Write a test"], "")` | 0 | `'Task: Write a test\n'` | `''` |
| `probe(["  Write a test  "], keep_open=True)` | 0, without waiting | `'Task:   Write a test  \n'` | `''` |
| `probe(["   "], "")` | 1 | `''` | `'Task cannot be empty.\n'` |
| `probe([""], "")` | 1 | `''` | `'Task cannot be empty.\n'` |
| `probe(["First task", "Second task"], "")` | 1 | `''` | `'Only one task-name argument is allowed.\n'` |
| `probe(["First task", "Second task", "Third task"], "")` | 1 | `''` | `'Only one task-name argument is allowed.\n'` |
| `probe([], "First task\n")` | 0 | `'Enter a task: Task: First task\n'` | `''` |
| Fresh `probe([], "Second task\n")` | 0 | `'Enter a task: Task: Second task\n'` | `''` |
| `probe([], "\n")` and `probe([], "   \n")` | 1 each | `'Enter a task: '` | `'Task cannot be empty.\n'` |
| `probe([], "")` | 1 | `'Enter a task: '` | `'No task was provided.\n'` |

The second fresh process did not display the first task. These were **controlled stdin**, not terminal-interactive observations. Probe process exit was 0.

- `python -B -m unittest tests.unit.test_test_app` — **8 tests, OK, exit 0**.
- `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles` — **25 tests, OK, exit 0**.
- `python --version` — **Python 3.11.0**.
- `git --no-pager diff --check` — **exit 0**; this checks tracked diffs, not the untracked app files.
- Source inspection found no batch-output implementation, persistence, CLI flags, or declined `--format` option. The tests verify source/package profile parity; they do not prove live agent behavior.

### Identity and scope

The three SHA-256 values matched the supplied pre-dispatch baseline both before and after QA:

- `test-app/app.py`: `E697F90C5D47C0540EE981BF7B665F6290A52BFB5BC75BDDF9C6E041A7900FF9`
- `tests/unit/test_test_app.py`: `05CD9FB129C7C7056AF4598E58B20C654A5D4975CFEF071E71B74F5745749786`
- `test-app/README.md`: `919A8059D9F0B6FE68CDBB2ED0FC64500AB853E6BEA099DBE3877914269A5FCB`

**QA changed paths: none.** Initial and final `git --no-pager status --short` output matched. Those three files were already untracked; hashes establish their identity across this assignment, not a historical implementation delta.

Inspected F012 US2 guide, spec, plan, tasks and checkpoint records; F015 US2 guide, spec, plan, tasks, CLI contract and US1/US2 summaries; the app, README, app and profile tests; and the relevant tracked Engineer and Lead profile changes. No app defect was found.

### Failed, skipped and unavailable

- **Failed:** no behavioral or automated check failed.
- **Unavailable/unverified:** direct observation of the current native dispatch, its full assignment contents, authentication/session state, and a terminal-interactive run. Lead reports observing the new dispatch and return; I did not.
- **Skipped by scope:** F012/F015 US3 and broader feature-level integration. No genuine material-scope-pause or justified-large-change scenario arose; both live behaviors remain unverified. No work was manufactured.
- Pylance tools were unavailable; the reported Python behavior is based on actual subprocess and unit-test execution.

Owner acceptance remains separate. Do not start either US3 on the basis of these results.
~~~~

### Current limitations and disposition

- Historical limitation at time of initial QA: the native Engineer dispatch and full assignment/result were recorded by Lead, but QA did not directly observe them. Separate authentication/session telemetry was unavailable.
- Prompt/no-argument checks used controlled stdin, with the spaced positional no-wait case tested with stdin held open. No live terminal-interactive session was run.
- No genuine new material scope-expansion request or justified-large-change scenario arose. Both live scenarios remain unverified; none was manufactured. `--format` remains excluded as declined.
- No F015 US3 or F012 US3 work was started.
- QA changed no files. The app/test/README hashes are unchanged. This QA report itself is updated by Factory Lead; it is not an app implementation change.

## Current QA reassessment — 2026-12-04

**Verifier:** QA Engineer<br>
**Factory Lead report writer:** Factory Lead<br>
**Verdict:** **VERIFIED for the F012 T009 bounded-handoff exercise.** This does not constitute owner acceptance or authorize either US3.<br>
**Model metadata:** `gpt-6.1-terra` was requested, matching the configured QA override; actual runtime model telemetry was not exposed.

QA inspected the current F012 spec, plan, tasks, US2 guide and checkpoint evidence, including the complete native Engineer assignment and return preserved above, plus the relevant F015 US2 artifacts and app evidence. QA directly reran the following checks:

| Action | Expected result | Actual result |
|---|---|---|
| `python -B -m unittest tests.unit.test_test_app tests.unit.test_story_delivery_profiles` | Focused app/profile suite passes | **25 tests passed**, `OK`, exit status 0 |
| `Get-FileHash -Algorithm SHA256 -Path 'test-app/app.py','tests/unit/test_test_app.py','test-app/README.md'` | Current files match pre-dispatch fingerprints | All three matched the recorded fingerprints |
| `git --no-pager diff --check` | No tracked whitespace errors | Exit status 0; untracked files are not included |
| Inspect current app, tests, relevant profiles, and F012/F015 artifacts | Confirm criteria, scope, and evidence | No app defect found; F015 US3 batch behavior is absent |

QA also inspected current worktree status and found the recorded initial and final paths unchanged. Previously reported, not rerun by this QA reassessment: `python -B -m unittest tests.unit.test_test_app` — **8 passed**, exit status 0; manual guide probes for positional arguments and controlled-stdin zero-argument regressions passed. The full guide was not rerun during this reassessment.

### Native handoff and session prerequisite

- Lead directly observed an actual native Factory Lead-to-Engineer task-tool dispatch and return for **F015 US2 only**. The complete bounded assignment and Engineer result, including acceptance criteria, exclusions, constraints, baseline fingerprints and no-change outcome, are preserved above. F012 US3 T010/T011 were not dispatched; those IDs belong to F012 US3. The implementation task IDs were F015 US2 T010/T011.
- QA did not personally observe the live dispatch; it inspected the retained assignment/result and found them consistent with the guide. The F012 plan requires the actual native delegation to be observed and reported independently of automated tests; Lead's direct observation and preserved evidence satisfy that requirement.
- The successful native dispatch and return establish that the task runtime was operationally able to perform the requested delegation. Separate account identity/authentication telemetry is unavailable and is not claimed; it is not a separate feature outcome. No independent terminal-interactive Chat session was run.

### Remaining limitations

- No material-scope-pause request or genuinely large change arose. Both live scenarios remain unverified; the guide says not to manufacture work. The declined `--format` idea remains excluded.
- The controlled-stdin probes are not a separate terminal-interactive prompt observation. The open-stdin positional check did verify the app exited without waiting.
- Fingerprints prove the three pre-existing untracked app paths did not change during this handoff; they do not prove a historical implementation delta. The untracked paths are not covered by `git diff --check`.
- Broader feature-level integration remains separate from T009. Owner acceptance was pending at report time and was later recorded in [summary.md](summary.md); T029 remains a separate integration task.

No files were edited by QA. Neither F012 US3 nor F015 US3 was started.
