# Factory Retrospective — 2026-12-06

## Source and scope

- **Source project:** Software Factory (`mattjohns92/spec-factory`), with implementation work targeting the repository-local `test-app/`.
- **Reviewed work:** Feature 016, Factory Retrospective Skill (US-001 remained blocked in its checkpoint); Feature 017, Uppercase Task Display (US-001 was implemented, QA-reviewed, and accepted by the owner).
- **Session identity:** No stable session ID was available.
- **Evidence reviewed:** The conversation activity visible in this session; the Feature 016 and Feature 017 story summaries and QA/review records; the Factory `README.md`, handoff skill, installer target checks, and test-app state. Repository references below are supplementary; the evidence is summarized inline for readers without repository access.
- **Limits:** No hidden/earlier session history or aggregate telemetry was inspected. Session-wide duration, token use, and cost are unknown. A prior CLI attempt had reported attempt-level metrics in its handoff, but these were not independently verified and are not treated as session totals. The earlier failed CLI invocation is not evidence that VS Code interactive invocation fails.

## Executive summary

The session completed and owner-accepted a small test-app feature through specification, plan, implementation, automated tests, QA, and code review. One separate live invocation check for the retrospective skill was blocked by a permission denial. Two process-improvement candidates are supported: clarify the test workspace/target boundary for live skill checks, and provide the actual diff to Code Reviewer in the initial handoff. Neither establishes a confirmed Software Factory product defect.

## Prioritized findings

### 1. Live skill verification depends on an unresolved workspace permission boundary

- **Classification:** Runtime/test-environment limitation; possible Factory workflow usability issue, not a confirmed systemic defect.
- **Priority:** Medium (P2)
- **Confidence:** 9/10 that the described attempt was blocked; 4/10 that the cause generalizes beyond that CLI/runtime context.
- **Observed behavior:** The skill was listed from `test-app/` as inherited, but a subsequent CLI invocation did not reach it. The CLI reported permission denied while reading the Factory checkout, could not run the skill, and reported `Changes +0 -0`. No report was created by that attempt.
- **Supporting evidence:** The attempted command was `copilot -C test-app -i "/factory-retro"`. Separately, `git -C test-app rev-parse --show-toplevel` resolved to the parent `spec-factory` repository. Inspection found no `.specify/`, Factory agent/skill directories, or install manifest inside `test-app/`; those files/configuration are at the parent root. The installer documentation says a normal install targets the root of a Git repository. The owner then chose to use the parent repository as the Spec Kit/Factory workspace and keep `test-app/` as the application target, avoiding a nested Git repository or duplicate installation.
- **Potential impact:** The attempted app-directory invocation could not verify the skill’s behavior in an independently installed application repository. Treating a nested app folder as if it were a standalone Factory project can cause avoidable setup confusion and leave the intended portability test incomplete.
- **Suspected cause (hypothesis):** The non-interactive CLI may have been unable to read a skill located outside the `-C test-app` directory, or the runtime may require an interactive permission grant. The evidence does not establish which cause applies, or whether the same behavior occurs in VS Code Copilot Chat.
- **Recommended investigation / possible improvement:** Document and exercise one supported live-test arrangement that distinguishes the VS Code workspace root from the application target. Test interactively with the repository root open and `test-app/` as the code target; separately test installation only in a genuine supported application Git root. Do not create a nested Git repository or copy Factory assets manually as a workaround.
- **Verification suggestion:** In the supported interactive runtime, invoke `/factory-retro` in a session whose work target is `test-app/`. Confirm the skill is discovered, a report is created in the intended repository, and no other files change. If testing an independently installed application, use a supported standalone Git project and the normal installer.

### 2. Initial review handoff omitted the actual diff

- **Classification:** Factory Lead coordination and review handoff; workflow observation, not an implementation defect.
- **Priority:** Low (P3)
- **Confidence:** 9/10
- **Observed behavior:** The first Code Reviewer pass returned PARTIAL because its assignment did not include an accessible actual diff. A focused follow-up required a second reviewer dispatch after the diff was supplied. The follow-up found no parser defect and returned PASS. The app code did not change between reviews.
- **Supporting evidence:** The first reviewer explicitly stated that it had inspected current file contents but could not compare a Git diff. Later, the actual `test-app/app.py` and test diff was captured and supplied to a focused review, which returned PASS. Attempts to send a follow-up to the synchronous reviewer were rejected by the delegation tool; one attempt had no valid agent ID, and the tool then reported that `write_agent` supports background agents only. The final focused review was therefore a new task with the missing diff included.
- **Potential impact:** The first review could not provide a complete verdict, creating an avoidable extra review handoff and delaying the final checkpoint. No missed code defect was identified.
- **Suspected cause (hypothesis):** The initial review assignment provided paths and QA evidence but not the diff itself; the synchronous task result also did not provide a usable follow-up channel in this interaction. The evidence does not show whether this limitation applies to all review assignments or runtimes.
- **Recommended investigation / possible improvement:** Include the actual scoped diff (or confirm reviewer access to it) in the initial Code Reviewer handoff, together with QA evidence and approved criteria. If follow-up is expected, use a delegation mode that exposes a supported continuation handle.
- **Verification suggestion:** In the next comparable change, confirm the reviewer receives and cites the actual diff on the first pass and returns a final verdict without needing a replacement review dispatch.

## Positive observations worth preserving

- The owner’s spec and plan approval gates were observed before Feature 017 implementation; the owner explicitly accepted the final story checkpoint.
- The test-app feature stayed small: one existing app file, its existing test module, and its README changed for runtime behavior. The focused `unittest` suite passed 10 tests; QA also exercised flagged/unflagged positional and prompt input, blank input, EOF, and multiple values. The owner accepted the result.
- QA and Code Review reported actual verdicts and limitations rather than claiming real-terminal echo verification that had not occurred.
- When the nested-project boundary was identified, the workflow chose the existing repository-root Factory context rather than silently initializing a nested Git repository or duplicating installation files.

## Handoff to Software Factory Lead

Use this report as evidence for investigation, not authorization to implement changes. The two findings are candidates: the first is an unresolved runtime/workspace test limitation, and the second is a concrete review-handoff inefficiency. Verify each against the intended supported runtime and workflow before proposing a change. Any Factory improvement should follow the existing owner-approved Spec Kit workflow.
