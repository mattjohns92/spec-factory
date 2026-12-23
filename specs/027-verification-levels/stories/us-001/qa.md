# US-001 QA

**QA**: QA Engineer (read-only on the repository; mutations in a scratch copy only). **Date**: 2026-12-24.
**Verification level**: story verification.
**Code state tested**: branch `027-verification-levels`, `21c9598` plus the uncommitted US-001 changes (27 modified files). The working-tree diff matched the saved diff at the start and end of the QA run.

## Verdict

**PASS, with limitations. No blocking finding.** All 17 acceptance scenarios are met by the delivered wording. Scenarios 6 and 8 are verified by wording and tests only.

## Commands and actions

| # | Command or action | Outcome | Exit |
| --- | --- | --- | --- |
| 1 | `git status --short`, `git diff --stat`, hash comparison with the saved diff | 27 modified, 720 insertions, 119 deletions; diff identical | 0 |
| 2 | Generator no-op, by importing `rendered_files()` and comparing bytes (the generator itself was not executed, because it writes files) | 18 rendered files, 0 mismatches against packaged and root copies | 0 |
| 3 | `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles` | 171 tests, OK | 0 |
| 4 | `cmp` of root against packaged for the 12 policy, role and skill files, and a sentence-level comparison against HEAD | the same sentences were added and removed in all four copies of each role; the root Copilot Lead still differs from the packaged copy and carries the same rules | 0 |
| 5 | Phrase and sentence search over 99 distributed files | zero hits for the removed phrases, "all suites", "continuously", "every suite", "once per feature", "end of the feature"; the 29 sentences mentioning full suite, E2E, whole-application, regression suites or expensive were read and none caps a suite, defers a failure, requires every suite per story, moves testing to the end of a feature, or sets a numeric threshold | 0 |
| 6 | Ten hand mutations in a scratch copy, each followed by `python -m unittest tests.unit.test_story_delivery_profiles` | 9 caught, 1 survived (F1) | n/a |
| 7 | Installed-check evidence: hash files, re-hash of the installed copy, `cmp` of the 12 installed files, read of all seven live prompts and outputs | hashes identical; installed files byte-identical to the packaged assets for both providers; all seven "matched" verdicts justified | 0 |
| 8 | Read of the full-suite log and the baseline log | no new failure | n/a |

Tools and permission lines of the Code Reviewer and QA files are unchanged. No constitution file changed.

## Reliance on Engineer evidence

- **Re-ran**: the focused 171 tests, and the generator no-op in read-only form.
- **Relied on after inspection**: the full-suite log (973 tests, 0 failures, 1 baseline error, run after the last edit), the baseline, the install, refresh and hash sequence, and the seven live outputs. The full suite was not rerun because the tree was unchanged and the log current. No new paid live runs were made.

## Findings (all non-blocking)

| # | Finding | Severity | Origin |
| --- | --- | --- | --- |
| F1 | The phrase tests do not detect an added sentence that requires broad runs on every story (appending "and run the full E2E suite on every story" to one Engineer copy left all 97 tests passing). SC-001's "no sentence implies" rests on the reading check. | Low | Introduced (coverage limit of the new tests) |
| F2 | Scenario 7 for the Engineer role rests on the shared policy only; "Follow the verification level and scope stated in the assignment" could be read as a ceiling when a risk appears mid-story. Assessed as met, because the policy binds every role. | Low | Introduced, consistent with the approved plan |
| F3 | The two baseline line-ending failures are absent only because four policy outputs are currently LF on disk; git will convert them and the failures will return. Not an improvement. | Low | Pre-existing, environmental |
| F4 | `tests.integration.test_public_distribution` did not run in the baseline or the delivered tree (module setup fails on the space in the repository path), so delivery through a built wheel is shown only by `tests.unit.test_public_package` and the install from source. | Low for this story | Pre-existing |

Observations: scenario 15's "does not introduce a new framework" and the slow-broad-command edge case have no dedicated sentence and rest on existing Engineer scope limits.

## Limitations

- The live runs were seven single-turn Lead planning exercises on one model (Sonnet), one sample each. No specialist was dispatched, no check executed and no `summary.md` written. Engineer and QA runtime behaviour under the new wording is unverified.
- The Copilot runtime was not exercised; Copilot assets are verified for presence, consistency and wording only.
- `test-app/` has no test suites; the check inventory was described in the prompts.
- The order in which the hash files were written could not be proved independently; timestamps, commits and the refresh backup are consistent with the reported order.
