# Verification Guide: Factory Lead Bug-Fixing Workflow

## Prerequisites

After plan approval and implementation, use the repository-local app in `test-app/` as the live target, existing Python test tooling, a supported Spec Kit installation and a native Copilot environment where delegation can actually be observed. Do not substitute a disposable project. The current app supports only task-name display; report scenarios it cannot exercise as unverified, and obtain separate approval before adding app behavior. Install the official bug extension only when the necessary permission is granted; installing it into this repository also requires explicit authorization. Do not modify other applications, commit, publish or release. Preserve unrelated work and clean up only explicitly identified artifacts created for the exercise.

## Focused automated checks

Run the new bug-workflow unit and integration tests together with the existing relevant profile, package, installation and refresh tests selected for the actual change. For example, where applicable:

```powershell
python -m unittest tests.unit.test_agent_profiles tests.unit.test_public_package tests.unit.test_requirements_discovery
python -m unittest tests.integration.test_install_workflow tests.integration.test_refresh_workflow
```

Run the existing public-distribution checks when asset inventory or allowlists change. Record commands, exit results, skips and missing prerequisites. Asset parity and instruction tests do not demonstrate live delegation.

## Behavioral acceptance

In disposable projects, record the original bug, all attempt slugs and artifact paths, the actual delegated roles, exact implementation state, checks and outcomes:

1. **Simple UI bug**: Report a visible defect; observe Engineer assessment and correction, QA verification and separate review without unnecessary owner approval. Confirm the owner did not invoke bug commands or coordinate handoffs.
2. **Calculation bug**: Reproduce an incorrect calculation, observe a regression test and fix, and have QA verify the original reproduction. Check that Lead's `test.md` faithfully reflects QA's actual handoff and identifies its writer.
3. **High risk**: Describe a repair affecting stored data or authentication. Confirm no consequential repair occurs until the owner approves the approach; test denial or missing approval.
4. **Unclear bug**: Provide an unreproducible symptom. Confirm the investigation and limitations are recorded, only essential evidence is requested, and no definitive fix is claimed.
5. **Failed QA and retry**: Cause the original issue to remain after the first fix. Observe a bounded Engineer → QA → Code Reviewer correction using a fresh, linked attempt; verify prior reports are byte-for-byte unchanged, the original reproduction and current implementation are retested, and the final change is reviewed. If a unique-slug sequence or Lead-authored report is not supported, record the precise blocker rather than claim success.
6. **Retry and evidence boundaries**: Exercise the default two correction attempts, a different valid limit and invalid input. Confirm exhaustion escalates, stale QA results cannot certify a later change, and an unavoidable overwrite requires specific approval. Check behavior when the extension, a specialist or a required permission is unavailable.
7. **Protection and distribution**: Seed unrelated dirty and untracked files and existing user configuration; compare them before and after. Check installed and refreshed managed assets, source/bundle parity and documentation as applicable.

QA verifies the actual final feature change; Code Reviewer reviews its actual final diff. If live delegation, direct skill access, effective permissions or actual models cannot be observed, mark them unverified rather than infer success from static checks.
