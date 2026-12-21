# US-003 Summary: Multi-story Factory Retro

**Status**: **Accepted by the owner 2026-12-22** (presented as ready with limitations). The owner instructed: commit, write a handoff, and do not start US-004.
**Risk tier**: Low (plan Risk Tier).
**Tree**: branch `026-factory-efficiency`, HEAD `f8a2e53`, plus the uncommitted US-003 changes.
**Records**: [execution-report.md](execution-report.md), [qa.md](qa.md), [review.md](review.md). Acceptance guide: [quickstart.md](quickstart.md).

## Delivered (T018–T020, FR-017 to FR-021)

`/factory-retro` was rewritten for multi-story analysis.
- It is still manual-only and read-only except for one new report, and needs no database, dashboard, telemetry server or transcript.
- **Scope**: with no arguments it discovers `specs/*/stories/*/` plus the current session. Named story directories, event files, feature folders or repository roots are accepted. External records are read only, and the report lists what was and was not read.
- **Evidence**: reports, event files and the read-only `factory_events.py summary`. `report`, `summary --output`, `record`, `run` and `hook` are forbidden. Staleness is noted, and unknown event types are ignored and listed as limitations.
- **Analysis**: compares passes by role, cycles and their reasons, check time by class, full-suite and E2E frequency, unchanged-tree reruns, repeated failures, delegation failures, and owner interventions and waiting. Each problem is marked recurring or one-off, and a single story is stated as "recurrence cannot be assessed". Instrumentation findings are kept separate from execution inefficiencies, and the blocking assessment is labelled "inferred".
- **Report**: answers the seven questions. Each finding has priority, confidence, classification, evidence, impact, cause with uncertainty, a specific target, and a measurable outcome. Recommendations are ranked by impact, confidence, cost and regression risk. Existing safeguards and destination rules are kept.

## Changed paths

- `factory-source/shared/skills/factory-retro/SKILL.md` (canonical)
- `src/specfactory/assets/.claude/skills/factory-retro/SKILL.md`, `src/specfactory/assets/.github/skills/factory-retro/SKILL.md` (generated)
- `.claude/skills/factory-retro/SKILL.md`, `.github/skills/factory-retro/SKILL.md` (root copies, byte-identical)
- `tests/unit/test_factory_retro_skill.py` (22 tests)
- Story records: `stories/us-003/{qa.md,review.md,summary.md,execution-report.md,execution-events.jsonl}`; `tasks.md` (T018–T020 checked)

## Verification

| Check | Outcome |
| --- | --- |
| Focused modules (Engineer) | 220 tests OK, exit 0 |
| Live retro runs A, B, C (Claude Code 2.1.354, Sonnet, disposable clones) | All exit 0; $0.77 + $0.41 + $0.47 = $1.65. SC-005 met in run A |
| Lyniq read-only | git status and 19 story-file hashes unchanged; no files written |
| Full suite, run 1 (Lead) | 930 tests: 1 failure (`test_install_workflow` A7 relocation), 1 known error, 7 skipped. The run overlapped with three live Claude sessions and QA filesystem scans |
| A7 isolated rerun | `RelocationTests` 2/2 OK |
| Full suite, run 2 (Lead, nothing else running, same tree) | **930 tests, 0 failures**, 1 error (`test_public_distribution`, space in repo path, same as baseline), 7 skipped |
| QA | PASS WITH FINDINGS, none blocking |
| Code Review | PASS WITH FINDINGS, none blocking |
| UX review | Not applicable (plan: UX not applicable) |

No remediation cycle was needed.

## Deferred findings (non-blocking)

- Review 1–2: restore "never rely on an inaccessible reference as sole support" and the small dropped safeguards ("do not imply an artifact proves an unobserved action", "do not claim verification beyond the evidence included") if the skill is edited again.
- Review 3: say how to report a discovered story folder with no execution records.
- QA 1–4: model-output variance in the live reports (missing cause line in some findings, blanket "inferred" label, an unsupported date, no interventions row). No skill change is proposed unless it recurs.
- Full-suite run 1: the A7 relocation test failed under concurrent load and passed in isolation and in a clean full run. Origin uncertain (likely a Windows file lock during `shutil.move`); it does not touch US-003 code.
- Harness note: allow-list prefixes do not match `python -B ...`, so run C could not call `summary` and derived its figures by hand, which it disclosed.

## Limitations

- Copilot runtime was not exercised; argument passing on Copilot is unverified (the `.github` copy is an identical static asset).
- One live sample per scenario; agent output is probabilistic; Sonnet was used for cost.
- The run A report is kept in the scratchpad, not committed, because it contains Lyniq-specific wording (consistent with D1). It can be committed under `docs/retrospectives/` if the owner wishes.
- Only three Lyniq stories exist as evidence (spec assumption).

## Owner attention

- Run A's top recommendation is a new Engineer guardrail against overwriting uncommitted work (the Lyniq 49-file incident). That issue is out of scope for this feature; the recommendation is not authorisation, and adopting it would be new work.
