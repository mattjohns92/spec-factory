# Execution Report: 027-verification-levels/us-002

Generated 2026-12-23T21:35:11.461Z from 16 recorded event(s) in `execution-events.jsonl`. Sources: `recorder` = timestamps written by `factory_events.py` (Lead `record` events and `run` check runs); `hook` = native provider hooks; `unknown` = not measured. No value is estimated.

## A. Story summary

Each duration is labelled by kind: measured active (hook start to stop), dispatch-to-return elapsed (Lead-recorded; may include waiting), waiting or interruption, cumulative checks (sum of runs, overlaps counted twice), concurrent, or unknown.

| Item | Value | Source | Kind |
| --- | --- | --- | --- |
| Project | Spec Factory | repository | - |
| Feature | 027-verification-levels | recorder | - |
| Story | us-002 | recorder | - |
| Provider(s) | claude | recorder | - |
| Status | story ended at 2026-12-23T21:35:11.249Z | recorder | - |
| Sessions | 1 | recorder | - |
| First event | 2026-12-23T20:53:16.421Z | recorder | - |
| Last event | 2026-12-23T21:35:11.249Z | recorder | - |
| Wall clock, first to last event | 41m 55s | recorder | elapsed (reference) |
| Cumulative specialist time (dispatch to return) | 33m 47s | recorder | dispatch-to-return elapsed |
| Time with any specialist active | 30m 42s | recorder | dispatch-to-return elapsed |
| Time with two or more specialists active | 3m 04s | recorder | concurrent (specialists) |
| Recorded owner waiting (checkpoint to owner resume) | 10m 48s | recorder | waiting or interruption |
| Session gaps | 0s | recorder | waiting or interruption |
| Automated check time (sum of runs) | 13m 23s | recorder | cumulative checks |
| Time with two or more check runs overlapping | 0.0s | recorder | concurrent (check runs) |
| Unmeasured (Lead coordination and unrecorded work; not waste) | 24s | derived from recorder | unknown |
| Measurement coverage | 41m 31s of wall clock in recorded intervals (99% of wall clock); 3 of 3 dispatch(es) paired with a return; 6 check run(s); 0 hook event(s); sources present: recorder | recorder | - |

## B. Agent activity

| Role | Dispatches | Returns | Measured time | Purposes | Outcomes | Hook runs | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| code-reviewer | 1 | 1 | 3m 04s | initial 1 | No blocking findings; 6 non-blocking findings; 2 evidence... | 0 | recorder |
| engineer | 1 | 1 | 22m 40s | initial 1 | T012-T017 done; 557 focused OK; feature-completion run 98... | 0 | recorder |
| qa-engineer | 1 | 1 | 8m 02s | initial 1 | PASS; 5 minor non-blocking findings; summary statement pe... | 0 | recorder |

Work items:

- 2026-12-23T20:53:16.640Z engineer (initial, 22m 40s): US-002 T012-T018: run --reason, report and summary measures, tests -> T012-T017 done; 557 focused OK; feature-completion run 98...
- 2026-12-23T21:15:57.405Z qa-engineer (initial, 8m 02s): US-002 QA against quickstart and scenarios -> PASS; 5 minor non-blocking findings; summary statement pe...
- 2026-12-23T21:15:57.584Z code-reviewer (initial, 3m 04s): US-002 review of script, report and test diff -> No blocking findings; 6 non-blocking findings; 2 evidence...

## C. Engineering and verification cycles

Engineering passes: 1; QA passes: 1; Code Review passes: 1; remediation dispatches: 0; remediation cycles: 0 (source: recorder).

No remediation cycles were recorded.

## D. Automated testing

Total runs: 6; measured time: 13m 23s; declared full-suite runs: 1; repeated commands: 1; failed runs (non-zero or unknown exit): 1; runs with skipped tests: 1; potentially redundant runs: 1 (see F) (source: recorder). Whole-suite test runs (derived): 1; E2E runs: 0; declared class and derived scope disagree: 0; derived scope unknown: 1.

The derived scope is whole-suite when a suite script or runner runs without targets, targeted when it is given targets or filters, and unknown when unsure (heuristic). Runs of the same command are equivalent whatever class was declared.

Focused runs: 4 (4m 37s); broad runs: 1 (8m 46s); other runs: 1 (0.1s); full-application E2E runs: 0 (source: recorder; the three groups add up to the 6 total run(s)).

A focused run has the derived scope targeted. A broad run is a derived whole-suite test run that is also expensive: its declared class is component, integration, e2e, full-suite or build, or it took at least 60 seconds (a run without a recorded duration is judged by its class alone). A full-application E2E run is an E2E run with the derived scope whole-suite. Every other run, including one whose scope is unknown, is counted as other. Limits: the scope is derived from the command text; E2E runs are detected by the declared class or the command wording; a fast run declared full-suite is still counted as broad; check runs made outside `factory_events.py run` are not visible; and a reason is free text given when the check was run and is not verified.

| Role | Runs | Time | Focused | Broad | Other | Source |
| --- | --- | --- | --- | --- | --- | --- |
| engineer | 4 | 12m 04s | 2 | 1 | 1 | recorder |
| qa-engineer | 2 | 1m 19s | 2 | 0 | 0 | recorder |

| Class | Runs | Time | Non-zero or unknown exit | Source |
| --- | --- | --- | --- | --- |
| focused-unit | 4 | 4m 37s | 0 | recorder |
| full-suite | 1 | 8m 46s | 1 | recorder |
| other | 1 | 0.1s | 0 | recorder |

| Start | Role | Class (declared) | Scope (derived) | Command | Time | Exit | Counts (pass/fail/skip) | Tree vs previous equivalent run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-23T21:02:00.426Z | engineer | focused-unit | targeted | `python -m unittest tests.unit.test_factory_events` | 1m 14s | 0 | 135/0/0 (unittest) | first run |
| 2026-12-23T21:03:27.955Z | engineer | other | unknown | `python scripts/generate_provider_assets.py` | 0.1s | 0 | unknown | first run |
| 2026-12-23T21:03:35.528Z | engineer | focused-unit | targeted | `python -m unittest tests.unit.test_factory_events tests.unit.test_public_package tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles tests.unit.test_provider_asset_generation tes...` | 2m 05s | 0 | 557/0/0 (unittest) | first run |
| 2026-12-23T21:06:09.297Z | engineer | full-suite | whole-suite | `python -m unittest discover -s tests -t .` | 8m 46s | 1 | 980/1/7 (unittest) | first run |
| 2026-12-23T21:17:12.355Z | qa-engineer | focused-unit | targeted | `python -m unittest tests.unit.test_factory_events` | 1m 11s | 0 | 135/0/0 (unittest) | documentation-only change |
| 2026-12-23T21:22:20.465Z | qa-engineer | focused-unit | targeted | `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_public_package tests.unit.test_provider_asset_generation tests.unit.test_agent_profiles` | 7.3s | 0 | 171/0/0 (unittest) | first run |

Broad runs (1), each with the reason recorded when it was run. A missing reason blocks nothing and is not a finding by itself:

| Start | Role | Command (declared class) | Time | Outcome | Reason |
| --- | --- | --- | --- | --- | --- |
| 2026-12-23T21:06:09.297Z | engineer | `python -m unittest discover -s tests -t .` (full-suite) | 8m 46s | failed (exit 1) | feature-completion verification |

Failed checks and what followed (1 run(s) with a non-zero or unknown exit; each with the check runs recorded after it, up to the next run of the same command):

- 2026-12-23T21:06:09.297Z engineer `python -m unittest discover -s tests -t .` (broad, 8m 46s, exit 1): followed by 2 run(s) to the end of the record: `python -m unittest tests.unit.test_factory_events` (focused, 1m 11s, exit 0); `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_public_package tests.unit.test_provider_asset_generation tests.unit.test_agent_profiles` (focused, 7.3s, exit 0). The same command did not run again.

## E. Delivery friction

| Item | Count | Evidence |
| --- | --- | --- |
| Returns whose recorded outcome mentions failure (inferred from outcome text), and delegation-failure cycles | 1 | engineer at 2026-12-23T21:15:56.843Z |
| Repeated handoffs (same role and work summary dispatched again) | 0 | - |
| Owner interventions (checkpoint, owner resume) | 2 | 1 checkpoint(s), 1 resume(s); recorded waiting 10m 48s |
| Interruptions (session resumes, interrupted checks, returns marked interrupted, dispatches without return) | 0 | - |
| Environment or tooling problems (tooling-failure cycles, checks that could not start) | 0 | - |

Source: recorder. Only recorded events are counted.

## F. Potential improvements

Observed bottlenecks:

- Longest recorded work item: engineer dispatched at 2026-12-23T20:53:16.640Z, 22m 40s (54% of wall clock).
- Automated checks took 13m 23s (32% of wall clock); slowest run `python -m unittest discover -s tests -t .` at 2026-12-23T21:06:09.297Z, 8m 46s.

Suspected causes (suspected, not confirmed):

- None recorded.

Suggested investigations (candidates, not confirmed waste; a repeat can be legitimate):

- `python -m unittest tests.unit.test_factory_events` re-ran at 2026-12-23T21:17:12.355Z after only documentation changed since the run at 2026-12-23T21:02:00.426Z; 1m 11s.

## G. Limitations

- The derived scope is unknown for 1 check run(s) (command not recognised, inline code, an option whose value may be a target, or a shortened command).
- Focused, broad and full-application E2E figures are derived (see D): the scope comes from the command text, E2E runs are detected by the declared class or the command wording, and a fast run declared full-suite still counts as broad. Check runs made outside `factory_events.py run` are not visible. A broad-run reason is free text and is not verified.
- Test counts are unknown for 1 check run(s) whose runner output was not recognised; their duration and exit status are recorded.
- Hook events unavailable: no native provider hook events were recorded (normal when provider hooks are not installed or opted in, or the folder is not trusted); all timings are recorder-measured at Lead's turn boundaries, not at the specialist's internal start.
- Lead coordination time and any work not recorded as an event are unmeasured.
