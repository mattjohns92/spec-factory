# US-002 Quickstart: Analytics show focused and broad runs and why

**Objective**: a check run can carry a short reason. The story report shows focused and broad runs separately, counts full-application E2E runs, shows check time by role, and gives the reason for each broad run or "no reason recorded". The multi-story summary carries the same measures. Older records still work.

Here, a broad run is a derived whole-suite test run that is also expensive: its declared class is component, integration, e2e, full-suite or build, or it took at least 60 seconds (plan decision D1, option A). A focused run is one with the derived scope targeted. A full-application E2E run is an E2E run with the derived scope whole-suite. Every other run is counted as "other".

**Prerequisites**:
- the US-002 build;
- the fixtures in `tests/fixtures/analytics/`, including the new `focused-and-broad.jsonl` (story `002-sample/us-001`);
- a scratch directory with fixture copies under `specs/<feature>/stories/us-NNN/execution-events.jsonl`. Add `--root <scratch>` before the command name in the steps below.

## Steps and expected results

1. Run `python -m unittest tests.unit.test_factory_events`.

   **Expected**: pass.
2. In the scratch directory, run `record story-start --story <feature>/us-NNN --provider claude`, then `run --class e2e --role engineer --reason "shared authentication change" -- <command>`, using a short command that exits with 0 and then one that exits with a non-zero status.

   **Expected**: the command's output and exit status pass through unchanged. The check event in `execution-events.jsonl` contains the reason.
3. Run the same check without `--reason`, with `--reason` and no value, with an overlong reason, and with a reason containing a planted credential.

   **Expected**:
   - without `--reason`, the event has no reason field;
   - with no value, the run does not fail, its exit status is the command's, and the class and role are still recorded;
   - the overlong reason is clipped;
   - the credential is redacted;
   - any text is accepted, and nothing asks for approval.
4. Run `report` on the new fixture copy and read section D.

   **Expected**:
   - one line reading focused runs 4 (2m 17s), broad runs 3 (18m 30s), other runs 2 (35s), full-application E2E runs 2, adding up to the 9 total runs;
   - the by-role table shows engineer with 7 runs (19m 02s) and qa-engineer with 2 runs (2m 20s);
   - the "Broad runs" table has three rows, with the reasons "shared authentication change", "no reason recorded" and "project policy";
   - a by-role table with check time for Engineering and QA;
   - a "Broad runs" table listing each broad run with its role, command, duration, outcome and reason;
   - the broad E2E run that has no reason shows "no reason recorded";
   - the fast whole-suite unit run is not in the "Broad runs" table;
   - no targeted run is asked for a reason;
   - a "Failed checks and what followed" list shows the failed broad run and the targeted runs after it;
   - total runs, cumulative check time and repeated commands are still shown.
5. Read sections D and G of the same report.

   **Expected**: the limits are disclosed: scope is derived from the command text; E2E detection is by declared class or command wording; runs made outside the runner are invisible; a reason is free text and unverified.
6. Run `report` on the `006-us-001`, `005-us-004`, `old-format` and `unknown-event-type` copies.

   **Expected**:
   - every report generates;
   - broad runs show "no reason recorded", and no reason is invented;
   - the values that existed before this story are unchanged;
   - the unknown event type is still counted as a limitation.
7. Run `report` on the `005-us-005` copy.

   **Expected**: it still says "check telemetry missing", and the new measures are not shown as zero.
8. Run `summary` on the fixture directories.

   **Expected**:
   - the measures table and the Stories table include focused runs, broad runs and full-application E2E runs;
   - a story whose records cannot support a measure shows unknown, not zero;
   - nothing is written.
9. Read the eight Engineer and QA copies (`.claude/agents/` and `.github/agents/`, root and `src/specfactory/assets/`) and `README.md` where the runner is described.

   **Expected**:
   - after the runner sentence, one sentence asks for `run --reason` with a few words on an expensive whole-application run during story work, and says it is metadata, never an approval request;
   - "does not change which checks are required" is still there;
   - `README.md` mentions the optional reason.
10. Compare `scripts/factory_events.py` with `src/specfactory/assets/scripts/factory_events.py`. Then run `python -m unittest discover -s tests -t .` once, alone, and read `stories/us-002/summary.md`.

    **Expected**: the two scripts are byte-identical. The full suite has no new failure compared with the baseline. `summary.md` says "Feature-completion verification: ran", with the command, the outcome and the code state.

**Limitations**:
- scope is derived from the command text and is heuristic, so a run with an unknown scope is counted as "other", not as broad;
- "broad" depends on the declared class or a fixed 60-second reporting constant, so a fast whole-suite run declared `full-suite` is listed as broad and a slow run with an unknown scope is not;
- a reason is free text and is not checked against what actually ran;
- runs made outside `factory_events.py run` are invisible;
- whether agents give a reason is probabilistic, and it is not exercised in a live run in this story;
- a full-application E2E run that is detected only by its command wording, declared with a non-expensive class and shorter than 60 seconds, is counted as full-application E2E but not as broad;
- the comparison of real stories with the baseline (scenario 6, SC-006) needs the next three to five application stories and is not checked here.
