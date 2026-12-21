# US-004 Quickstart: Analytics accuracy corrections

**Objective**: reports keep the kinds of time separate, mark interruptions, derive each check's scope consistently, disclose missing telemetry, and explain the difference between cycles and dispatches. Older records still work.

**Prerequisites**:
- the US-004 build;
- the fixtures in `tests/fixtures/analytics/`;
- a scratch directory with fixture copies under `specs/<feature>/stories/us-NNN/execution-events.jsonl`.

## Steps and expected results

1. Run `python -m unittest tests.unit.test_factory_events`.

   **Expected**: pass.
2. Run `report` on the unmarked US-005 copy.

   **Expected**:
   - durations are labelled by kind;
   - the 12h 15m Engineer interval is flagged as possibly including waiting, and its value is unchanged;
   - the report says "check telemetry missing", not zero check time.
3. Run `report` on the marked copy (`interrupted: usage-limit`).

   **Expected**: the interval is shown as elapsed with an interruption, it is not counted as active time, and its active portion is unknown.
4. Run `report` on the 006 US-001 copy.

   **Expected**:
   - every `npm run test:unit` run has the derived scope whole-suite, with the declared classes shown and any disagreements disclosed;
   - the identical-failure flag (19:35 and 20:32, unchanged tree) is still present;
   - the 3 cycles against 2 dispatches are explained (one tooling-failure cycle had no Engineer dispatch);
   - the UX dispatch recorded as `initial` at 20:50:45 is flagged as a purpose conflict.
5. Run `report` on the US-004 copy.

   **Expected**: the 4 cycles against 3 dispatches are explained.
6. In the scratch directory, record a story start, a remediation dispatch, and a return with `--interrupted usage-limit`.

   **Expected**: the return event contains the field, and the command exits with 0. With `--interrupted bogus`, it warns and stores `unknown`.
7. Run `report` on an old-format record, and on a record with an unknown event type.

   **Expected**: both reports generate. Unsupported values are unknown, and the unknown event type is counted as a limitation.
8. Run `summary` on the three fixture directories.

   **Expected**: it prints a summary and writes nothing. Unknown values are not shown as zero.

**Limitations**:
- the scope derivation is heuristic, and reports `unknown` when it is unsure;
- the long-interval threshold is a fixed 4 hours;
- Lead must mark interruptions for the precise label to appear.
