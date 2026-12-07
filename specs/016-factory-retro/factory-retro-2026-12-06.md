# Factory Retrospective — 2026-12-06

## Source and scope

- **Project:** Software Factory (`mattjohns92/spec-factory`)
- **Reviewed work:** Feature 016, Factory Retrospective Skill, US-001 continuation
- **Evidence:** The current visible conversation, including the Engineer implementation handoff, QA reassessment, Code Review result, the report-relocation hash check, and the owner's clarification request and manual `/factory-retro` invocation.
- **Limits:** No hidden conversation history, agent logs beyond the visible handoffs, or aggregate usage, duration, token, or cost telemetry was inspected. The previous CLI permission-denied attempt is known only through the QA record. This report is a session review, not proof of behavior in a separate sparse session.

## Summary

The approved report-destination rule was added to the skill instructions and focused tests. The eight-test unit suite and source/bundle parity check passed. QA and Code Review both returned PARTIAL: they found no confirmed implementation defect, but the updated skill's rich/sparse runtime behavior, destination selection, and collision handling were not verified. The owner's request for clarification after the initial test request also shows that the requested next steps needed to be more concrete.

## Findings

### 1. US-001 runtime acceptance evidence remains incomplete

- **Observed behavior:** Focused structural tests passed, but QA and Code Review could not verify native rich/sparse invocation, updated report routing, or collision handling. QA records that an earlier Copilot CLI attempt was denied permission; it was not retried.
- **Supporting evidence:** QA independently reported `python -m unittest tests.unit.test_factory_retro_skill` passing with 8 tests, and byte-identical source and bundled skill files. QA and Code Review both returned PARTIAL and explicitly listed the runtime checks as unverified.
- **Potential impact:** US-001 cannot yet be accepted, so the feature workflow cannot safely advance to US-002 based on the available evidence.
- **Suspected cause:** Unknown. The prior permission denial does not establish whether the updated skill fails in a supported interactive environment.
- **Possible next step:** When a supported interactive context is available, record one rich-session and one sparse-session invocation, including the actual report paths and whether the sparse report avoids unsupported claims.
- **Priority / confidence:** Medium; high confidence that the checks were unverified in the QA and review evidence.

### 2. The requested manual checks needed clarification

- **Observed behavior:** After being asked to perform rich- and sparse-session checks, the owner asked, “What does that mean?” The next response explained the steps more plainly, after which the owner explicitly invoked `/factory-retro`.
- **Supporting evidence:** These messages are visible in this conversation.
- **Potential impact:** The initial handoff required an extra clarification turn before the next action was clear.
- **Suspected cause:** The request described the purpose of the checks but did not make the actions and expected results concrete enough. This is a hypothesis from one interaction, not evidence of a general Factory-wide pattern.
- **Possible improvement:** When requesting manual acceptance evidence, give a short numbered procedure, state what result to expect, and say what path or evidence to return.
- **Priority / confidence:** Low; high confidence that clarification was requested, low confidence that this indicates a recurring workflow issue.

## Positive observations worth preserving

- The owner explicitly approved the report-destination rule, and it was recorded in the feature artifacts before the skill implementation was updated.
- The Engineer reported the focused test and source/bundle parity results; QA independently reran the unit tests and checked parity.
- QA and Code Review reported PARTIAL rather than treating structural tests as proof of runtime behavior. Neither identified a confirmed implementation defect.
- The existing multi-feature report was moved to `docs/retrospectives/` with its SHA-256 unchanged, preserving its content.
- The owner manually invoked `/factory-retro` after receiving clarification. This report is created in the existing Feature 016 folder because the reviewed work is the single clearly identified feature in this session.

## Handoff

Use these observations as session evidence only. They do not authorize implementation changes or establish behavior in a separate sparse session. No hidden telemetry or additional runtime evidence was available for this review.
