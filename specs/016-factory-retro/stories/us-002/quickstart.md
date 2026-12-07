# Story Acceptance Guide: US-002 — Hand off an actionable retrospective across repositories

**Objective:** Verify that a Factory Lead in another repository can understand and investigate a finding using only the generated Markdown report. Covers the feature quickstart's scenario 2.

## Prerequisites and required data

- Use a genuine report from a live invocation in `test-app/`; the US-001 rich run may be reused.
- Choose a session with an identifiable project or feature and enough safe, observable evidence to support at least one finding. Include a helpful practice if genuinely observed.
- Give the recipient only the report, not the source conversation, repository, or supplemental explanation.

## Exercise steps

1. Have the recipient read the report without opening source links or looking up the original session.
2. For each finding, ask the recipient to explain what happened, what supports it, why it matters, what to investigate, and how a future improvement could be verified.
3. Check the report for source identity, scope and limitations, executive summary, prioritized findings, supported positive observations, and handoff guidance.

## Expected results and negative/edge checks

- Each finding includes enough inline, traceable evidence and context to stand alone.
- If evidence cannot safely be included, the report explains why and narrows or omits any claim the remaining evidence cannot support.
- A source reference alone is insufficient.
- Observed behavior, potential impact, hypothesis or unknown cause, recommendation, priority, confidence, and verification are distinguishable.
- Application-specific observations are not generalized without evidence.
- Supported positives are preserved, and the report explicitly says it does not authorize implementation.

## Later-story exclusions

Fresh-install checks, report-name collisions, and installation into application repositories belong to US-003. The owner hands off the document manually; no transfer mechanism is part of this story.

## Dependencies and limitations

A limitations-only report can satisfy US-001's sparse-evidence case but cannot demonstrate US-002's finding-level portability. If no supported finding is available, mark that check unexercised and use another genuine rich session; do not manufacture one. Specialist activity is not required.

For each check, record the actual recipient action, expected and observed result, report path, and any blocked or unexercised check.
