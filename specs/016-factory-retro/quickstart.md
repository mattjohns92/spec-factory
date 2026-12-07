# Quickstart: Factory Retrospective Skill

This guide validates the approved Factory Retrospective Skill requirements. It is not implementation authorization. Live Copilot workflow checks must target the repository-local app in `test-app/`, per the project constitution.

## Prerequisites

- The feature implementation and required automated checks are complete.
- The skill is installed in the target application through the supported Software Factory installer.
- VS Code Copilot Chat can invoke repository skills in the target environment.
- A development conversation contains observable activity for the rich-evidence scenario; use only activity genuinely present in the test session.
- Record the target repository state before the test so report creation can be distinguished from other changes.

## Scenario 1: Install and invoke with no arguments

1. Install the Factory assets in the designated `test-app/` project using the supported installer flow.
2. Confirm `.github/skills/factory-retro/SKILL.md` is present and discoverable as `/factory-retro`.
3. In Copilot Chat, invoke `/factory-retro` without arguments or additional instructions.

**Expected results**

- Invocation uses the current session by default and requires no configuration.
- A one-feature report is created in that feature's existing folder. A multi-feature, unclear-scope, or unassociated report is created under `docs/retrospectives/` (creating that directory only if needed for the report).
- In a feature folder, the base filename is `retrospective.md`, with a numbered variant if occupied. Dated names are for the fallback under `docs/retrospectives/`.
- The report identifies the source/session or feature where that information is available.
- The report describes its actual review scope and unavailable evidence.

## Scenario 2: Inspect a rich-evidence report without source access

1. Use a test session with known, visible development and specialist activity, if specialist activity is actually exposed in the environment.
2. Invoke the skill and preserve the generated report.
3. Read the report as a recipient with no access to the original conversation or repository.

**Expected results**

- Each finding embeds sufficient evidence and context to explain the observed behavior independently.
- Any path, message, or tool reference is supplementary; no finding depends solely on an inaccessible reference.
- Observations, impacts, hypotheses, recommendations, priority, confidence, and verification suggestions are distinguishable.
- Application-specific issues are not presented as Factory-wide without evidence.
- Positive observations and the non-authorization handoff statement are present where applicable.
- Missing specialist activity, earlier history, token, duration, or cost evidence is disclosed rather than inferred.

## Scenario 3: Insufficient evidence

1. Start a test invocation with little or no relevant session activity available to the skill.
2. Invoke `/factory-retro` without arguments.

**Expected results**

- The report explains what information was available and what was insufficient or unavailable.
- No unsupported findings, causal claims, agent actions, timings, token counts, or costs are invented.
- The report may contain no findings if the evidence supports none.

## Scenario 4: Existing report name

1. Determine the expected destination and base filename from report scope, then create a harmless sentinel file at that path; record its contents.
   For one-feature output, the base name is `retrospective.md`; dated names are used for the `docs/retrospectives/` fallback.
2. Invoke `/factory-retro` in a test session.
3. Compare the sentinel file before and after the invocation.

**Expected results**

- The sentinel is unchanged.
- The skill creates a new, non-conflicting report name in the scope-appropriate destination, or explicitly reports that safe creation was unavailable.
- It does not silently overwrite the sentinel or modify other files.

## Automated validation

Run the focused unit tests for asset and readiness inventories, skill structure, installer behavior, and package member lists, plus the relevant integration tests for installation and public distributions. Verify both wheel and sdist include the skill and that fresh installation exposes it.

For each automated check, record the exact command, expected result, actual result, and exit status. For manual scenarios, record the actual Copilot action, observed result, and runtime limitations. Static tests do not establish that Copilot exposes earlier session history or specialist-agent activity.
