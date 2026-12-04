# F012 US4 Summary

## Checkpoint

**Status: Accepted by owner with limitations; progression to US5 explicitly authorized.**

The Factory Lead profile and its packaged mirror now define the approved checkpoint fields, default owner pause, explicit run-local automatic-continuation gates, and concise milestone updates. Focused tests pass, and no blocking implementation defect was reported. T020 remains incomplete because the quickstart's separate run with an explicit automatic-continuation selection was not performed. QA and the overall review therefore remain PARTIAL. The owner accepted this checkpoint with that limitation by replying “yes” to the acceptance question on 2026-12-04 at 13:17 (+10:30), authorizing progression to US5. No automatic mode is enabled.

The owner selected option 1 to resolve the conflict between the approved F012 behavior and the current draft constitution: proceed with F012 US4 as approved, without changing the constitution. That authorizes implementing the opt-in rule; it does not select automatic continuation for the current feature run.

## Approved behavior

- Write a concise `stories/us-NNN/summary.md` checkpoint when there is actual work or evidence to report.
- Include approved behavior, actual changes, approximate change size and generated-file distinction where practical, actual automated/manual checks, QA and review outcomes, known-issue IDs, outstanding work, limitations, and honest status.
- Default to asking for owner acceptance before starting another story.
- Permit automatic continuation only after explicit selection for the current feature run, a ready checkpoint, QA and Code Review PASS, and no unresolved blocking finding. Do not persist or carry that selection across runs.
- Missing, incomplete, blocked, failed, or partial evidence does not qualify for automatic progression.
- Provide concise progress at meaningful milestones, findings, decisions, and checkpoints.

## Actual changes and size

- Updated `.github/agents/factory-lead.agent.md` with the US4 checkpoint and progression rules.
- Mirrored the profile exactly in `src/specfactory/assets/.github/agents/factory-lead.agent.md`.
- Added/reworked five US4 profile assertions in `tests/unit/test_story_delivery_profiles.py`; the suite grew from 26 to 29 tests.
- Marked T017–T019 complete in the feature task list. T020 remains open.
- Updated the US3 summary to record the owner's acceptance with its QA PARTIAL limitation.
- Added the US4 QA and review evidence reports and this checkpoint summary.
- Added the standard `.venv/` and `venv/` Python ignore patterns to the already-modified `.gitignore`, preserving its pre-existing `/.test-workspaces` entry.

Approximate size: one short source-profile rule section and its identical packaged copy, five test assertions added/reworked, plus story evidence and task tracking. Generated files: none; the packaged profile is a synchronized copy, not a generated artifact.

## Checks and results

| Action | Expected | Actual |
|---|---|---|
| Test-first `python -B -m unittest tests.unit.test_story_delivery_profiles` | New US4 requirements fail before implementation while prior tests pass | **29 tests, 24 passed and 5 US4 failures**, exit 1 (Engineer; expected red) |
| `python -B -m unittest tests.unit.test_story_delivery_profiles` after T018/T019 | Profile requirements and source/package parity pass | **29 passed**, `OK`, exit 0 (Engineer, Lead, and QA reruns) |
| `git diff --check -- .gitignore .github/agents/factory-lead.agent.md src/specfactory/assets/.github/agents/factory-lead.agent.md tests/unit/test_story_delivery_profiles.py` | No tracked whitespace errors | Exit 0; Git does not include the untracked test module in this check |
| `Select-String -Path 'tests\unit\test_story_delivery_profiles.py' -Pattern '[\t ]+$'` | No trailing whitespace in the untracked test module | No matches, exit 0 (Lead) |
| `python .\test-app\app.py "US4 checkpoint QA probe"` | Repository-local test app prints the supplied task | `Task: US4 checkpoint QA probe`, exit 0 (QA). This proves the app ran, not progression behavior |
| QA source/package hash and byte comparison | Packaged Factory Lead profile matches source | Both SHA-256 values were `6291F159D4363DC93A2723DD4C5047F3BD7727A87752AE3ADDFA624C76D521B0`; bytes equal |
| Prior US3 manual acceptance | Show the default manual response to incomplete evidence | Lead presented the blocked US3 checkpoint; the owner explicitly accepted it and authorized US4. This is manual acceptance only, not the US4 separate auto-selected scenario |
| US4 quickstart automatic-continuation scenario | Separate run with explicit auto selection demonstrates clean and blocked behavior | **Not run**: no explicit run-local selection was made and no separate run was available |
| Final US4 checkpoint | Inspect the summary, then pause by default | Presented to the owner; owner replied “yes” and accepted with the documented limitation. Progression to US5 is manually authorized; no automatic mode was selected |

The focused suite verifies instruction text and packaging; it does not establish live agent behavior. Feature-level integration and F012 US5 checks were not run.

## QA and review

- **QA Engineer: PARTIAL.** The 29-test suite, repository-local app probe, and profile parity checks passed. The separate explicit-auto scenario was not exercised. QA identified no implementation defect.
- **Code Reviewer: PASS for the supplied US4 profile excerpt and corrected tests; PARTIAL for overall T020 review.** A separate artifact cross-check read the US4 guide and QA/review/summary reports and found no factual contradictions. The full plan was not read, and the separate auto-progression scenario remains untested. No blocking implementation defect was reported.
- **Runtime model telemetry:** unknown. Requested overrides were Engineer `gpt-6.2-sol`, QA `gpt-6.1-terra`, and Code Reviewer `claude-sonnet-5.5`.

See [qa.md](qa.md) and [review.md](review.md) for handoff details and limitations.

## Known issues and outstanding work

- No new known-issue IDs were created for US4.
- T020 remains open until the separate explicit-auto run and its clean/blocked progression outcomes are exercised and recorded.
- The US4 checkpoint was accepted by the owner with the verification limitation. The current run remains in default/manual mode; owner acceptance does not select automatic continuation.
- The prior US3 QA PARTIAL limitation remains recorded; the owner accepted that checkpoint explicitly.
- No test-app source changes, F012 US5 work, or F015 work were made.

## Changed paths

- `.gitignore` (added `.venv/` and `venv/`; preserved the existing user-added `/.test-workspaces`)
- `.github/agents/factory-lead.agent.md`
- `src/specfactory/assets/.github/agents/factory-lead.agent.md`
- `tests/unit/test_story_delivery_profiles.py` (untracked at the starting worktree)
- `specs/012-incremental-story-delivery/tasks.md`
- `specs/012-incremental-story-delivery/stories/us-003/summary.md`
- `specs/012-incremental-story-delivery/stories/us-004/qa.md`
- `specs/012-incremental-story-delivery/stories/us-004/review.md`
- `specs/012-incremental-story-delivery/stories/us-004/summary.md`

The starting worktree was already dirty and contained unrelated tracked and untracked files. Those were preserved. `test-app/app.py` was not changed.
