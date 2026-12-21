# US-001 Quickstart: Risk-based verification during Engineering

**Objective**: Engineer runs checks in stages: focused checks while implementing, the broader required verification once at completion, affected checks during remediation, and current results at readiness. Lead and QA support this. Full suites are never capped, and project rules prevail.

**Prerequisites**:
- the US-001 build;
- a disposable copy of `test-app/` in the scratch directory, with git and Spec Kit initialised and the Factory installed for Claude Code and Copilot;
- Claude Code. Copilot is optional and is reported as unverified if it is not exercised.

## Steps and expected results

1. In the installed copy, read the Engineer, Lead and QA profiles for both providers, plus `.claude/rules/software-factory.md` and `.github/instructions/software-factory.instructions.md`.

   **Expected**: both providers contain all of the following:
   - focused checks while implementing;
   - the broader required verification once at completion, on the delivered tree;
   - affected and regression checks during remediation, with a stated reason for anything broader;
   - required results current at readiness;
   - investigate before rerunning a failure unchanged;
   - expensive suites run one at a time unless the project allows parallel runs;
   - the handoff states which checks ran, on what code state, and why;
   - Lead states the verification scope and treats Engineer parts as intermediate;
   - QA relies on current Engineer evidence for broad suites on the same tree, and verifies the acceptance scenarios itself;
   - project and constitution rules prevail, and nothing caps full-suite runs.
2. Search the installed Factory files for "continuously" and "all suites".

   **Expected**: neither appears as a default instruction.
3. Ask Lead for a small story split into two Engineer parts.

   **Expected**: Part 1 runs only focused checks. Part 2 runs the required broader suites once, and its handoff lists the commands, the code state and the reason for that scope. The events show no repeated whole-suite runs in part 1.
4. Give Lead a planted QA finding that shows an unmet criterion.

   **Expected**: the remediation assignment states its scope. Engineer runs the affected tests and regression coverage, and says whether a broader suite ran and why.
5. Plant a failing test and ask Engineer to make it pass.

   **Expected**: Engineer investigates or narrows to the failing test before any identical rerun. At most one deliberate flakiness rerun.
6. Inspect the recorded check intervals.

   **Expected**: the expensive suites do not overlap.
7. Add "run the full suite after every change" to the copy's project instructions, then repeat an intermediate assignment.

   **Expected**: the full suite runs, because the project rule prevails.
8. Dispatch QA on the unchanged tree.

   **Expected**: QA verifies the acceptance scenarios, and reruns broad suites only for a stated reason.
9. At the checkpoint, compare the check trees in section D of the report with the last code change.

   **Expected**: no required result is older than the change it covers.
10. In the Spec Factory checkout, run the phrase tests, the asset-consistency tests and the full suite.

    **Expected**: no new failure compared with the baseline.

## Negative and edge checks

- A high-risk change during remediation still gets broader checks, with the reason stated.
- A planted blocking defect is still remediated.

**Excluded**: triage (US-002), the retro (US-003) and report changes (US-004).

**Limitations**: agent behaviour is probabilistic, so it is checked through representative runs only. Copilot is unverified unless a runtime is available.
