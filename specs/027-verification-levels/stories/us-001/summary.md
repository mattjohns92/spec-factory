# US-001 Summary: Three verification levels in the distributed Factory

**Status**: accepted by the owner on 2026-12-24 as it stands, with the limitations and deferred findings below. Later committed and pushed with US-002 on branch `027-verification-levels`; not merged or released.

Records: [quickstart.md](quickstart.md), [qa.md](qa.md), [review.md](review.md), [execution-report.md](execution-report.md).

## Baseline (T001)

- **Tree**: branch `027-verification-levels` at `21c9598`, with only `specs/027-verification-levels/` untracked.
- **Command**: `python -m unittest discover -s tests -t .`, run once, alone.
- **Outcome**: exit status 1. Ran 955 tests in 533 seconds: 2 failures, 1 error, 7 skipped.
- **Failures and error present before any change**:
  - `tests.unit.test_provider_asset_generation` `test_checked_in_package_assets_match_shared_sources`, subtests `.claude/rules/software-factory.md` and `.github/instructions/software-factory.instructions.md`: CRLF against LF byte comparison.
  - `setUpModule (tests.integration.test_public_distribution)`: the offline wheel build fails on the space in the repository path.

## What changed (T002 to T008)

27 tracked files, all uncommitted on `21c9598`:

- `factory-source/shared/factory-policy.md` and its four outputs (`.claude/rules/software-factory.md`, `.github/instructions/software-factory.instructions.md`, root and `src/specfactory/assets/`): the story-completion clause now reads "run story verification once when the coherent story is complete, against the delivered tree", and one new bullet defines the three levels.
- `factory-source/shared/skills/factory-handoff/SKILL.md` and its four copies: one sentence in the assignment paragraph and one in the result paragraph.
- Four copies each of the Engineer, Lead, QA and Code Reviewer profiles (`.claude/agents/`, `.github/agents/`, root and packaged). The root Copilot Lead file was edited by hand and still differs from the packaged copy.
- `tests/unit/test_story_delivery_profiles.py`: 18 new tests (97 in the module); replaced 026 assertions are equal or stronger, and the cap test now covers 26 files.

The Copilot Lead copies grew by 1,139 characters each (root 41,519 bytes, packaged 36,967 bytes). No test limits their size.

## Verification (story verification, broadened: verification rules changed)

| Check | Who | Outcome | Exit |
| --- | --- | --- | --- |
| `python scripts/generate_provider_assets.py` at completion | Engineer | no file changed | 0 |
| `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles` | Engineer, repeated by QA | 171 tests, OK | 0 |
| `python -m unittest discover -s tests -t .`, once, after the last edit | Engineer | 973 tests, 0 failures, 1 error (the baseline `setUpModule` error), 7 skipped; no new failure | 1 |
| Install v0.7.0 (local tag) into a disposable `test-app/` copy for both providers, refresh to this build, hash before and after | Engineer, checked by QA | nine constitution, project-instruction and settings files identical at all four points; 12 refreshed files byte-identical to the packaged assets | 0 |
| Seven live Claude Code runs covering the six representative assignments | Engineer, read by QA | all matched the guide; total USD 0.213 (authorised: of the order of USD 1.65) | 0 |
| Ten hand mutations in a scratch copy | QA | 9 caught, 1 survived (QA F1) | n/a |

The two baseline line-ending failures did not occur in the delivered-tree run. That is not a fix: regeneration left four policy files with LF endings in the working tree, git will convert them back, and the two failures are expected to return.

**QA verdict**: PASS, with limitations; no blocking finding. **Code Review verdict**: no blocking defect.

This story is not the final story of the feature, so feature-completion verification does not apply here. It is assigned to US-002.

## Findings and disposition

All findings were triaged as non-blocking, so no remediation cycle was started.

| Finding | Origin | Disposition |
| --- | --- | --- |
| Engineer has no role sentence about broadening when a policy risk appears mid-story; scenario 7 for the Engineer rests on the shared policy (Review N1, QA F2) | Introduced, consistent with the plan | Deferred, optional. Both reviewers assessed scenario 7 as met. A half-sentence in the four Engineer copies would close it; offered to the owner at the checkpoint. |
| Phrase tests do not detect an added sentence requiring broad runs on every story (QA F1); some tests weaker than their names (Review N6) | Introduced | Deferred, optional |
| `qa.md` reliance statement from Lead Decision 2 has no instruction sentence (Review N2) | Introduced | Deferred, optional; QA's existing reporting rule covers it |
| Release sentence says "owner authorization", not "explicit" (Review N3) | Introduced | Deferred, optional |
| "Approved requirements" not named among what prevails (Review N4); FR-013's "no new framework" rests on existing Engineer limits (Review N5) | Introduced | Deferred, optional |
| Line-ending dependence of the two baseline failures (Review N7, QA F3) | Pre-existing, environmental | Not in scope; reported |
| `tests.integration.test_public_distribution` cannot run from a path containing a space (Review N8, QA F4) | Pre-existing | Not in scope; reported to the owner |

## Limitations (unverified behaviour)

- The live runs were single-turn Lead planning exercises on one model, one sample each. No specialist was dispatched and no check executed in them. How Engineer and QA behave under the new wording is unverified.
- The Copilot runtime was not exercised. Copilot assets are verified for presence, consistency and wording only.
- Scenarios 6 (feature ends early or gains a story) and 8 (a failure suggesting a wider problem) are verified by wording and tests only.
- Delivery through a built wheel is not exercised by the integration tests on this machine; it rests on `tests.unit.test_public_package` and the install from source.
- The effect on real stories (SC-006) is measured after release.
