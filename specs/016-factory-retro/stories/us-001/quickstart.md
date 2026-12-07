# Story Acceptance Guide: US-001 — Review a completed development session

**Objective:** Verify that a manual, argument-free `/factory-retro` invocation reviews the current development session, creates a Markdown report, and distinguishes available evidence from unavailable evidence.

## Prerequisites and required data

- The source `.github/skills/factory-retro/SKILL.md` exists in the Factory checkout.
- Open that checkout as the VS Code Copilot workspace and confirm Copilot discovers `/factory-retro` from the source skill.
- Use `test-app/` as the actual development and retrospective target, not merely as a file attached to a retrospective about Factory development.
- Prepare one completed `test-app/` conversation with known observable activity, such as a decision and a visible test result, and a second with little or no relevant evidence.
- Record the visible evidence and repository baseline before each invocation.
- No installer run or feature-specific configuration is required for this source-level check.

## Exercise steps

1. In the completed `test-app/` conversation, invoke `/factory-retro` with no arguments or follow-up instructions.
2. Open the generated report. Compare its claims with the visible conversation and relevant project artifacts. Check that it attributes directly observed activity separately from activity merely described in an artifact.
3. Repeat in the sparse `test-app/` conversation and inspect the report's scope and limitations.

## Expected results and negative/edge checks

- Each invocation creates a new Markdown report without further input or changes to existing files. For one clearly identified feature, use its existing feature folder. For multiple features, unclear scope, or no existing feature folder, use `docs/retrospectives/`; create that directory only when needed for the report.
- A one-feature report uses `retrospective.md` in its feature folder, with a numbered variant if occupied; dated names are for the fallback under `docs/retrospectives/`.
- If the base filename already exists in the selected destination, choose a non-conflicting name and preserve the existing file.
- The rich report reflects the current session and identifies the project and session or feature where known.
- The sparse report explains what was available and why it was insufficient; it may contain no findings.
- Unknown identity is not guessed.
- Missing earlier messages, specialist activity, and telemetry are disclosed; unsupported actions, causes, timings, token counts, and costs are not invented.

## Dependencies and limitations

The project constitution requires `test-app/` as the live test target; it does not require the skill to be loaded from an installed copy for this story-level check. The US-001 acceptance criteria test invocation and evidence handling, not installer delivery. If the runtime cannot discover the source skill while targeting `test-app/`, mark the live check blocked; reading or pasting `SKILL.md` is not a substitute for native invocation. If specialist activity is not exposed, record that the positive specialist-evidence case was not exercised and verify the limitation behavior instead.

## Later-story exclusions and checkpoint

Standalone recipient review belongs to US-002. Supported installation, packaged discovery, and collision acceptance belong to US-003; this source run does not satisfy the installed-path checks in the [feature quickstart](../../quickstart.md).

Record the actual invocation, results, report path, and any blocked or unexercised checks. Passing this guide establishes readiness for the owner's US-001 acceptance decision; it does not record acceptance or authorize starting the next story.
