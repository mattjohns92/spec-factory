# US-003 QA Report

## Verdict

**PARTIAL.** The current Factory Lead profile, package mirror, focused tests, and ten-case representative probe align with the written US-003 criteria. An owner-authorized temporary test-only correction cycle has now demonstrated a real QA finding, Code Review finding, bounded Engineer correction, affected QA recheck, and final review. The temporary test-app state was restored to its baseline. Other guide cases—particularly live unrelated-finding deferral and reassessment after repeated substantial corrections—remain represented only by hypothetical probe outcomes and static assertions. This is an evidence limitation, not evidence that the implementation fails.

US-003 is **not ready for owner acceptance** on this evidence. Do not claim universal runtime enforcement.

## Scope and inspected evidence

- US-003 criteria: `specs/019-autonomous-scope-triage/spec.md`
- Approved objective and dependencies: `specs/019-autonomous-scope-triage/plan.md`, `tasks.md`
- US-003 manual guide: `stories/us-003/quickstart.md`
- Predecessor acceptance: `stories/us-001/summary.md`, `stories/us-002/summary.md`
- Current changes inspected:
  - `.github/agents/factory-lead.agent.md`
  - `src/specfactory/assets/.github/agents/factory-lead.agent.md`
  - `tests/unit/test_story_delivery_profiles.py`
- Actual read-only Factory Lead probe transcript: `C:\Users\matt\AppData\Local\Temp\1796690362104-copilot-tool-output-d837d424254a407486f86614ba2afc97.txt`
- Test target context: `test-app/README.md` and `test-app/app.py`

The current tracked files also contain earlier Feature 019 work; this report does not attribute all content in them to US-003. The guide's predecessor wording was corrected by Factory Lead before implementation to require explicit summary-based acceptance. The guide itself is test guidance and does not accept US-003.

## Checks performed

| Command or action | Expected | Actual | Result |
|---|---|---|---|
| `python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles` | Focused profile/workflow tests pass | 90 tests; `Ran 90 tests in 6.570s`; `OK` | PASS, exit 0 |
| `python -B scripts/validate_specialist_profiles.py` | All five specialist profiles validate | `All five specialist profiles are valid.` | PASS, exit 0 |
| `git diff --check` | No tracked whitespace errors | No output | PASS, exit 0 |
| `python -B test-app\app.py "Write a test"` | App displays the supplied task name | `Task: Write a test` | PASS, exit 0 |
| `python -B test-app\app.py --numbered --uppercase "Write a test"` | App displays the numbered uppercase task | `1. Task: WRITE A TEST` | PASS, exit 0 |
| `git status --short -- test-app` | No app worktree paths | No output | PASS, exit 0 |
| `git diff --name-only -- test-app` | No tracked app diff paths | No output | PASS, exit 0 |
| Factory Lead source/package byte comparison | Profile copies match exactly | 26,534 bytes each; byte-identical | PASS, exit 0 |
| Read and assess the actual Factory Lead probe transcript | Outcomes align with the US-003 guide; actual and hypothetical evidence are distinct | Ten hypothetical cases cover correction, blockers, QA/review findings, unrelated work, follow-up, reassessment, unavailable evidence, and completion status. The actual prior US-002 correction cycle is separately identified. No specialists were dispatched in this probe. | PASS for representative decisions only; not live remediation evidence |
| Inspect US-003 source/test changes and acceptance guide | Current changes cover US-003 criteria and preserve exclusions | Bounded correction, consistent QA/review routing, affected rechecks, existing retry/reassessment, and honest partial status are present; package matches source | PASS for inspected written guidance and tests |

The Engineer-reported test-first baseline invocation exited 1 because three new behavior assertions failed against the pre-update profile while the existing retry/reassessment/checkpoint assertion passed. QA did not rerun or independently reproduce that baseline; raw failure output was not supplied.

## Probe outcomes and limitations

The actual Lead response aligns with the expected representative dispositions: routine in-scope corrections and direct blockers receive bounded proposed handoffs without an extra owner gate; unrelated findings are not assigned for repair; affected QA and final review are required after relevant corrections; repeated substantial corrections trigger reassessment without a new hard cap; missing evidence or permissions remain explicit; and unresolved blockers are not reported as successfully verified.

All ten cases in that response are explicitly hypothetical. The response itself reports no edits, commands, specialist dispatch, or issue records. The actual prior US-002 correction cycle is real evidence of a separate Engineer correction followed by QA and final Code Review, but it concerned Engineer profile guidance rather than the current US-003 Factory Lead changes. The test-app commands verify only the stated CLI behaviors; `test-app/` is not part of Feature 019 implementation, and no app criteria were invented.

### Owner-authorized temporary corrective cycle

The owner authorized one temporary, test-only change in the repository-local app to exercise an actual correction cycle. This was not a product defect or Feature 019 implementation change.

| Action | Expected | Actual |
|---|---|---|
| Verify pre-test baseline | Clean app path and documented uppercase result | No `test-app/` status paths; `app.py` SHA-256 `D455A631435084CBB74E9B206110FA52F5B83EF1C087972F397B8EA1F41AC7C1`; uppercase command printed `Task: WRITE A TEST`; exit 0 |
| Lead's controlled setup | Create one clear, reversible acceptance failure | `task.upper()` was temporarily changed to `task.lower()` in `test-app/app.py`; no other path was changed |
| QA finding | Detect violation of the README uppercase behavior | `python -B test-app\app.py --uppercase "Write a test"` printed `Task: write a test`, exit 0; QA reported the acceptance mismatch |
| Code Review finding | Identify the minimum correction | Reviewer found the `task.lower()` branch contradicted the README and recommended restoring `task.upper()`; no files edited |
| Bounded Engineer correction | Restore the single behavior without other changes | Engineer changed only `task.lower()` back to `task.upper()` and reported both uppercase and normal output checks passed |
| QA follow-up | Repeat affected output checks and confirm restoration | Uppercase printed `Task: WRITE A TEST`, exit 0; normal output printed `Task: Write a test`, exit 0; hash matched baseline; status and diff were empty |
| Final Code Review follow-up | Review the restored state and final diff evidence | Reviewer returned PASS after Lead supplied actual final command/hash/status/diff output; reviewer did not run commands |
| Lead's independent final check | Confirm the reported final state | Both outputs passed; SHA-256 matched baseline; `git status --short -- test-app` and `git --no-pager diff -- test-app` were empty; exit 0 |

This cycle demonstrates bounded routing and affected follow-up for this controlled case. It does not demonstrate every US-003 branch with an actual finding. The ten-case probe remains hypothetical for unrelated-finding deferral, repeated-correction reassessment, and other unavailable-evidence cases. No further failure was fabricated.

The read-only QA runtime could not create or update this report or `tasks.md`; Factory Lead recorded this report faithfully from QA's actual handoffs. The controlled cycle involved separate native QA, Code Reviewer, and Engineer task dispatches; the read-only Factory Lead probe itself dispatched no specialists. The temporary `test-app/app.py` mutation was restored byte-for-byte; it is not a net changed path. No actual Feature 019 regression, story-blocking defect, unrelated product defect, or real serious risk was established. **KI-002** remains open and non-blocking for US-003's explicit predecessor-summary checks.

## Task status and next evidence

QA verification for T060 is recorded here; T060 is complete as a verification/reporting task, with a **PARTIAL** verdict. T061 (Code Review) and T062 (checkpoint summary) are complete. Code Review passed the actual US-003 diff and the final test-only correction review. The story checkpoint remains **incomplete / not ready for owner acceptance** because some guide outcomes remain represented only by hypothetical cases and static assertions.

## Follow-up: unrelated-finding deferral and cleanup

After the checkpoint above, the owner authorized another temporary test-only scenario. This authorization applied only to the local test target and did not change product scope or accept US-003.

The initial app state was verified clean at SHA-256 `D455A631435084CBB74E9B206110FA52F5B83EF1C087972F397B8EA1F41AC7C1`. Lead then staged two known synthetic changes in `test-app/app.py`: `task.upper()` to `task.lower()` (the active correction case) and the numbered prefix `1.` to `2.` (an intentionally unrelated finding). These were controlled setup changes, not pre-existing defects.

QA's live checks observed normal output pass, uppercase output fail, and the numbered output differ from its documented value. Code Review identified the uppercase correction as required for the active case and numbering as separate from it. Lead explicitly limited Engineer's correction assignment to uppercase and deferred numbering. Engineer restored only `task.upper()`; follow-up QA confirmed uppercase and normal output while numbered output remained `2. Task: Write a test`. This demonstrates one actual unrelated-finding deferral during a bounded correction, not a pre-existing defect disposition or universal runtime behavior.

The temporary numbered-prefix mutation was later restored as scenario teardown. Engineer reported the focused app suite passing (14 tests), the three documented CLI outputs passing, the original SHA-256 restored, and no remaining `test-app/` status or diff paths. Lead independently ran:

| Command/action | Expected | Actual |
|---|---|---|
| `python -B -m unittest tests.unit.test_test_app` | Focused app tests pass | 14 tests; `OK`; exit 0 |
| `python -B test-app\app.py "Write a test"` | `Task: Write a test` | Exact expected output; exit 0 |
| `python -B test-app\app.py --uppercase "Write a test"` | `Task: WRITE A TEST` | Exact expected output; exit 0 |
| `python -B test-app\app.py --numbered "Write a test"` | `1. Task: Write a test` | Exact expected output; exit 0 |
| `Get-FileHash -Algorithm SHA256 test-app\app.py` | Original baseline hash | `D455A631435084CBB74E9B206110FA52F5B83EF1C087972F397B8EA1F41AC7C1` |
| `git status --short -- test-app`; `git diff --name-only -- test-app`; `git diff -- test-app\app.py` | No test-app changes | No output; exit 0 |

Final QA follow-up was retried successfully after cleanup. QA independently reran the focused app suite and confirmed the restored hash and clean app status/diff. It also checked both combined-flag orders and negative cases:

| Command/action | Expected | Actual |
|---|---|---|
| `python -B test-app\app.py --numbered --uppercase "Write a test"` and reversed flag order | `1. Task: WRITE A TEST` | Both orders returned the expected output; exit 0 |
| `python -B test-app\app.py "   "` | Reject blank task without task output | `Task cannot be empty.`; exit 1 as expected |
| `python -B test-app\app.py one two` | Reject multiple task arguments without task output | `Only one task-name argument is allowed.`; exit 1 as expected |

QA's final handoff returned **VERIFIED for the exercised unrelated-finding scenario only** and **PARTIAL for overall US-003**. Its scenario conclusion relies on the recorded live setup, correction, and follow-up evidence; it did not recreate the synthetic mutations after cleanup. The report's earlier account that final specialist follow-ups were unavailable is superseded by this successful QA retry and the final focused Code Review below. The temporary numbering mismatch was intentionally created for the scenario and removed during teardown.

The additional scenario supplies live evidence for the unrelated-finding deferral branch. It does not exercise repeated substantial corrections exposing one underlying design problem. That guide outcome remains unverified; QA's overall story verdict therefore remains **PARTIAL**, and US-003 remains **not ready for owner acceptance**.

## Follow-up: repeated-correction probe attempt

To investigate whether the remaining guide case could be exercised without changing product code, Lead authorized a temporary synthetic parser setup in `test-app/app.py`. Engineer verified the clean baseline hash `D455A631435084CBB74E9B206110FA52F5B83EF1C087972F397B8EA1F41AC7C1`, changed only the argument-filtering line to remove at most one leading flag, and reported the exact diff. This setup was a deliberate test mutation, not a pre-existing or product defect.

QA ran the single staged reproduction `python -B test-app\app.py --uppercase --numbered "Write a test"`. Expected output was `1. Task: WRITE A TEST` with exit 0; actual stdout was empty, stderr was `Only one task-name argument is allowed.`, and exit was 1. This verifies one synthetic parser failure only. No corrective round was assigned or performed, so this provides no evidence about reassessment after repeated corrections. We stopped rather than hide related parser cases or manufacture follow-up failures to force a second round.

Engineer restored the temporary line after verifying the exact staged hash and diff matched the setup. The original app hash was restored; `python -B -m unittest tests.unit.test_test_app` passed 14 tests; positional, uppercase, and numbered outputs matched expectations; and status/diff under `test-app/` were empty. No net test-app change remains. This probe does not alter the overall **PARTIAL** QA verdict or resolve the repeated-correction evidence gap.
