# Implementation Plan: Continuous Story Refinement

**Spec**: [spec.md](spec.md) | **Status**: Approved in principle by the owner brief. Constitution 3.1.0 was ratified by the owner on 2026-12-13.

## Summary

This plan adds a continuous-refinement rule to the constitution (II.9, version 3.1.0, draft), the Factory Lead, the Engineer and `factory-handoff`, in both providers. It adds no infrastructure.

## Risk tier

**High** under IV.2 and VII.3, because it changes approval-routing rules and the constitution. The change itself is instruction wording only. Controls: owner ratification, a failure-case and gate-preservation review by Code Review, and regression guards on the classification and safeguard (pause) wording.

## Approach

1. Constitution: add II.9, update the Sync Impact Report, and set version 3.1.0 as a draft with Last Amended 2026-12-13. Update `tests/unit/test_constitution_governance.py`.
2. `factory-source/shared/skills/factory-handoff/SKILL.md`: add one sentence. Run `python scripts/generate_provider_assets.py`, then copy the generated skill files to the root `.claude/` and `.github/`.
3. Factory Lead: add one paragraph after the stopping-points paragraph in `.github/agents/factory-lead.agent.md` and `.claude/agents/factory-lead.md`, root and packaged.
4. Engineer: add one sentence in both providers, root and packaged.
5. Tests: add one guard in `tests/unit/test_story_delivery_profiles.py`.

## Constitution Check

Spec Kit remains the foundation. The change amends existing artifacts and adds no parallel tracker. Explicit story acceptance, II.5, II.6, the II.7 stopping points and the security boundaries are retained. The amendment requires explicit owner ratification. Rollback is an ordinary Git revert.

## Verification

- Full `python -m unittest` suite.
- Generator run plus a source/package/root parity check.
- Static gate-preservation review by Code Review against the actual diff.
- A live `test-app/` refinement run depends on the provider's runtime. Unless it is actually observed, it is recorded as unverified.
