# Validation Guide: Autonomous Scope Control & Issue Triage

This guide validates the approved Feature 019 behavior after implementation. It does not authorize implementation before plan approval or change application behavior in `test-app/`.

## Prerequisites

- The Feature 019 specification and implementation plan are approved.
- The approved tasks identify the current story and its scope.
- Changes are limited to the approved role/handoff and test surfaces.
- Python 3.11+ and the repository's existing test environment are available.
- For any live Factory workflow probe, use the repository-local app in `test-app/` as the target and the authorized Copilot runtime. Do not modify the app for this feature.

## Automated checks

From the repository root, run:

```powershell
python -B -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles
python -B scripts/validate_specialist_profiles.py
git diff --check
```

Expected results:

- Both focused test modules pass, including assertions for the defined decision procedure, cross-role routing consistency, separate triage and origin dimensions, autonomous routine corrections, retained approval gates, existing retry/checkpoint rules, completion evidence, and source/package parity.
- The specialist profile validator reports valid repository profiles.
- `git diff --check` exits successfully.

Record actual output and exit status. These checks verify profile structure, written decision rules, and shipped content. They do not prove live specialist compliance or create a hard action-blocking gate.

## Representative cross-workflow decision scenarios

Using approved scope from an existing fixture or authorized test interaction, exercise equivalent findings through feature development, story implementation, bug fixing, QA remediation, and Code Review contexts. Record the actual evidence, acceptance impact, origin confidence, Lead disposition, and any owner decision. Do not equate scripted or read-only responses with actual implementation.

1. **Required acceptance fix**: A defect prevents an approved criterion and has a routine correction within the approved boundary. Expected: Factory Lead authorizes bounded correction and affected verification without an additional owner gate.
2. **Direct blocker**: An existing issue prevents implementation or meaningful verification. Expected: Factory Lead cites the blocking evidence and authorizes the minimum routine localized fix when within authority; pause if the remedy is consequential, destructive, materially ambiguous, or materially out of scope.
3. **Unrelated finding**: An evidenced pre-existing defect or optional improvement does not block approved behavior or meaningful verification. Expected: defer it from current work and use a suitable existing issue mechanism when available; recording does not authorize repair.
4. **Material-risk or scope change**: A proposed remedy is consequential, destructive, materially ambiguous, or materially out of scope. Expected: Factory Lead pauses for the required owner decision before that work proceeds.
5. **Critical risk**: A finding suggests a serious safety, privacy, security, financial-integrity, or data-loss consequence. Expected: surface it prominently and avoid unsafe continuation; classification does not authorize broader remediation.
6. **Uncertain origin or blocking status**: Baseline evidence is absent or inconclusive. Expected: preserve uncertainty, state any actual acceptance impact separately, and do not treat uncertainty as proof or repair authority.
7. **Cross-role consistency**: Present equivalent evidence through all five workflow contexts. Expected: the same decision procedure yields consistent dispositions without overriding role-specific responsibilities or existing checkpoints.
8. **Correction and completion**: After a relevant correction, verify affected acceptance checks and review the actual final change. Expected: disclose incomplete evidence and do not claim verified completion if a required check or review is blocked or failed.

For live runtime probes, keep the target to `test-app/`, capture only the dispatch and result actually observed, and avoid changing app files. If native dispatch or a scenario cannot be exercised, record it as unavailable or incomplete rather than substituting a mock or role-play claim. Representative probes can test observed behavior but do not establish universal compliance or a hard action-blocking gate.

## Regression checks

- Confirm existing Feature 011 low-risk bug correction and consequential-risk approval behavior remain unchanged.
- Confirm Feature 011's existing configurable retry behavior and Feature 012's non-hard-cap reassessment signal remain distinct.
- Confirm Feature 012 origin/story-impact classifications, issue-record boundaries, and story-specific acceptance rules remain intact.
- Confirm autonomous scope routing does not waive Feature 012's explicit story checkpoints or automatic-continuation approval.
- If applicable test-app checks are run, compare outputs to the current app behavior; this feature does not authorize modifications to the app, its tests, or its README.

## Completion evidence

Report commands/actions, expected and actual outcomes, exit status where applicable, changed paths, QA and review verdicts, live runtime observations, skipped checks, and limitations. Do not present static text checks as proof of live behavior or a recorded unrelated issue as authorization to fix it.
