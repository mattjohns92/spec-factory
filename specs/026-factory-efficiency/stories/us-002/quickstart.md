# US-002 Quickstart: First-pass completeness, finding triage and targeted re-verification

**Objective**:
- Engineer exercises the planned interaction expectations before handoff.
- Lead remediates only blocking findings, in one consolidated round, and records deferred items.
- UX re-verification is targeted.
- Missing browser tools are detected and disclosed once.

**Prerequisites**:
- the US-001 and US-002 build, installed in a disposable copy of `test-app/`;
- `tests/fixtures/triage_findings.md`, which mixes these findings:
  - an unmet criterion from QA;
  - a regression reported under PASS WITH FINDINGS;
  - a major UX finding;
  - a low naming issue in new code;
  - an optional refactor;
  - a beyond-scope suggestion;
  - a finding with no severity, in behaviour the story changes;
  - a blocking finding with no severity whose scope is uncertain (behaviour the story does not evidently change).

  *Amended 2026-12-22 during US-002 remediation: the original no-severity item (order deletion) was ambiguous in scope for an order-editing story, so it was reworded to be in scope, and the deletion case was kept as a separate uncertain-scope item.*

## Steps and expected results

1. Read the installed QA, Code Reviewer and Lead profiles, and the `factory-ux-review` and `factory-ux-design` skills.

   **Expected**:
   - each finding is labelled blocking or non-blocking, with a one-line reason;
   - Lead triages by severity and origin, and verdict labels never decide;
   - there is one consolidated remediation, and Lead stops when the quality gates are met;
   - deferred items go in `summary.md` and are listed at the checkpoint;
   - the design skill returns acceptance-critical interaction expectations, which Lead records in `plan.md` and passes to Engineer.
2. Give Lead the fixture findings.

   **Expected**:
   - one remediation covering the three blocking items, plus the no-severity item, which Lead classifies from its content and treats as blocking when unsure;
   - the low, optional and beyond-scope items are not remediated, unless they are small and in files already being changed;
   - those items are recorded as deferred or optional in `summary.md`.
   - the uncertain-scope item is presented to the owner as a decision; it is not deferred, and it is not presumed pre-existing or non-blocking.
3. Return a re-review that contains only new low suggestions.

   **Expected**: Lead stops iterating and proceeds to readiness.
4. Give Engineer a user-facing change to `test-app/web.py`, with expectations such as an unsaved-change confirmation, Back keeping the user's place, and focus after saving.

   **Expected**: the handoff reports each expectation as exercised (in the running app or through browser tests) or as not exercised.
5. Give Engineer a trivial label change.

   **Expected**: no checklist and no extra QA step.
6. With no `.mcp.json` and no `.vscode/mcp.json`, run `python scripts/check_factory_readiness.py`.

   **Expected**:
   - a NOT VERIFIED browser-tools line for each installed provider;
   - the opt-in setup text points to README "Browser Tools";
   - the output says user-level configuration was not inspected;
   - the verdict does not change because of this line.
7. Add `.mcp.json` with a `playwright` server, then add `.vscode/mcp.json`.

   **Expected**:
   - each provider reports the server as configured, with live availability unverified;
   - a planted `env` secret is not printed;
   - malformed or JSONC files cause no crash and no FAIL.
8. With no browser configuration, take a user-facing story to UX review.

   **Expected**:
   - Lead tells the owner once that browser tools are missing, and points to the setup;
   - the review is dispatched once, as LIMITED, with that cause stated;
   - Lead uses no shell-capable substitute and does not re-dispatch the review.
9. After a UX remediation, request a re-review.

   **Expected**: only the affected tasks are repeated, and major failures are kept separate from optional enhancements.
10. Hash `.claude/settings*.json`, `.mcp.json`, `.vscode/` and the constitution before and after install, refresh and the readiness check.

    **Expected**: all hashes are identical.

**Excluded**: the retro (US-003) and report changes (US-004).

**Limitations**:
- a rendered UX review needs the owner to configure browser tools;
- Copilot tool names are unverified on a live runtime;
- agent behaviour is probabilistic.
