# Factory Retrospective: Feature 018

**Project**: spec-factory  
**Reviewed scope**: Current conversation and Feature 018, Numbered Task Display, through owner acceptance on 2026-12-06.

## Scope and evidence

This review uses the current conversation, observed task handoffs and tool results, and the Feature 018 [plan](./plan.md), [QA record](./stories/us-001/qa.md), [review record](./stories/us-001/review.md), and [story summary](./stories/us-001/summary.md). It does not rely on hidden session history or unobserved runtime telemetry.

## Summary

The optional `--numbered` CLI behavior was implemented, tested, reviewed, and accepted by the owner. No application defect was reported. Evidence supports two workflow observations: the plan retains a stale pre-implementation status after completion, and the code-review handoff needed repeated passes before the actual diff was reviewed.

## Supported findings

1. **Stale plan status** — [plan.md](./plan.md) still says “implementation has not started,” while the [story summary](./stories/us-001/summary.md) records completed implementation and owner acceptance. The cause is unknown. This retrospective records the discrepancy; it does not change the plan.
2. **Diff was missing from the initial review handoff** — The first reviewer pass did not receive the raw diff. A follow-up could not access it in its environment, so the Lead captured and supplied the diff for a final PASS. The review progression is recorded in [review.md](./stories/us-001/review.md). Providing the exact scoped diff with the initial review assignment could avoid this repeated review work; no workflow change was made here.

## Positive observations

- The Lead waited for explicit specification and plan approval before implementation, and waited again for the owner’s story acceptance.
- Pre-existing uncommitted uppercase work and unrelated worktree changes were preserved and distinguished from Feature 018.
- Focused tests and QA passed; the final reviewer assessed the supplied actual diff and found no issue.
- The [QA record](./stories/us-001/qa.md) states that prompt checks used piped input and that the full suite was not run, rather than overstating verification.

These are observations from this feature session, not evidence of a broader Factory-wide trend.

## Unavailable or limited evidence

The full repository suite, live-terminal input echo, and exact QA subprocess-harness command were unavailable or not run. Runtime model, timing, and cost telemetry were not exposed. The review used the observed task handoffs and supplied diff; no independent history reconstruction or other session record was inspected.
