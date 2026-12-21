# US-004 QA: Analytics accuracy corrections

**Risk tier**: Medium (plan Risk Tier). **Tree**: HEAD `38e327b` plus the uncommitted US-004 changes.
**Scratch location** (not committed): `C:/Users/matt/AppData/Local/Temp/claude/s/038881959948/scratchpad/qa-us004`, with probe scripts `probe_scope.py`, `cmp_fixtures.py` and `cmp_text.py` beside it.

## Round 1 (QA Engineer, 2026-12-22)

**Verdict**: PASS WITH FINDINGS, **1 blocking** (F1).

### Checks

| Check | Command or action | Outcome |
| --- | --- | --- |
| Focused modules | `python -m unittest tests.unit.test_factory_events tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles` (via `factory_events.py run`) | 263 tests OK, exit 0 |
| Quickstart step 1 | `python -m unittest tests.unit.test_factory_events` | 110 tests OK, exit 0 |
| Packaged script | `cmp scripts/factory_events.py src/specfactory/assets/scripts/factory_events.py` | Identical |
| Lead profiles | Comparison of the copies, and `git show HEAD:` for the Copilot pair | The `.claude` pair is byte-identical. The `.github` pair already differed at HEAD, and the added clause is identical in both |
| Quickstart steps 2–8 | `report` and `summary` on fixture copies in a scratch repository | All PASS, exit 0 (details below) |
| Fixtures vs real Lyniq records (read-only) | Field-by-field comparison | Event counts 97, 66 and 83 match. Only `story`, `summary` and `outcome` differ. The interrupted copy differs only by `interrupted: usage-limit` on line 31 |
| Full suite | Not rerun by QA | The Engineer's result was relied on (945 tests, 0 failures, 1 known environmental error, 7 skipped) |

### Quickstart results

- **Step 2**: Section A has Kind labels. The 12h 15m interval is flagged "possibly includes waiting", with its value unchanged. The report says "check telemetry missing … not zero".
- **Step 3**: the interval reads "12h 15m elapsed with interruption: usage-limit; not active time, active portion unknown". Cumulative specialist time falls from 21h 27m to 9h 12m, and the report says it excludes 1 interrupted interval.
- **Step 4**: every bare `npm run test:unit` run is whole-suite. A focused-unit run that derives as whole-suite is disclosed in D and G. The identical failure at 19:35 and 20:32 is still flagged. The 3 cycles against 2 dispatches are explained, and the UX `initial` dispatch at 20:50:45 is flagged.
- **Step 5**: the 4 cycles against 3 dispatches are explained (2 cycles were addressed by one dispatch).
- **Step 6**: a valid value is stored. `bogus`, wrong-case and empty values warn and are stored as `unknown`. The flag is ignored on a dispatch. All exit 0.
- **Step 7**: both reports generate. The report says 3 events of unrecognised types were ignored.
- **Step 8**: no files were written. US-005 shows unknown, not 0, and is listed under "Check telemetry missing".
- **Edge cases**: exactly 4h is not flagged, and 4h plus 1 ms is flagged. Unknown is never shown as zero. The identical-failure flag holds when one command is recorded under different classes. Redaction is intact, with no redaction code changed. The check-scope sample is in the probe script listed above.

### Findings

1. **F1, blocking.** A re-review recorded `initial` after a remediation dispatch is not flagged as a purpose conflict, nor is a repeated reviewer `initial` dispatch with no cycle. This is FR-026's own example. Origin: introduced in US-004 (`_cycles_and_dispatches`).
2. **F2, non-blocking.** A hand-edited `interrupted` value that is not a string, or not in the allowed list, is shown raw instead of as `unknown`. Origin: US-004.
3. **F3, non-blocking.** `npm.cmd run test:unit` and `npm run test:unit` are matched as different commands for reruns. Origin: US-004 (planned heuristic).
4. **F4, non-blocking.** `check_scope("npm run test:unit && npm run lint")` returns targeted, not unknown. Shell forms are stored as `[inline code]`, so real records are unlikely to contain this. Origin: US-004.
5. **F5, informational.** The warning for an invalid `--interrupted` value echoes it to stderr. This matches the existing warnings, and nothing is stored.
6. **F6, informational.** Fixture commands keep path segments from the source project. D1 Option B keeps commands, and no username appears.

### Limitations

- No live-provider runtime check of Lead using `--interrupted`.
- The check-scope derivation is heuristic and was tested on a representative sample.

## Round 2: focused re-check after remediation 1 (QA Engineer, 2026-12-22)

**Verdict**: PASS. No blocking findings. Scratch: `C:/Users/matt/AppData/Local/Temp/claude/s/038881959948/scratchpad/qa-us004-r1`, with `plant3.py` for false-positive probes.

| Check | Outcome |
| --- | --- |
| Focused modules (the same five, via `factory_events.py run`), run once | 270 tests OK, exit 0 |
| `cmp` of the root and packaged script, and of the `.claude` Lead pair | Identical |
| Planted re-review recorded `initial` after a cycle and a remediation dispatch | Flagged (F1 resolved) |
| Planted repeated reviewer `initial` with no cycle | Flagged |
| Engineer `initial` parts with a verification dispatch between them | Not flagged |
| Fixtures 005 US-004, 005 US-005, the interrupted copy, and 006 US-001 | Exactly one conflict (006 UX at 20:50:45.891Z); none in the others |
| Hand-edited `interrupted` values (`True`, a dict, an odd string) | Shown as `unknown`, and no raw value appears (QA F2 resolved) |
| Section A disclosures, summary unknown whole-suite count, E2E test-run filter, README text | As intended and accurate |
| `record return --interrupted` with no value, a valid value, and `bogus` | Stored `unknown`, `usage-limit`, and `unknown` after a warning; exit 0 |
| Quickstart steps 2–5 and 8 | Still PASS. Step 8 wrote nothing (hashes compared) |

### Findings (all non-blocking)

1. **R1-1.** Rule (a) flags some correctly recorded sequences:
   - a UX design dispatch followed by the first UX review, both `initial`;
   - two parallel QA dispatches for different parts, both `initial` (the text then cites the same timestamp).

   Counts are unchanged; only the advisory note in C and G is wrong. The root cause is that the Lead guidance does not define which purpose a first review uses. Origin: US-004 remediation.
2. **R1-2.** Rule (b) flags an Engineer `initial` for a new part when it directly follows a remediation dispatch. That sequence is ambiguous and uncommon. Origin: US-004 remediation.
3. **R1-3.** When only some check scopes are unknown, the derived whole-suite count is a disclosed lower bound, not unknown. The report's D section shows 0 alongside "derived scope unknown: N" even when every scope is unknown. Origin: US-004.

### Limitations

- The full suite was not run by QA; Lead ran it (see `summary.md`).
- Quickstart step 7 was not re-run.
- No live provider was used.

## Round 3: owner refinement, option A (QA Engineer, 2026-12-22)

**Owner adjustment** (given at the checkpoint as "A"): fix the purpose-conflict false positives before acceptance:
- define the three dispatch purposes in the four Lead profiles;
- no flag after an interrupted return;
- softer wording.

Lead classified this as a minor refinement within FR-026.

**Verdict**: PASS. No blocking findings. Scratch: `C:/Users/matt/AppData/Local/Temp/claude/s/038881959948/scratchpad/qa-us004-r2` (with `plant4.py`).

| Check | Outcome |
| --- | --- |
| `report` on 14 planted and fixture stories | All exit 0. Each result is listed below |
| Lead sentence | Present in all four profiles. The `.claude` pair is byte-identical. The `.github` pair difference is unchanged from HEAD |
| `cmp` of the root and packaged script | Identical |
| Focused modules (the same five, via `factory_events.py run`) | 273 tests OK |
| Quickstart steps 4 and 5 | PASS |

Results on the 14 stories:
- **006 US-001**: exactly one conflict (UX at 20:50:45.891Z), in the new wording.
- **005 US-004 and US-005**: no conflicts.
- **The FR-026 example** (a re-review recorded `initial` after a cycle and a remediation dispatch): flagged.
- **Former false positives, now not flagged**:
  - UX design followed by the first UX review;
  - parallel QA parts;
  - Engineer parts with a verification dispatch between them;
  - a reviewer re-dispatched after an interrupted return.
- **Still flagged, as intended**:
  - an Engineer `initial` dispatch straight after a cycle;
  - a completed resume after an interruption, then rework, then `initial`;
  - two parallel `initial` re-reviews after rework.

### Findings (non-blocking)

1. **N1.** False negative: when a reviewer's most recent return was marked interrupted and rework follows, a re-review recorded `initial` is not flagged. This needs both a mis-recorded purpose and an interruption marker; the owner directed the exemption; and the flag is advisory. Origin: this refinement.
2. **N2.** A repeat review recorded `initial` with no rework in between is no longer flagged. This is by design, and documented in the docstring and a test.

### Limitations

- The full suite was not run by QA; Lead ran it (see `summary.md`).
- Quickstart steps 1–3 and 6–8 were not re-run; their code paths are unchanged.
- No live provider was used.
