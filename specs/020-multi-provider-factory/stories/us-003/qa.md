# US-003 QA — Feature-boundary provider selection

**Current verdict: PASS for the revised scope; Code Review also passed.**

The owner clarified on 2026-12-11 that providers change only between accepted features. Current QA confirms both Factory asset groups can coexist, installation preserves active Spec Kit integration and accepted feature records, and guidance does not claim mid-feature handoff. No Spec Kit integration switch was run as part of this QA. Historical mid-feature switch results below are retained for audit but do not count as acceptance evidence under the revised scope.

**Delegation:** QA Engineer task dispatched and result observed; model reported as `gpt-6-luna`. QA made no edits.

## Current scope-alignment verification (2026-12-11)

| Check | Result | Actual evidence |
|---|---|---|
| Boundary guidance | PASS | Inspected `spec.md`, `plan.md`, `tasks.md`, `README.md`, feature `quickstart.md`, and this story guide. Each limits provider changes to after feature acceptance and before starting another feature; the next feature uses its own approved artifacts. |
| Both Factory asset groups coexist | PASS | `tests.integration.test_install_workflow.InstallScenarioTests.test_a1c_both_factory_assets_install_without_both_spec_kit_integrations`: manifest contains common, Copilot, and Claude managed files; all provider paths exist. |
| Accepted project records persist | PASS | `tests.integration.test_install_workflow.InstallScenarioTests.test_a2_spec_kit_repository_with_uncommitted_user_files_changes_only_managed_paths`: synthetic accepted Feature 019 spec, plan, tasks, and story summary remain byte-identical after installation; no files are removed. |
| Factory does not switch integrations or use `--force` | PASS | `tests.unit.test_public_cli.ParsingAndTargetTests.test_factory_install_never_switches_spec_kit_or_passes_force` and `test_provider_mismatch_is_refused_before_any_installer_or_setup_action` passed. |
| Active Claude integration is preserved | PASS | `tests.integration.test_install_workflow.InstallScenarioTests.test_factory_install_preserves_active_claude_spec_kit_integration` passed; status before and after install is unchanged. |
| Disposable target status and assets | PASS | Read-only `specify integration status --json` in `test-app/us-003-switch-check-2026-12-11b` returned exit 0, `status: ok`, Claude active, zero managed-file findings; both `.github/agents/factory-lead.agent.md` and `.claude/agents/factory-lead.md` were present. |

### Exact checks and results

- Final Lead full regression run, after removing `--force` from temporary fixture initialization: `python -B -m unittest tests.unit.test_public_cli tests.integration.test_install_workflow` — exit 0; 90 tests passed in 427.459 seconds.
- During the test-fixture update, an earlier run of the same full command exited 1 after 90 tests because one assertion still referenced the removed `TEMPLATE` variable. The fixture was corrected to use `TEMPLATES["copilot"]`; the focused regression run and the final full run above passed. This was an introduced test-fixture regression, resolved before the current PASS verdict.
- Independent QA focused run: `python -B -m unittest tests.unit.test_public_cli.ParsingAndTargetTests.test_factory_install_never_switches_spec_kit_or_passes_force tests.unit.test_public_cli.ParsingAndTargetTests.test_provider_mismatch_is_refused_before_any_installer_or_setup_action tests.integration.test_install_workflow.InstallScenarioTests.test_factory_install_preserves_active_claude_spec_kit_integration tests.integration.test_install_workflow.InstallScenarioTests.test_a2_spec_kit_repository_with_uncommitted_user_files_changes_only_managed_paths` — exit 0; 4 tests passed in 29.016 seconds.
- Independent QA follow-up: `python -B -m unittest tests.integration.test_install_workflow.InstallScenarioTests.test_a2_spec_kit_repository_with_uncommitted_user_files_changes_only_managed_paths tests.integration.test_install_workflow.InstallScenarioTests.test_a1c_both_factory_assets_install_without_both_spec_kit_integrations` — exit 0; 2 tests passed in 30.671 seconds.
- Final independent QA follow-up after removing `--force` from fixture setup: `python -B -m unittest tests.integration.test_install_workflow.InstallScenarioTests.test_a2_spec_kit_repository_with_uncommitted_user_files_changes_only_managed_paths tests.integration.test_install_workflow.InstallScenarioTests.test_a1c_both_factory_assets_install_without_both_spec_kit_integrations tests.integration.test_install_workflow.InstallScenarioTests.test_factory_install_preserves_active_claude_spec_kit_integration` — exit 0; 3 tests passed in 53.339 seconds.
- Current target inspection: `specify integration status --json`, both Factory Lead asset path checks, and `git status --short` — exit 0; target is Claude-active and only read. No `specify integration switch` command was run.

The final integration fixture initializes each temporary repository with `specify init --here --non-interactive --integration <provider>` before `git init`; it contains no `--force` and no `specify integration switch` command.

### Limitations

- A live owner-operated switch between accepted features was not exercised; the owner performs it outside Factory QA. Earlier mid-feature switch evidence is not acceptance evidence under the clarified scope.
- No independent live-provider runtime behavior was tested in this story. Provider-runtime checks belong to US-002 and remain reported there with their existing limitations.
- Accepted-record preservation used synthetic records in a disposable installer test, not a byte-for-byte comparison of historical files on the Claude-active target.
- Customized Spec Kit integration-file behavior remains untested. US-004 was not started.

No unresolved defects remain. The Lead observed and corrected one introduced test-fixture regression before the final PASS; its origin is confirmed as the T031 test-fixture edit, and it no longer blocks verification. Feature 019 category: **in-scope defect** (corrected); Feature 012 classification: **introduced regression in US-003**, high origin confidence. QA identified no remaining findings.

## Historical mid-feature verification (superseded by the 2026-12-11 clarification)

The following sections preserve evidence from the original same-feature continuation scope. Their partial verdict and switch results are historical only and do not determine the current US-003 verdict.

### Historical scope and target

- Feature: 020, Multi-Provider Software Factory.
- Story: US-003, Change providers and continue approved work.
- Authorized scope: US-003 only. The owner instructed, “Ok well keep going”; this authorizes continuing the current story, not accepting it or starting US-004.
- Target: `test-app\us-003-switch-check-2026-12-11b`, a fresh disposable Spec Kit 1.0.6 repository with Both Factory asset sets and copied Feature 020 artifacts.
- Before switching, `specify integration status --json` reported Copilot active, no missing or modified managed files, readable Copilot and Spec Kit manifests, and no findings. No customized Spec Kit integration files were present. The Git target had no commit; its status contained the expected untracked Spec Kit, Factory, and copied feature files.
- The first setup attempt initialized Git before running `specify init --here --non-interactive --integration copilot`; Specify exited 1 because the directory was non-empty and suggested `--force`. No force option was used. A fresh target was initialized with Specify first and Git afterward; no existing project data was overwritten.
- The failed setup directory contained only the `.git` directory created for that attempt. Targeted cleanup was denied by Windows permissions; no alternate cleanup method was attempted, and that path was not used for switching or continuation checks.

### Historical acceptance checks

| Check | Result | Evidence |
|---|---|---|
| Copilot → Claude native switch | PASS | `specify integration switch claude` exited 0 without `--force`; status JSON then reported Claude active and no managed-file findings. |
| Artifact persistence through switch | PASS | SHA-256 values for the specification, plan, tasks, and US-002 summary were unchanged before and after each switch. |
| Claude continuation from recorded state | PARTIAL | The Lead invoked the installed Claude Factory Lead read-only; it identified US-003/T032 and reported the release date as unrecorded. QA's focused retest switched to Claude but stopped before invoking it due to the shared rule described below. |
| Claude → Copilot native switch | PASS in original QA round trip; not repeated in follow-up | The original `specify integration switch copilot` exited 0 and status JSON reported Copilot active. The later focused retest did not switch back; the target is currently Claude-active. |
| Copilot continuation from recorded state | PASS (owner-provided) | After the target's current story artifacts were synchronized, the owner supplied a fresh Copilot Chat response. It correctly reported T032 incomplete, T033/T034 complete, the accepted T025 limitation, the next authorized step, and no recorded release date. |
| Missing-context handling | PASS for the owner-provided Copilot response; partial across providers | Copilot reported the release date as unrecorded. The earlier Lead-run Claude prompts also reported no release date; the first, without the current owner handoff, said US-003 authorization was not recorded. QA did not repeat the Claude prompt. |
| Customized integration-file behavior | Not exercised | The target had no customized Spec Kit integration files; status showed zero modified managed files. No claim is made about preservation behavior for customized integration files. |
| CLI/install regression suite | Conflicting runs | The Lead-run exact suite completed with exit 0 and 90 tests passing in 548.183 seconds. QA's independent exact run executed 90 tests but had one Specify subprocess timeout and exited 1; the focused rerun of that test passed. The timeout's origin is unknown. |

### Historical native switch evidence

### Copilot → Claude

Command: `specify integration switch claude`

```text
Uninstalling current integration: copilot
  Removed 10 file(s)
Installing integration: claude

✓ Switched to integration 'Claude Code'
```

Exit status: **0**. The subsequent `specify integration status --json` also exited 0 and reported `status: ok`, Claude as the only installed and active integration, zero missing/modified/invalid/unchecked managed files, readable manifests, and no findings. Both `.claude` and `.github` Factory assets remained present.

### Claude → Copilot

Command: `specify integration switch copilot`

```text
Uninstalling current integration: claude
  Removed 10 file(s)
Installing integration: copilot

✓ Switched to integration 'GitHub Copilot'
```

Exit status: **0**. The subsequent status command exited 0 and reported `status: ok`, Copilot as the only installed and active integration, zero missing/modified/invalid/unchecked managed files, readable manifests, and no findings. The final `.specify/integration.json` records Copilot active.

These are Spec Kit integration changes in the disposable target, not changes made by Factory installation. Neither switch used `--force`.

### Historical artifact persistence

The following copied Feature 020 files had matching source/target hashes before the switches and remained byte-identical after both:

```text
specs\020-multi-provider-factory\spec.md
FD205F33421FF11B9693E141D3E47370BA105DFAEB0F8BBE8D4308A0B4EA4E38

specs\020-multi-provider-factory\plan.md
AC2CABC6BCB02718469904A3B60B80BE85C95C8D8C1976E580AB8D89DE2724A6

specs\020-multi-provider-factory\tasks.md
02473DC6CF0A8B08DB791CC91DD97ED16C705900F5567CAFB30F5B5BABD98455

specs\020-multi-provider-factory\stories\us-003\quickstart.md
CDCDB0D9CFBC79343C1F2F912347F5B59910B6F414DE410E0892D9C253C29AC1
```

### Historical runtime continuation evidence and limits

The Lead-run Claude command used the installed `Factory Lead` agent with project settings, `--no-session-persistence`, read-only permission settings, and editing, shell, and task tools disallowed. Its first response, without an owner handoff, correctly said that US-003 authorization was not recorded. A second response received the actual owner handoff, “Ok well keep going,” scoped to US-003, and identified T032 as the next authorized action. Both responses reported the release date as unrecorded and made no repository edits or delegations. These are Lead-run results, not independent QA invocations.

The first owner-provided Copilot response came from a stale copy: it reported T033/T034 outstanding and the US-003 QA/review/summary files absent. The Lead synchronized the current `tasks.md` and US-003 QA/review/summary records into the target and verified matching hashes. The owner then supplied a fresh Copilot Chat response. It identified Feature 020/US-003, reported T028–T031 and T033–T034 complete, T032 incomplete, T025 still unchecked with the accepted limitation, the next step as completing and recording T032, and the release date as unrecorded. QA's focused addendum cross-checked these claims against the synchronized artifacts and judged the Copilot continuation criterion PASS. The response named the artifacts but did not provide explicit paths for each claim.

The QA retest then began from Copilot-active status and ran `specify integration switch claude` without `--force`. The command succeeded, but inspection afterward found `.claude/rules/software-factory.md` says: “Do not force-install or invoke Spec Kit integration switching.” This conflicts with the approved US-003 guide, which requires native integration switching. The rule file was present before the retest, but its content/hash was not recorded before the switch. QA stopped without invoking Claude or switching back; the target is now Claude-active. No further switch was attempted.

### Historical regression test results

Lead-run command:

```text
python -B -m unittest tests.unit.test_public_cli tests.integration.test_install_workflow
```

Result: **exit 0; 90 tests passed in 548.183 seconds.**

QA-run command:

```text
python -B -m unittest tests.unit.test_public_cli tests.integration.test_install_workflow
```

Result: **90 tests ran in 523.942 seconds; 1 failure; exit 1.** The failing test was `test_a2_spec_kit_repository_with_uncommitted_user_files_changes_only_managed_paths`; Specify's `--version` and `integration status --json` subprocesses each exceeded their 15-second timeout. The failure output said nothing was written.

Focused QA rerun:

```text
python -B -m unittest tests.integration.test_install_workflow.InstallScenarioTests.test_a2_spec_kit_repository_with_uncommitted_user_files_changes_only_managed_paths
```

Result: **exit 0; 1 test passed in 13.641 seconds.** This does not explain the earlier timeout or establish its origin.

### Historical findings and status

1. **Conflicting switch instruction — blocking verification dependency.** The approved US-003 guide requires Spec Kit native switching, while the shared Factory rule in `.claude/rules/software-factory.md` prohibits invoking it. This blocks completing the QA retest without resolving which instruction governs. The current disposable target is Claude-active. This is a policy/scope conflict, not an established code defect.
2. **One independent full-suite run timed out — origin uncertain.** A separate full run passed all 90 tests, and the focused retry passed. The results are recorded distinctly; the timeout is not attributed to the US-003 changes.
3. **Customized Spec Kit file behavior not exercised.** No customized integration file was present in the disposable target, so preservation behavior for customized files remains unknown.

No introduced code defect or critical risk was established. No source or test correction is authorized or indicated by this QA evidence. **T032 remains incomplete; US-003 is not ready for owner acceptance.**

### Historical supplementary owner-provided Copilot Chat result

The owner supplied two Copilot responses. The first reflected the pre-checkpoint copy. After the Lead synchronized the current task and story records and verified matching hashes, the owner supplied a fresh response that matched current task status and correctly identified T032 as the next authorized step. QA's focused addendum cross-checked the fresh response against the source records and marked the Copilot continuation criterion PASS. This is owner-provided live runtime evidence, not a QA-run Copilot invocation.

### Historical follow-up QA retest and policy conflict

The focused QA retest began with Copilot active and recorded a safe target state, then ran `specify integration switch claude` without `--force`:

```text
Uninstalling current integration: copilot
  Removed 10 file(s)
Installing integration: claude

✓ Switched to integration 'Claude Code'
```

Exit status: **0**. Post-switch `specify integration status --json` exited **0**, reported Claude active, zero missing/modified/invalid managed files, and no findings. The checked Feature 020 task and story records remained byte-identical.

The QA then read `.claude/rules/software-factory.md`, which states: “Do not force-install or invoke Spec Kit integration switching.” This conflicts with the approved US-003 guide and task that require these native switches. The QA stopped without invoking Claude or switching back to Copilot. It performed no source, test, or report edits. No post-switch Git status was run. The target's latest known active integration is Claude.

**Disposition:** the remaining switch/continuation verification is paused pending resolution of the shared-policy versus approved-story conflict. No attempt to switch back is authorized by this QA report.
