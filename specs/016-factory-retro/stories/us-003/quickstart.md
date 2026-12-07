# Story Acceptance Guide: US-003 — Make the skill available in application repositories

**Objective:** Verify that the supported Factory installer makes `/factory-retro` manually invocable in `test-app/`, and that invocation adds only a new report without overwriting existing content. Covers the feature quickstart's scenarios 1 and 4.

## Prerequisites and required data

- Use a supported build containing the new skill, the existing installer flow, and VS Code Copilot Chat with repository skills available.
- Use the designated `test-app/` install target and a harmless sentinel at the scope-appropriate base report path for the collision run.
- For a one-feature scope, the base filename is `retrospective.md`; the dated base name applies to multi-feature or unclear-scope reports under `docs/retrospectives/`.
- Record the sentinel's exact contents.
- No rich session or specialist data is required.

## Exercise steps

1. Install Factory assets using the supported flow. Confirm `.github/skills/factory-retro/SKILL.md` is present and `/factory-retro` is discoverable in Copilot Chat. Record the repository baseline after installation.
2. With the normal output path free, invoke `/factory-retro` without arguments. Compare the resulting repository state with that baseline, including newly created files.
3. Determine the destination and base filename from report scope (feature folder with `retrospective.md` for one identified feature; otherwise a dated name under `docs/retrospectives/`). For the collision run, use a pre-existing report or sentinel at that base path. Record a fresh baseline after this setup, invoke again, and compare the repository and existing file against that baseline.

## Expected results and negative/edge checks

- Normal invocation creates exactly one Markdown report.
- It does not change existing reports, application code, specs, Factory instructions, permissions, policies, or workflow configuration.
- With a collision and safe creation available, the invocation creates one report at a different path and leaves the original byte-for-byte unchanged.
- If safe creation is unavailable or denied, it reports that no file was created and leaves the repository unchanged. That demonstrates the safety fallback, not successful creation at an alternate path.

## Later-story exclusions

There are no later stories. US-001 owns detailed current-session and sparse-evidence checks; US-002 owns detailed evidence portability and recipient checks.

## Dependencies and limitations

Package membership and installed-file checks do not prove live discoverability or invocation. If the supported build or runtime is unavailable, record the live check as blocked; if the asset is present but the command cannot be invoked in an otherwise supported setup, record the observed failure.

For each run, record the actual Copilot action, expected and observed results, report path if created, applicable before/after evidence, and any blocked or unexercised checks.
