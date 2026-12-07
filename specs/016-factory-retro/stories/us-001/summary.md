# Story Summary: US-001 — Review a completed development session

**Feature**: [Factory Retrospective Skill](../../spec.md)  
**Story**: US-001  
**Approved objective**: A manual, no-argument invocation reviews the current development session, creates a Markdown report from available evidence, and discloses missing evidence without fabrication.  
**Approved guide**: [quickstart.md](./quickstart.md)  
**Status**: **accepted** — the owner explicitly accepted US-001 on 2026-12-07 after the QA and Code Review PASS checkpoint. This acceptance applies to US-001 only.

## Actual changes

- Added `.github/skills/factory-retro/SKILL.md` (29 lines, 3,445 bytes), a source skill with manual invocation guidance, current-session default, bounded evidence review, explicit limitations, and a concise report instruction.
- Added the byte-identical bundled copy `src/specfactory/assets/.github/skills/factory-retro/SKILL.md` (29 lines, 3,445 bytes). QA reported both SHA-256 hashes as `c984c47039f86e2fbb00f45d29efc1b7d1f7d243485fba1ccbd9adf6f0057a2a`.
- Added `tests/unit/test_factory_retro_skill.py` (66 lines, 3,475 bytes) with five structural checks.
- Approximate implementation size: 124 added lines across three new, untracked files; two are duplicate bundled/source skill content. Test artifacts are included in this count.
- Updated the feature plan's status to record the owner's 2026-12-06 approval and marked completed task actions in `tasks.md`. T003 remains incomplete because its live check was blocked.

Other feature workflow paths created or updated during this run:

- `.specify/feature.json`
- `specs/016-factory-retro/spec.md`
- `specs/016-factory-retro/checklists/requirements.md`
- `specs/016-factory-retro/plan.md`
- `specs/016-factory-retro/research.md`
- `specs/016-factory-retro/data-model.md`
- `specs/016-factory-retro/quickstart.md`
- `specs/016-factory-retro/tasks.md`
- `specs/016-factory-retro/stories/us-001/quickstart.md`
- `specs/016-factory-retro/stories/us-001/qa.md`
- `specs/016-factory-retro/stories/us-001/review.md`
- `specs/016-factory-retro/stories/us-001/summary.md`
- `specs/016-factory-retro/stories/us-002/quickstart.md`
- `specs/016-factory-retro/stories/us-003/quickstart.md`

## Checks and results

- `python -m unittest tests.unit.test_factory_retro_skill` — **PASS**, five tests, exit status 0 (reported by Engineer and independently run by QA).
- Source/bundled byte comparison — **PASS**, equal content, 3,445 bytes each, exit status 0 (independently checked by QA).
- `copilot -C test-app skill list` — Engineer reported the skill listed as inherited, exit status 0. This verifies listing only, not invocation.
- `git diff --check` — Engineer reported PASS, exit status 0; exact stdout was not provided, and new untracked files are not represented in the tracked diff.
- `copilot -C test-app -i "/factory-retro"` — **BLOCKED**. The Engineer reported permission denied while reading the Factory checkout, that the CLI could not run the skill, and `Changes +0 -0`. Exit status was not reported. The command was not retried through another tool or specialist.
- Manual rich/sparse checks and observed report behavior — **NOT VERIFIED**; the required qualifying conversations were not exercised.

## QA and review

- QA verdict: **PARTIAL**. Focused structural tests and source/bundle parity passed; native invocation, generated output, and rich/sparse evidence handling remain unverified. Details: [qa.md](./qa.md).
- Code Review verdict: **PARTIAL**. Inspected skill content aligned with the cited requirements, but the live behavior and a baseline diff were unavailable. No introduced code defect was established. Details: [review.md](./review.md).
- The reviewer noted stale plan approval wording; the Lead corrected it after review. Skill code did not change after review.
- Actual model/runtime telemetry for Engineer, QA, and review was not exposed; actual models are unknown.

## Scope and limitations

- Approved behavior is broader than implementation evidence: only the source and bundled skill instructions and structural tests were added. Installer/package registration and the portable finding format belong to later stories.
- Current-session evidence limits are specified in the skill, but their live behavior was not verified.
- The `disable-model-invocation: true` frontmatter field is present. Its support in the requested VS Code/Copilot skill mechanism is unverified.
- The reviewer could not access a tracked baseline diff for new, untracked files. No defect origin is claimed.
- No known-issue ID was created; no unrelated defect was established.
- The pre-existing `.factory/model-preferences.json` modification was preserved.

## Reassessment after owner-approved report-destination change

The owner approved this report rule: when one feature is clearly identified and its existing folder is available, place the report in that folder; when the report covers multiple features, the scope is unclear, or no feature folder exists, use `docs/retrospectives/`. Preserve non-overwriting behavior. The Factory Lead updated the Feature 016 specification, plan, research, requirements checklist, feature quickstart, US-001 and US-003 guides, and task list to record that decision.

### Additional implementation and report changes

- Updated `.github/skills/factory-retro/SKILL.md` and the byte-identical bundled copy to include the approved destination choice, destination-directory creation only as needed, and non-conflicting dated naming. Each skill file is 48 lines / 3,879 bytes.
- Extended `tests/unit/test_factory_retro_skill.py` to eight focused structural tests; the module is 111 lines / 4,958 bytes.
- Relocated the existing multi-feature report from the repository root to `docs/retrospectives/factory-retro-2026-12-06.md`. The before/after SHA-256 was unchanged: `6F707CC03963ABD6646C0EF3DEC15F6AD8E7757E1F2E4B2DE7133D64B24007B5`. The report predates the new destination rule, so its relocation is not evidence that the skill selected that path.
- Approximate implementation size for this reassessment: two matching 3.9 KB skill files and one 5.0 KB test module. Specification/workflow artifacts and the report are listed separately from implementation.

### Checks and outcomes

| Check/action | Expected result | Actual result | Exit status |
|---|---|---|---|
| `python -m unittest tests.unit.test_factory_retro_skill` (reported by Engineer and independently run by QA) | Focused tests pass | `Ran 8 tests`; `OK` | 0 |
| QA byte comparison of source and bundled skill | Exact parity | Both 3,879 bytes; equal; SHA-256 `2914c8eb2664d06735e9d729a4333ab538b5b5eb900cb2b03f2b928b7295c895` | 0 |
| QA `git diff --check` | No whitespace errors in checked changes | No errors; untracked implementation files are not included by ordinary tracked diff output | 0 |
| QA Python formatting action | Consistent line endings, terminal newline, no trailing whitespace | Follow-up check passed for all three implementation files. An initial LF-only probe rejected CRLF; it enforced an unrequired line-ending convention. Exact probe commands were not supplied. | Follow-up 0; initial probe 1 |
| Factory Lead report relocation and SHA-256 comparison | Preserve report content while moving it to the approved cross-feature destination | Moved to `docs/retrospectives/factory-retro-2026-12-06.md`; hash unchanged | 0 |
| Owner-invoked updated `/factory-retro` and report review | A rich current-session report uses the one-feature folder and accurately states scope and limitations | The report `specs/016-factory-retro/factory-retro-2026-12-06.md` was created after the skill update, identifies Feature 016/US-001, and is in the existing feature folder. QA records the invocation as owner-reported and did not independently witness it. | Not applicable |
| Native exercise with `test-app/` as the actual target and a separate sparse session | Verify the guide's target and insufficient-evidence behavior | Not performed. The new report is about Factory Feature 016, and no qualifying sparse-session report exists. The prior CLI attempt was permission-denied and was not retried. | Not applicable |
| Updated multi-feature fallback and collision preservation | Multi-feature scope routes to `docs/retrospectives/`; existing report remains unchanged | Not verified. The older report in `docs/retrospectives/` predates the updated rule; no collision run was performed. | Not applicable |
| Focused unit tests during the report follow-up | Eight focused tests pass | Not rerun by follow-up QA or review. The previous independent PASS remains recorded above. | Not applicable |

### QA and Code Review

- **QA verdict: PARTIAL.** QA independently ran the focused tests and checked source/bundle parity. It found no confirmed implementation defect but could not verify native rich/sparse invocation, report generation under the current skill, destination selection, or collision handling. See [qa.md](./qa.md).
- **Code Review verdict: PARTIAL.** The reviewer inspected the complete added implementation files and relevant requirements/QA evidence, found no confirmed defect or introduced regression, and identified incomplete runtime acceptance evidence as a medium story-blocking gap. See [review.md](./review.md).
- **Follow-up:** QA and Code Review inspected the new Feature 016 report and confirmed that it supports a rich one-feature report in the expected folder. Both retained PARTIAL because the guide-specific `test-app/` target, sparse-session behavior, multi-feature fallback, and collision handling remain unverified.
- Engineer, QA, and Code Reviewer task metadata exposed `gpt-6-luna`. No runtime session telemetry was available.

### Changed paths for this reassessment

Factory Lead's approved documentation updates:

- `specs/016-factory-retro/spec.md`
- `specs/016-factory-retro/plan.md`
- `specs/016-factory-retro/research.md`
- `specs/016-factory-retro/checklists/requirements.md`
- `specs/016-factory-retro/quickstart.md`
- `specs/016-factory-retro/stories/us-001/quickstart.md`
- `specs/016-factory-retro/stories/us-003/quickstart.md`
- `specs/016-factory-retro/tasks.md`

Implementation, evidence, and report:

- `.github/skills/factory-retro/SKILL.md`
- `src/specfactory/assets/.github/skills/factory-retro/SKILL.md`
- `tests/unit/test_factory_retro_skill.py`
- `specs/016-factory-retro/stories/us-001/qa.md`
- `specs/016-factory-retro/stories/us-001/review.md`
- `specs/016-factory-retro/stories/us-001/summary.md`
- `docs/retrospectives/factory-retro-2026-12-06.md`

The repository also contains unrelated or earlier Feature 017 changes and a pre-existing `.factory/model-preferences.json` modification; these are not attributed to this US-001 reassessment and were preserved. No known-issue ID was created because no unrelated or confirmed defect was established.

## Next checkpoint

**Do not start US-002.** The new report supports a rich Feature 016 run and the one-feature destination choice, but US-001 remains incomplete because the guide's `test-app/` target, sparse-session behavior, updated multi-feature fallback, and collision preservation have not been verified. The previous permission-denied CLI attempt was not retried. Complete the remaining supported checks and refresh QA and review before requesting the owner's US-001 acceptance.

## Checkpoint: Feature-folder filename refinement

**Date:** 2026-12-06  
**Actual status: incomplete / not ready.** The owner-approved feature-local `retrospective.md` naming rule is implemented and statically verified, but the live `test-app/` rich/sparse exercises and runtime destination/collision behavior remain unverified. QA and Code Review are PARTIAL. This checkpoint is not owner acceptance.

### Changes and implementation evidence

- Updated the source and bundled `factory-retro` skills to use `retrospective.md` for a single identified feature, numbered variants on collision, and dated fallback names under `docs/retrospectives/`; extended the focused structural tests to eight.
- The current source and bundled skill files are byte-identical at 4,219 bytes each; QA reported matching SHA-256 `B56F02162EBC1E35C2F13A0114FA95DFF38A7FF3849EB5F10626A4270798932F`. The bundled asset duplicates the source skill. Exact line-change totals were not remeasured.
- The owner-provided Feature 018 report is now [retrospective.md](../../../018-numbered-task-display/retrospective.md). QA observed the file at 2,707 bytes with the previously supplied SHA-256 `C822F6CD9FB3559C85AB1FE756DB320F4035DBB608E26266BF26AD050131FEE7`. This establishes current path and content identity, not live routing; invocation provenance is owner-reported.
- Updated the Feature 016 spec, plan, research, feature quickstart, US-001 and US-003 guides, and task list to consistently state the approved filename behavior.

### Checks and outcomes

| Check/action | Expected | Actual | Result/exit |
|---|---|---|---|
| `python -m unittest tests.unit.test_factory_retro_skill` (independently run by QA) | Eight focused structural tests pass | `Ran 8 tests in 0.002s`; `OK` | **PASS**, exit 0 |
| QA byte equality/hash check for source and bundled skill | Exact parity | `equal=True`; both 4,219 bytes and SHA-256 `B56F02162EBC1E35C2F13A0114FA95DFF38A7FF3849EB5F10626A4270798932F` | **PASS**, exit 0 |
| Inspect instructions and tests against filename, fallback, collision/non-overwrite, and evidence-handling requirements | Approved rules present and covered structurally | Present; static inspection only, not behavioral verification | **PASS for structural presence only** |
| Inspect Feature 018 retrospective path, content, and hash | Existing report is at the approved feature-local path with unchanged content | Feature 018 report exists at `retrospective.md`, identifies Feature 018, and matches the supplied SHA-256; it does not document a `test-app/` target | **Artifact checks pass**; native provenance is owner-reported |
| Native rich/sparse `/factory-retro` invocation with `test-app/` as target | Current-session review creates accurate reports for both evidence conditions | Not performed. A prior invocation attempt was permission-denied. No alternate route/tool was used to retry it. | **UNAVAILABLE/BLOCKED**, no exit status |
| Runtime destination, fallback, collision preservation, and report-only-write checks | Correct path/name selected; existing files and other repository content remain unchanged | No live check performed; static tests and the Feature 018 artifact do not establish this behavior | **UNVERIFIED** |
| Code Review | Actual implementation is assessed against approved criteria and QA evidence | Code Reviewer returned **PARTIAL**, found no confirmed defect/regression, and identified the same acceptance-evidence gap. Reviewer ran no commands and could not write due read-only access; Factory Lead recorded the verdict in [review.md](./review.md). | **PARTIAL** |

### Changed paths for this refinement

- `.github/skills/factory-retro/SKILL.md`
- `src/specfactory/assets/.github/skills/factory-retro/SKILL.md`
- `tests/unit/test_factory_retro_skill.py`
- `specs/016-factory-retro/spec.md`
- `specs/016-factory-retro/plan.md`
- `specs/016-factory-retro/research.md`
- `specs/016-factory-retro/quickstart.md`
- `specs/016-factory-retro/stories/us-001/quickstart.md`
- `specs/016-factory-retro/stories/us-001/qa.md`
- `specs/016-factory-retro/stories/us-001/review.md`
- `specs/016-factory-retro/stories/us-001/summary.md`
- `specs/016-factory-retro/stories/us-003/quickstart.md`
- `specs/016-factory-retro/tasks.md`
- `specs/018-numbered-task-display/retrospective.md` (renamed from the dated filename; content hash preserved)

Unrelated worktree changes, including `.factory/model-preferences.json` and Feature 017 files, were preserved and are not attributed to this refinement. The configured QA and Code Reviewer model requested was `gpt-6-luna`; separate runtime model telemetry was not exposed.

### Outstanding work

T003 remains incomplete: the guide's rich and sparse `test-app/` runs, native invocation, runtime fallback, and collision-preservation checks lack evidence. Do not use an alternate route to work around the permission denial; the owner-requested retry and its result are recorded below. Obtain valid evidence from an interactive supported target environment, then refresh QA and review before asking for the US-001 owner-acceptance decision. Do not advance to US-002.

## Follow-up after owner requested retry

**Actual status: blocked.** The owner clarified that `test-app/` is the skills/workflows test target, not a product to build, and asked for another attempt. The same native CLI invocation was retried; it failed at the workspace permission check before the skill could run.

| Check/action | Expected | Actual | Result/exit |
|---|---|---|---|
| `copilot -C test-app -i "/factory-retro"` | Native no-argument invocation discovers the source skill and creates a report in the test target | CLI output: `Permission denied because no interactive user response was available`; approval to read `C:\Users\matt\OneDrive\Desktop\Apps\spec-factory` was denied. CLI then reported `/factory-retro` was not a skill/command in the project, found no matching file within `test-app`, and reported `Changes +0 -0`. No report was created. | **BLOCKED**, process exit 0 despite unsuccessful invocation |
| `git --no-pager status --short -- test-app` | Confirm whether the failed invocation left a report or other target changes | Output: `M test-app/README.md` and `M test-app/app.py`; these are existing worktree changes and are not attributed to the failed invocation. No retrospective file was reported or observed. | Exit 0 |

No skill copy was installed into `test-app/` and no alternate invocation route was used to work around the denial. The current tool session cannot provide the interactive approval required by the CLI. To unblock the live check, run the command in an interactive session where the owner can approve reading the Factory checkout, then provide the resulting rich and sparse test evidence. The feature remains blocked; do not advance to US-002.

## Checkpoint after owner supplied the interactive test-app run

**Actual status: incomplete / not ready for owner acceptance.** The owner supplied a new sparse report after completing the interactive invocation, and the report itself records `cwd=test-app/`. This resolves the prior absence of a sparse test-target artifact. The Feature 018 report remains rich-run evidence based on the owner's earlier statement that it came from the Feature 018 workflow using `/test-app`. Both invocation histories remain owner-reported rather than independently witnessed.

### New evidence and checks

| Check/action | Expected | Actual | Result/exit |
|---|---|---|---|
| Inspect owner-provided [sparse report](../../../../docs/retrospectives/factory-retro-2026-12-06-2.md) | Report from `test-app/` accurately describes insufficient evidence without inventing development findings | Report identifies `test-app/` as the working directory, reports no feature association and a sparse visible conversation, discloses unavailable history/artifacts, and makes no development-quality findings. It includes a low-confidence hook-timing observation whose underlying event timings are not included. | Artifact inspection; invocation provenance owner-reported |
| Inspect owner-provided Feature 018 [retrospective](../../../018-numbered-task-display/retrospective.md) and its supporting story artifacts | A rich report reflects a completed feature session | Report and Feature 018 QA/review/summary describe decision, implementation, tests, and review. The owner's statement links the report to the `/test-app` workflow; no invocation transcript is available here. | Supports rich scenario as owner-reported |
| `Get-FileHash` for old and new fallback reports | Existing report is preserved and new output has a distinct identity | Old report SHA-256 remains `6F707CC03963ABD6646C0EF3DEC15F6AD8E7757E1F2E4B2DE7133D64B24007B5`; new report SHA-256 is `F3674DB6FDDF786A8517B405A33CA59D52943CA41F82C319F6B0D8693964F17B`. | PASS, exit 0 |
| `python -m unittest tests.unit.test_factory_retro_skill` (independently rerun by QA) | Focused structural tests pass | 8 tests passed. | PASS, exit 0 |
| QA source/bundle comparison | Source and bundled skill match | Both are 4,219 bytes, byte-identical; SHA-256 `b56f02162ebc1e35c2f13a0114fa95dff38a7ff3849eb5f10626a4270798932f`. | PASS, exit 0 |
| Final Code Review | Current implementation and new evidence support the approved story | Reviewer found no defect/regression. Review is PARTIAL because the literal diff for the untracked implementation files was unavailable; current full files were inspected. | PARTIAL |

### Verdicts, limitations, and changed paths

- **QA: PARTIAL.** The sparse artifact, fallback location, old-report preservation, and structural tests are supported. The rich run is supported as owner-reported; QA could not independently establish invocation history. See [qa.md](./qa.md).
- **Code Review: PARTIAL.** No defect was found, but the literal implementation diff was unavailable. The reviewer inspected full current files and classified the gap as uncertain origin/review evidence, not a defect. The reviewer could not write; the Factory Lead recorded the handoff in [review.md](./review.md).
- New/updated evidence paths: `docs/retrospectives/factory-retro-2026-12-06-2.md`, `specs/016-factory-retro/stories/us-001/qa.md`, `specs/016-factory-retro/stories/us-001/review.md`, and this summary. No application source or skill implementation changed after the preceding code review. Existing `test-app/README.md` and `test-app/app.py` modifications were not changed by this follow-up.
- The owner-generated sparse report establishes that the skill produced a report from a `test-app/` session. The prior owner report supports a rich run, but its provenance is not independently witnessed. The reviewer's baseline limitation also remains.

T003's test and report-generation actions are complete. The addition-diff review has now passed, but QA remains PARTIAL because the rich scenario is supported by owner-reported provenance rather than an independently witnessed invocation. The story checkpoint is **not ready** under the current evidence rules. Do not start US-002 until QA can reach PASS.

## Final review-evidence update

The reviewer inspected the complete addition diffs for the three untracked implementation files and changed its review verdict to **PASS**; the full review handoff is in [review.md](./review.md). No source, bundle, or test code changed during this follow-up.

At that checkpoint, QA remained **PARTIAL** because invocation provenance had not been independently witnessed. A focused QA clarification subsequently determined that the approved guide does not require independent witnessing; the owner's confirmation and generated artifacts satisfy the manual scenarios with provenance labeled. See the latest QA addendum in [qa.md](./qa.md).

## Owner decision checkpoint

**Current status: ready for owner decision; not yet accepted.**

The focused QA clarification determined that the approved guide requires the scenarios to be exercised and their reports assessed; it does not require independent witnessing of the owner's invocation. The owner-confirmed sparse report and owner-reported rich Feature 018 report therefore satisfy the manual scenario evidence with provenance clearly labeled. QA is **PASS** for US-001; Code Review is **PASS** for the complete implementation additions. No defect or introduced regression was found.

Automated evidence remains: `python -m unittest tests.unit.test_factory_retro_skill` — 8 passed, exit 0; source and bundle are identical at 4,219 bytes. The fallback collision example preserves the existing report hash. The unresolved timing-detail limitation in the sparse report is low-confidence and does not block US-001. No app source was changed, and no commit or publication occurred.

The owner accepted US-001 on 2026-12-07. Do not start US-002 automatically; wait for the owner's explicit instruction to begin the next story.
