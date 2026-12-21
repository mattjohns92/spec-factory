# US-003 QA: Multi-story Factory Retro

**Verdict**: PASS WITH FINDINGS (QA Engineer, 2026-12-22). No blocking findings.
**Risk tier**: Low. **Tree**: HEAD `f8a2e53` plus the uncommitted US-003 changes.
**Scratch location for live-run evidence**: `C:/Users/matt/AppData/Local/Temp/claude/s/525352624541/scratchpad` (not committed; the run A report contains Lyniq-specific wording, see plan D1).

## Checks

| Check | Command or action | Outcome |
| --- | --- | --- |
| Engineer focused modules | `python -m unittest tests.unit.test_factory_retro_skill tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles tests.unit.test_session_handoff_skill tests.unit.test_readiness_check` (via `factory_events.py run`) | 220 tests OK, exit 0 |
| QA focused module | `python -m unittest tests.unit.test_factory_retro_skill -v` | 22 tests OK, exit 0 |
| Copy consistency | `cmp` / `sha256sum` of the canonical skill against packaged `.claude`, `.github` and root `.claude`, `.github` | All 5 byte-identical |
| Live run A (SC-005, quickstart steps 2–3) | `claude -p "/factory-retro <three Lyniq story dirs>" --model sonnet --max-budget-usd 3 --allowedTools Read Grep Glob "Edit(docs/retrospectives/**)" "Write(docs/retrospectives/**)" "Bash(python scripts/factory_events.py summary:*)" --strict-mcp-config --no-session-persistence --add-dir <Lyniq>` in a disposable clone (Claude Code 2.1.354) | exit 0, $0.77. One dated report under `docs/retrospectives/` |
| Live run B (steps 6–7) | Same flags, single story: a scratch copy of Lyniq US-005 with one planted unknown event type `telemetry-flush` | exit 0, $0.41 |
| Live run C (step 1) | Same flags, no arguments | exit 0, $0.47 |
| Lyniq read-only (step 5) | `git status --porcelain` diff against the baseline; `sha256sum -c` of 19 story files; `ls docs/retrospectives`; `find -newer` baseline | Status identical (56 pre-existing entries), 19/19 hashes OK, no retrospectives dir, no newer files |
| Clones changed only by the report | `git status --porcelain --untracked-files=all` in each clone | Only the 6 delivered files plus one new report |
| Full suite (Lead, delivered tree) | `python -m unittest discover -s tests -t .` | See `summary.md` |

## Results by criterion

- **Scenarios 1 and 7, external read-only**: met.
- **SC-005 (run A)**: met. E2 → report E2; E5 → report E3 (US-001 unit run failed identically on an unchanged tree); E6 → E6; E8 → E4; E10 → I1 and E11 → I2, both under Instrumentation findings. Each recommendation names a target. Cited figures were spot-checked against the Lyniq records, and no invented values were found.
- **Scenarios 2, 3, 5 and 6**: met, with the minor gaps listed below. The seven questions are answered, and ranking covers impact, confidence, cost and regression risk.
- **Run B**: states that recurrence cannot be assessed, and ignores and lists the unknown event type.
- **Run C**: lists the records read (026 US-001, US-002) and those not treated as records.
- **Negative checks**: met. Unknowns stay unknown, redundancy is shown as candidates, there is a not-authorisation statement, and no other file changed.
- Run C's `summary` call was denied because the model inserted `python -B`, which did not match the harness allow pattern. QA judged this a harness limitation, not a skill defect. Runs A and B used `summary`.

## Findings (all non-blocking, Low)

1. Run A omits an explicit cause line in a few findings (I3, E1, E2, E4). This is model output variance; the skill already requires one.
2. Run A labels its blocking or optional assessment "inferred" only once, in Limitations, rather than on each item. Run B labels each item.
3. Run B dates its `summary` run 2026-12-21, which is likely unsupported metadata.
4. Run A's comparison table has no owner-interventions row; interventions are covered in prose only.

## Skipped and limitations

- Copilot runtime not exercised. Argument passing on Copilot is unverified; the `.github` copy is verified only as an identical static asset.
- Single sample per scenario; agent output is probabilistic. Runs used Sonnet.
- Run A covers E5 through the US-001 unit rerun, not the 34m 48s E2E failure.
