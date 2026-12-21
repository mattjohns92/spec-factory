# US-004 Summary: Analytics accuracy corrections

**Status**: **Accepted by the owner 2026-12-22.** It was presented as ready with limitations, after the owner-requested option A refinement. It was committed on acceptance, as proposed at the checkpoint, and not pushed.
**Risk tier**: Medium (plan Risk Tier).
**Tree**: branch `026-factory-efficiency`, HEAD `38e327b`, plus the uncommitted US-004 changes. Nothing is committed or pushed.
**Records**: [execution-report.md](execution-report.md), [qa.md](qa.md), [review.md](review.md). Acceptance guide: [quickstart.md](quickstart.md).

## Delivered (T022–T027, FR-022 to FR-027, SC-006)

- **Interruptions (FR-022)**
  - `record return ... --interrupted usage-limit|session-end|unknown` stores an optional `interrupted` field.
  - A bad value or no value warns where appropriate and is stored as `unknown`, and the command exits 0.
  - In reports, interrupted intervals are shown as "elapsed with interruption; active portion unknown". They are kept out of active time and concurrency, and each affected row says so.
  - All four Lead profiles document the flag.
- **Duration kinds (FR-023)**
  - Section A gains a Kind column: measured active, dispatch-to-return elapsed, waiting or interruption, cumulative checks, concurrent specialists or check runs, and unknown.
  - Unmarked intervals over 4h are flagged in B, F and G, with their values unchanged.
  - A new row shows time with two or more check runs overlapping.
- **Derived check scope (FR-024)**
  - `check_scope(command)` returns whole-suite, targeted or unknown.
  - Section D shows the derived scope beside the declared class. Disagreements, and commands recorded under several classes, are disclosed in D and G.
  - Reruns are matched by command.
  - The per-pass full-suite count uses derived whole-suite test runs.
  - The identical-failure flag is kept.
- **Missing telemetry (FR-025)**: when Engineer or QA returns exist with no check runs, A, D, G and `summary` say "check telemetry missing" instead of showing zero.
- **Cycles and dispatches (FR-026)**
  - Section C explains count differences: cycles addressed together, a cycle with no remediation dispatch, or a dispatch with no cycle.
  - Purpose conflicts are flagged as "possibly a re-review or rework" when all of these hold:
    - a role is dispatched as `initial`;
    - it was already dispatched strictly earlier;
    - a cycle or remediation dispatch was recorded after that earlier dispatch;
    - its latest return was not marked interrupted.

    Counts are unchanged.
  - The four Lead profiles define `initial`, `verification` and `remediation` (owner refinement, option A).
- **Compatibility (FR-027)**
  - Old records still report, with unknown values shown as unknown.
  - Unrecognised event types are ignored and counted.
  - `summary` gains "Whole-suite test runs (derived)", "E2E runs" (heuristic, test runs only) and a "Check telemetry missing" list.
  - No new storage.
- **Fixtures (T022, D1 Option B)**: `tests/fixtures/analytics/` holds:
  - neutralised copies of three Lyniq records: story keys, summaries and outcomes neutralised; timings, commands, exits and counts identical, as QA confirmed field by field;
  - a copy of US-005 marked as interrupted;
  - old-format and unknown-type fixtures.

## Changed paths

- `scripts/factory_events.py`, and `src/specfactory/assets/scripts/factory_events.py` (byte-identical)
- `.claude/agents/factory-lead.md`, `src/specfactory/assets/.claude/agents/factory-lead.md`, `.github/agents/factory-lead.agent.md`, `src/specfactory/assets/.github/agents/factory-lead.agent.md`. Each gains the `--interrupted` clause and one sentence defining the purposes.
- `README.md` (Execution Reports section: rerun equivalence, new summary measures, `--interrupted`)
- `tests/unit/test_factory_events.py` (25 new tests; 3 existing expectations extended for relabelled or added columns; one round-1 test inverted by the owner refinement; none removed)
- `tests/fixtures/analytics/*.jsonl` (6 new files)
- Story records: `stories/us-004/{qa.md,review.md,summary.md,execution-report.md,execution-events.jsonl}`; `tasks.md` (T022–T027 checked)

## Verification

| Check | Outcome |
| --- | --- |
| Focused modules (Engineer, initial) | 263 tests OK, exit 0 |
| Full suite (Engineer, initial tree) | 945 tests, 0 failures, 1 known error, 7 skipped |
| QA round 1 | PASS WITH FINDINGS, 1 blocking (F1). Quickstart 1–8 PASS |
| Code Review round 1 | PASS WITH FINDINGS, 1 blocking (same F1) |
| Remediation cycle 1 (`unmet-criterion`) | F1 plus 5 small authorised accuracy items. 270 focused tests OK, exit 0 |
| QA round 2 (focused) | PASS. 270 focused tests OK. Planted and fixture purpose-conflict cases are correct; quickstart 2–5 and 8 PASS |
| Code Review round 2 (focused) | PASS WITH FINDINGS, none blocking |
| Full suite (Lead, after remediation 1, nothing else running) | 952 tests in 599s, 0 failures, 1 known error, 7 skipped. Superseded by the run below |
| Owner refinement, option A (cycle 2, `requirements-gap`) | Engineer: 273 focused tests OK. `cmp` shows the copies identical. Fixture reports differ only in the timestamp and the three intended wording lines |
| QA round 3 (focused) | PASS. 14 planted and fixture stories behave as intended. Quickstart steps 4–5 PASS |
| Code Review round 3 (focused) | PASS, none blocking |
| **Full suite (Lead, final tree, nothing else running)** | `python scripts/factory_events.py run --class full-suite --role factory-lead -- python -m unittest discover -s tests -t .`: **955 tests in 553s, 0 failures**, 1 error (`test_public_distribution` setUpModule, space in repo path, same as baseline), 7 skipped. Exit 1, caused only by that known error. This run is newer than the last code change |
| Lyniq Studio read-only | The Engineer reported the three source hashes and git status unchanged |
| UX review | Not applicable (plan: UX not applicable) |

The final full-suite run is newer than the last code change.

## Deferred findings (non-blocking)

- **Purpose-conflict edge cases (round 3)**:
  - an interrupted later pass also exempts a genuine re-review (QA N1, Review N1);
  - an `initial` dispatch for new work after an unrelated cycle can still be flagged, with the "possibly" wording (Review N2);
  - two edge cases have no test (Review N3).
- **Distinct suites counted as redundant (Review F2)**: running the unit, integration and e2e whole suites once each in one pass counts as "N full-suite runs within one pass", and as potentially redundant. This follows the plan's literal metric. Changing it needs an owner decision.
- **Smaller gaps:**
  - Review F7: a shortened command can be labelled targeted;
  - Review F8: a session resume inside an unmarked interval is not inferred;
  - QA F3: `npm.cmd` and `npm` are matched as different commands;
  - QA F4: `&&` chains are labelled targeted;
  - QA R1-3 and Review N3: a partly unknown whole-suite count is a disclosed lower bound, and section D prints 0 beside "scope unknown: N";
  - Review N4: section D's E2E line is not labelled heuristic;
  - the overlapping check-runs row prints `0.0s` rather than `0s`.
- **Fixture commands (Review F9, QA F6)**: they keep app-specific test paths and one home-shortened scratch path, as D1 Option B keeps commands. No secrets or usernames.

## Limitations

- No live Claude or Copilot runtime was used to check that Lead actually records `--interrupted`. Only the static profile text and tests were checked.
- `check_scope` and the E2E count are heuristics, tested on a representative sample. Unclear cases report `unknown`.
- The 4h long-interval threshold is fixed (Lead Decision 3).

## Owner attention

The owner chose option A at the first checkpoint, and that refinement is complete: the purpose-conflict false positives are removed and the purposes are defined in the Lead profiles. The remaining edge cases are listed under Deferred findings.

## Execution analytics

See [execution-report.md](execution-report.md): recorded with `--provider claude` from story-start, through the first checkpoint and the owner's resume, to this checkpoint. There were 2 cycles: `unmet-criterion` (F1) and `requirements-gap` (the owner refinement). The recording commands all exited 0.
