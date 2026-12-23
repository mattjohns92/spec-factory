# US-002 QA

**QA**: QA Engineer (read-only on the repository; all scratch work outside it). **Date**: 2026-12-24.
**Verification level**: story verification, relying on the Engineer's feature-completion run for the full suite.
**Code state tested**: branch `027-verification-levels`, `21c9598` plus the uncommitted US-001 and US-002 changes. The US-002 diff against the accepted US-001 tree matched the saved diff (12 files, 668 insertions, 22 deletions, plus the new fixture). The recorded code-tree identifier of QA's runs equals that of the Engineer's full-suite run.

## Verdict

**PASS.** All six acceptance scenarios are met and there is no blocking implementation defect. QA noted one open record item: the feature-completion statement in `summary.md` did not yet exist when QA ran. Lead has since written it.

## Scenario results

| Scenario | Result |
| --- | --- |
| 1. Broad run with a reason is listed with role, command, duration, outcome and reason | Met |
| 2. Broad run without a reason shows "no reason recorded"; nothing blocks or asks | Met |
| 3. Totals, check time, focused and broad counts and time, full-application E2E, time by role, repeated commands, failed checks with what followed | Met |
| 4. A targeted run is not asked for a reason | Met |
| 5. Older records still generate; reasons not invented | Met |
| 6. The multi-story comparison includes the three measures | Met for the output; the real-story comparison (SC-006) is post-release |

## Commands and actions

| Check | Outcome | Exit |
| --- | --- | --- |
| `python -m unittest tests.unit.test_factory_events` | 135 tests, OK | 0 |
| `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_public_package tests.unit.test_provider_asset_generation tests.unit.test_agent_profiles` | 171 tests, OK | 0 |
| `run --reason` in a scratch root: command exiting 0 and 7; no reason; `--reason` with no value in two positions; 1,080-character reason; planted fake credentials; empty and whitespace reasons; equals form; repeated option; reason starting with `-`; pipe, backticks, HTML and non-ASCII text; unwritable events path; the US-001 script given `--reason` | output and exit status always the command's own; reason stored only when given; class and role kept; clipped to 200 characters; URL password, token and Bearer value redacted; nothing asked for approval | the command's own |
| `report` on the new fixture | focused 4 (2m 17s), broad 3 (18m 30s), other 2 (35s), full-application E2E 2, adding up to 9; engineer 7 runs (19m 02s), qa-engineer 2 runs (2m 20s); three broad rows with "shared authentication change", "no reason recorded", "project policy"; the 20-second unit run not listed as broad; limits disclosed in sections D and G | 0 |
| D1 option A on QA's own 15-run event file | 59.999 s whole-suite run is other, 60 s and 61 s are broad; expensive-class whole-suite runs are broad; long targeted runs are focused; unknown scope is other; typecheck, lint and build are other; groups add up to 15 | 0 |
| Independent recomputation script against every fixture | matches the reports | 0 |
| Old and new scripts on all seven fixture copies | every report generates; pre-existing lines differ only in the Generated timestamp and Project name; all 24 broad rows in older records read "no reason recorded"; the telemetry-missing stories gain no zero-valued measure | 0 |
| 27 odd single-check stories (missing, null, negative, string and huge durations; missing role and class; non-string reasons; 7,000-character command; non-numeric exit) | 26 generate; the one that does not is a list-valued class, which fails identically with the pre-change script | 0 |
| `summary` over seven fixtures | the three measures appear, unknown where unsupported; file hashes and `git status` unchanged, so nothing was written | 0 |
| Instruction sentence in the eight Engineer and QA copies and README | present once in each, in the right place; no number or cap wording; the 18 Lead, Code Reviewer, policy and handoff files identical to the accepted US-001 tree | n/a |
| `cmp` of the two script copies | identical | 0 |

## Reliance on Engineer evidence

- **Re-ran**: `tests.unit.test_factory_events`; four of the ten focused modules; the fixture report and its values, independently recomputed.
- **Relied on after inspection**: the ten-module focused set (557 tests), the generator no-op, and the feature-completion full-suite run. The full suite was not re-run: the tree is unchanged, the run started after the last code edit, and QA compared its log with the baseline. It shows 988 tests, 0 failures and the one baseline error (`setUpModule` of `tests.integration.test_public_distribution`); no new failure.

## Findings

| # | Finding | Severity | Origin |
| --- | --- | --- | --- |
| 1 | The feature-completion statement was missing from `summary.md` when QA ran. A Lead record, not an implementation defect. | Blocking for reporting the feature complete; since resolved by Lead | Pending record |
| 2 | For a story whose checks all have unknown scope, the report line shows focused 0 and broad 0 where the summary shows unknown. It follows the existing convention and is disclosed. | Minor, non-blocking | Introduced |
| 3 | Free-text redaction misses some credential shapes (`password=...`, an AWS-style key id). Identical to `record --summary`. | Minor, non-blocking | Pre-existing |
| 4 | A hand-malformed check event with a list-valued class stops the report with a warning. | Minor, non-blocking | Pre-existing |
| 5 | `build` is listed as an expensive class, but a build command is not a test run and is counted as other. Consistent with the definition. | Minor, non-blocking | Introduced |
| 6 | The README names the 60-second reporting constant; the agent instructions carry no number. | Non-blocking | Introduced |

## Limitations

- Whether agents actually give a reason in a live run was not exercised.
- The Copilot runtime was not exercised; asset text only.
- The comparison of real stories (SC-006) is post-release.
