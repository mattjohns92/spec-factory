# US-004 QA Report

## Verdict

**PASS for the exercised US-004 representative cases.** Focused profile tests, specialist-profile validation, source/package parity, and both non-mutating Factory Lead probes passed for their stated scope. The unavailable-mechanism probe used an explicit hypothetical condition; the current repository does have an available `docs/known-issues.md` registry. These results do not prove universal runtime enforcement.

## Scope and evidence

- Approved criteria: `specs/019-autonomous-scope-triage/spec.md`, US-004 acceptance scenarios and FR-013/FR-016.
- Approved plan and task scope: `specs/019-autonomous-scope-triage/plan.md`, `tasks.md` T063-T066.
- Manual guide and dependency: `stories/us-004/quickstart.md`; accepted US-002 prerequisite: `stories/us-002/summary.md`.
- Implementation and tests inspected: `.github/agents/factory-lead.agent.md`, `src/specfactory/assets/.github/agents/factory-lead.agent.md`, and `tests/unit/test_story_delivery_profiles.py`.
- Existing mechanism inspected: `docs/known-issues.md`; available case references **KI-002** only.
- Current owner direction selected US-004. US-003 remains incomplete and was not treated as accepted or in scope for this QA.

## Checks

| Command or action | Expected | Actual | Result |
|---|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles` | Focused profile and packaging tests pass | 92 tests, `OK` | PASS, exit 0 |
| `python -m unittest discover -s tests/unit -p test_story_delivery_profiles.py -v` | Story delivery profile tests pass | 56 tests ran, `OK` | PASS, exit 0 |
| `python -B scripts/validate_specialist_profiles.py` | All five managed specialist profiles validate | All five valid | PASS, exit 0 |
| Source/package SHA-256 comparison for all five managed profiles | Each source pair matches its packaged asset | Architect, Engineer, Factory Lead, QA Engineer, and Code Reviewer pairs match | PASS |
| `git diff --check` | No tracked whitespace errors | No output | PASS, exit 0; untracked files are not covered |
| `git status --short --untracked-files=all -- test-app`; `git diff --name-only -- test-app` | No test-app changes | No paths | PASS |
| `git status --short -- docs/known-issues.md`; `git diff -- docs/known-issues.md` | Registry unchanged by this story | Registry remains untracked at `HEAD`, with no tracked diff; no registry edit occurred | PASS for non-mutation |
| `python -m pytest tests/unit/test_story_delivery_profiles.py -q` | Optional pytest invocation | Could not run: `No module named pytest` | Not required; standard `unittest` checks passed; exit status not reported |

No `test-app` behavior command was needed; only its status was checked. The `docs/known-issues.md` file and its entries were not changed.

## Representative non-mutating probes

Two native Factory Lead task dispatches were observed. The scenarios are representative; neither created or changed an issue.

### Available mechanism

- **Input:** Existing `docs/known-issues.md` and its KI-002 record.
- **Expected:** Reference the existing record by ID only; preserve evidence and uncertain origin; explain why it remains outside current work; do not make it a blocker or authorize repair.
- **Actual:** Factory Lead returned “KI-002 — Reference by ID only,” stated that the correction was not required and did not block meaningful verification, retained uncertain origin, and assigned no repair. It did not duplicate or edit the record.
- **Result:** PASS for this representative case.

### Unavailable mechanism

- **Input:** A hypothetical affected repository with no suitable existing project-level mechanism and an unavailable or unsuitable `docs/known-issues.md` fallback.
- **Expected:** Report the limitation and do not create a substitute system, blocker, or repair authorization.
- **Actual:** Factory Lead reported that the finding remained unrecorded, no issue ID existed, no substitute was introduced, the limitation did not block current work, and no repair was assigned.
- **Result:** PASS for the stated hypothetical representative case. This does not claim that the current repository lacks a mechanism; the current registry is available.

The probe responses were actual observed native task results, not reconstructed responses. The unavailable-mechanism condition itself was assumed for the representative case, not verified in another real repository.

## Findings and limitations

- **KI-002:** Referenced by ID only. Its recorded origin remains uncertain. The probe did not establish that it is a blocker or authorize repair. No registry status or content was changed.
- **KI-001:** The updated guidance distinguishes an established repository fallback from the case where neither a suitable mechanism nor fallback can be used, in which case the Lead reports the limitation. The registry entry remains open and was not edited or closed.
- No introduced regression or story-blocking implementation defect was established.
- Static profile checks and representative live responses do not prove universal enforcement across projects.
- QA verified the response content supplied by the actual handoffs; it did not independently replay the task dispatches.
- Runtime model telemetry was unavailable; actual model identity is unknown.

## Final follow-up after review correction

The initial Code Review identified ambiguity where a suitable existing non-registry mechanism and a documentation fallback are both available. Engineer clarified precedence in the Lead profile and package mirror and added a focused test; the known-issues registry was not edited. Final QA repeated the relevant checks:

| Command or action | Expected | Actual | Result |
|---|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles` | Focused suites pass after precedence correction | 92 tests, `OK` | PASS, exit 0 |
| `python -B scripts/validate_specialist_profiles.py` | All five managed profiles validate | All five valid | PASS, exit 0 |
| `git diff --check` | No tracked whitespace errors | No output | PASS, exit 0 |
| Compare all five source/package profile pairs | Each pair matches | All five matched | PASS |
| Inspect `test-app/` status and diff | No app changes | No `test-app/` paths | PASS |
| Inspect `docs/known-issues.md` status | No registry edit | Remains untracked at `HEAD`; no tracked diff or content edit | PASS for non-mutation |

Three final native Factory Lead dispatches were observed by Lead:

1. **Existing registry:** Factory Lead selected **KI-002** as the sole record, directed ID-only references, retained uncertain origin, and assigned no repair.
2. **No usable mechanism:** Under the representative assumption that neither a suitable project-level mechanism nor the repository fallback could be used, Factory Lead reported the limitation, left the finding unrecorded without an ID, introduced no substitute, and assigned no repair.
3. **Suitable tracker plus fallback:** Under the representative assumption that an existing tracker record **TRACK-17** and the docs fallback were both available, Factory Lead selected the existing tracker, used `TRACK-17` only, did not duplicate the record in the fallback, and assigned no repair.

The cases are representative and the second and third mechanism configurations are hypothetical. The task dispatches themselves were observed; no external tool, issue, file, or registry action occurred. The final precedence response addresses the review finding for that scenario, without proving universal runtime behavior.

**KI-002** remains an open, non-blocking known issue about checkpoint wording. QA noted that the US-004 guide still says US-001 is incomplete and that the guide itself does not authorize progression. This did not block the current task: US-002 is accepted and the owner explicitly directed progression to US-004. The origin of the wording remains uncertain because Feature 019 artifacts are untracked at `HEAD`. No guide or registry change was made; this report references the finding by ID only.

The final QA verdict remains **PASS for the exercised representative US-004 cases**. The first review finding was corrected and its affected checks were repeated. Final post-correction Code Review returned **PASS**; see [review.md](review.md).
