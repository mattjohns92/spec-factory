# US-002 Summary: Analytics show focused and broad runs and why

**Status**: accepted by the owner on 2026-12-24, with the limitations and deferred findings below. Committed and pushed on branch `027-verification-levels` at the owner's direction; not merged or released. This is the final story of Feature 027.

Records: [quickstart.md](quickstart.md), [qa.md](qa.md), [review.md](review.md), [execution-report.md](execution-report.md).

## Feature-completion verification: ran

- **Command**: `python -m unittest discover -s tests -t .`, run once, alone, by Engineer through `scripts/factory_events.py run --class full-suite --role engineer --reason "feature-completion verification"`.
- **Code state**: branch `027-verification-levels`, commit `21c9598` plus the uncommitted US-001 and US-002 changes (recorded code tree `9117491037b21d4f`). The run started at 21:06:09 UTC on 2026-12-23, after the last code edit at 21:01:59 UTC. No code has changed since; QA's later runs record the same code tree.
- **Outcome**: exit status 1. Ran 988 tests in 525 seconds: 0 failures, 1 error, 7 skipped.
- **Comparison with the baseline** (955 tests, 2 failures, 1 error, recorded in `../us-001/summary.md`):
  - the 1 error is the baseline one, `setUpModule (tests.integration.test_public_distribution)`, the offline wheel build failing on the space in the repository path. That module did not run in either run;
  - the 2 baseline failures (CRLF against LF comparison of two policy outputs) are absent. This is not a fix: US-001's regeneration left those files with LF endings in the working tree, git will convert them back, and the failures are expected to return on a fresh checkout;
  - the 33 additional tests are the 18 added in US-001 and the 15 added in US-002;
  - no new failure.
- **QA**: relied on this run after confirming the unchanged tree and comparing the log with the baseline; it did not re-run it.

## What changed (T012 to T017)

- `scripts/factory_events.py` and the byte-identical `src/specfactory/assets/scripts/factory_events.py`: `run` accepts an optional `--reason`; report section D gains the focused, broad and other line with full-application E2E runs, a by-role table, a "Broad runs" table and a "Failed checks and what followed" list, with the limits disclosed; `summary` gains three measures.
- `tests/fixtures/analytics/focused-and-broad.jsonl` (new) and `tests/unit/test_factory_events.py` (15 new tests, 135 in the module; three existing whole-row assertions gained the three new column values).
- One sentence in the eight Engineer and QA copies (`.claude/agents/`, `.github/agents/`, root and packaged), and two paragraphs in `README.md`.

"Broad" follows owner decision D1 option A: a derived whole-suite test run that is expensive by declared class or by taking at least 60 seconds.

## Verification

| Check | Who | Outcome | Exit |
| --- | --- | --- | --- |
| `python -m unittest tests.unit.test_factory_events` | Engineer, repeated by QA | 135 tests, OK | 0 |
| Ten related unit modules together | Engineer; QA re-ran four of them (171 tests) | 557 tests, OK | 0 |
| `python scripts/generate_provider_assets.py` | Engineer | no file changed | 0 |
| New fixture report | Engineer, reproduced and recomputed by QA | focused 4 (2m 17s), broad 3 (18m 30s), other 2 (35s), full-application E2E 2, of 9 runs | 0 |
| D1 option A boundary cases on QA's own event file | QA | as defined, including 59.999 s other and 60 s broad | 0 |
| Old and new scripts on all seven fixture copies | QA | pre-existing report values unchanged; older broad runs read "no reason recorded" | 0 |
| `run --reason` behaviour, including no value, clipping and redaction | Engineer and QA | the command's output and exit status are never affected | the command's own |
| Feature-completion verification | Engineer | see above | 1 |

**QA verdict**: PASS. **Code Review verdict**: no blocking finding.

## Findings and disposition

All implementation findings were triaged as non-blocking, so no remediation cycle was started. QA's one record item (this file's feature-completion statement was not yet written) is resolved above.

| Finding | Origin | Disposition |
| --- | --- | --- |
| An unquoted multi-word reason is cut to its first word without a warning (Review 1) | Introduced | Deferred, optional; documented examples are quoted |
| A reason starting with `-` is dropped; `--r` is now an ambiguous abbreviation (Review 2, 3) | Introduced | Deferred, optional; documented usage spells `--role` in full |
| A story whose checks all have unknown scope shows focused 0 and broad 0 in the report but unknown in the summary (Review 4, QA 2) | Introduced, follows existing convention | Deferred, optional |
| Reason redaction equals that of existing summaries and misses some credential shapes and home paths (Review 5, QA 3) | Pre-existing helper | Not in scope; reported to the owner |
| Small duplication of the class-or-duration test (Review 6) | Introduced | Deferred, optional |
| A hand-malformed list-valued class stops the report (QA 4) | Pre-existing | Not in scope |
| `build` listed as an expensive class has little effect; README names the 60-second constant (QA 5, 6) | Introduced | Deferred, optional |

## Limitations (unverified behaviour)

- Whether agents actually give a reason on broad runs is not exercised in a live provider run.
- The Copilot runtime was not exercised.
- Delivery through a built wheel is not exercised on this machine: `tests.integration.test_public_distribution` cannot run from a path containing a space.
- Scope is derived from command text; a fast run declared `full-suite` is listed as broad, and a short E2E run detected only by wording and declared with a non-expensive class is counted as full-application E2E but not as broad.
- SC-006, the comparison of the next three to five real application stories with the baseline, is a post-release evaluation.
