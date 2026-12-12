# Implementation Plan: Governance and Workflow Alignment

**Spec**: [spec.md](spec.md) | **Status**: Approved with the spec (owner decision D3, relayed by the coordinator)

## Summary

This feature applies the approved Factory Lead governance alignment proposal. It amends the constitution to version 3.0.0 (still a draft) and makes targeted wording changes to the shared policy, the Factory Lead, `factory-handoff`, and the QA and Engineer agents. It also updates the affected wording tests. It adds no infrastructure.

## Risk tier

**Medium.** The work is instruction and orchestration wording, but it touches approval-routing text. Verification therefore includes a static gate-preservation mapping. Constitution approval and the plan approval cover the high-risk element.

## Approach

1. Constitution: apply the approved replacement and new clauses, update the Sync Impact Report, and set version 3.0.0, Last Amended 2026-12-12, still a draft. Update `tests/unit/test_constitution_governance.py`.
2. Canonical shared policy `factory-source/shared/factory-policy.md`: regenerate with `python scripts/generate_provider_assets.py` (writes the packaged copies). Copy the generated files to the root `.claude/` and `.github/` locations.
3. `factory-source/shared/skills/factory-handoff/SKILL.md`: regenerate, then copy to the root.
4. Factory Lead: Copilot `.github/agents/factory-lead.agent.md` and Claude `.claude/agents/factory-lead.md`, packaged and root. Edit only the changed paragraphs and make the root wording equal to the packaged wording in those paragraphs (D2).
5. QA and Engineer: add one sentence each, in both providers, root and packaged.
6. Tests: update the pinned sentences and add one guard.

## Constitution Check

Spec Kit remains the foundation, and the work adds no parallel tracker. Owner gates are preserved: spec and plan approval, II.5 actions, II.6, story acceptance, the bug assessment gate, and automatic story continuation by explicit per-run selection only. The constitution amendment has explicit owner approval (relayed). Rollback is an ordinary Git revert.

## Verification

- Full `python -m unittest` suite.
- Generator run plus a source/package/root parity check.
- Static gate-preservation mapping by Code Review against the actual diff.
- Live `test-app/` pilot: only if it can run locally with no network, credentials or external operations. Otherwise it is recorded as unverified for real-world pilot use.
