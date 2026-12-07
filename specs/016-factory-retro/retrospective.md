# Factory Retrospective — Feature 016 (Factory Retrospective Skill), 2026-12-07

This report is written for a Factory Lead who cannot see the source repository or session. Recommendations are evidence for Factory Lead evaluation and investigation, **not authorization to implement anything**.

## Source and scope

- **Project:** Software Factory (`mattjohns92/spec-factory`, branch `main`). This is the Factory's own repository, so findings may be either application-specific (to this feature) or potentially Factory-wide, as labeled below.
- **Reviewed work:** One Spec Kit development session that built Feature 016, a manually invoked `factory-retro` skill. The session used a small `test-app/` (Features 017 and 018) as the target for exercising Factory workflows. Feature 016 is the single feature reviewed, so the report is saved in its existing folder. Features 017/018 appear only as test evidence.
- **Session identity:** A VS Code agent-host session, 2026-12-05T23:20Z to at least 2026-12-06T21:45Z (about 22 hours elapsed, mostly idle owner time; active duration is unknown).
- **Evidence inspected:**
  - The session's three saved checkpoint summaries. These were written by the Factory Lead (an AI agent) and are secondhand records, not raw transcripts.
  - Aggregate event counts from the session event log. About 7,550 events, including 56 user messages and 407 assistant turns. Specialist selections: Code Reviewer 25, QA Engineer 22, Engineer 16, Architect 7, Factory Lead 30.
  - The Factory's `code-reviewer` and `factory-lead` agent instructions.
  - Repository state: `.specify/feature.json` and the file listings of `specs/016-factory-retro/` and `docs/retrospectives/`.
- **Not inspected or unavailable:**
  - Raw message content of the session.
  - The Feature 016 QA/review/summary files, spec, plan and tasks beyond the checkpoint descriptions.
  - Specialist-agent internals.
  - Per-role model telemetry, which the checkpoints say was generally not exposed.
  - Final token and cost totals. Only the early usage record (2 premium requests and 89.5 s API time at the first shutdown, 2026-12-05T23:24Z) was seen, and it is not a session total.
- **Effect of limits:** Findings rest mainly on checkpoint summaries, so they are only as reliable as those summaries. Counts, durations and causes not stated there are unknown.

## Executive summary

The session followed Factory gates well: owner approval of spec and plan, story-by-story QA and review, and honest PARTIAL results instead of premature acceptance. Three process observations are supported. (1) Code Review returned PARTIAL repeatedly because of missing or unusable review inputs. (2) A stale feature selector forced a workaround when moving between features. (3) A multi-file documentation patch applied only partially and was caught by inspection. None is shown to have shipped a defect. US-001 was accepted by the owner. US-002 is implemented and unit-tested but **not accepted**. It still needs a fresh rich report from the updated skill, which this report may help supply.

## Prioritized findings

### 1. Code Review repeatedly returned PARTIAL for missing review inputs (P2, potential Factory-wide)

- **Observed behavior:** Per checkpoints, Code Review was PARTIAL at least three times: Feature 016 US-001 (no accessible baseline diff); Feature 017 (diff not supplied, then PASS once the actual diff was given in a focused re-dispatch); Feature 016 US-002 (reviewer found no defect but could not verify runtime report portability, and its read-only tools could not write `review.md`, so the Lead must record the handoff).
- **Evidence and provenance:** From the Lead's checkpoint summaries. The Code Reviewer instructions already say to report an incomplete review, not PASS, when the diff or requirements are missing, and the Factory Lead instructions say to delegate review of "the actual story diff". The reviewer behaved as designed in the cases described. In the Feature 017 case, a re-dispatch with the diff gave PASS with no findings. Not seen: the raw assignment text.
- **Potential impact:** Each PARTIAL costs an extra review dispatch and delays story closure. No missed defect was identified.
- **Suspected cause:** Unknown. A hypothesis is that review assignments passed file paths and QA results, not the diff, and that untracked new files give no baseline diff in an ordinary `git diff`. The checkpoints say the latter caveat applies to `git diff --check`.
- **Recommendation (for investigation):** Check whether the Lead's review handoff should always embed or point to a reviewer-readable diff, including for untracked files, and whether the review-record write path for the read-only reviewer needs a defined owner.
- **Priority and confidence:** P2 because it recurred and adds rework, with no quality loss. Confidence 7/10 that the pattern is real, 4/10 on the cause.
- **Verification:** In the next story, the first review pass cites the actual diff and returns a final PASS or FAIL without a replacement dispatch.

### 2. Stale Spec Kit feature selector required a workaround (P3, potential Factory-wide)

- **Observed behavior:** When work returned to Feature 016 after Features 017/018, the prerequisite script selected Feature 018. The Lead resolved Feature 016 using a non-persisting `SPECIFY_FEATURE_DIRECTORY` override with `-PathsOnly`.
- **Evidence and provenance:** Checkpoint 3 states this. Inspection confirmed that `.specify/feature.json` currently reads `{"feature_directory": "specs/018-numbered-task-display"}`, while the active work is Feature 016.
- **Potential impact:** Prerequisite checks could target the wrong feature if no one notices. The workaround avoided that here.
- **Suspected cause:** Likely the selector records the last-created feature and is not updated when the owner changes focus. Not confirmed.
- **Recommendation:** Investigate whether the Factory should state the selector's expected behavior when resuming an older feature. Do not change the selector silently.
- **Priority and confidence:** P3, since a safe workaround was used. Confidence 8/10 on the observation, 4/10 on the cause.
- **Verification:** Resume an older feature and confirm that prerequisites resolve to it, or that the Lead states which feature was selected.

### 3. Partial application of a multi-file documentation patch (P3, potential Factory-wide)

- **Observed behavior:** A broad patch to update filename rules across Feature 016 documents failed. Only `spec.md` was confirmed changed. `plan.md` still had the older wording and other documents needed alignment.
- **Evidence and provenance:** Checkpoint 2 describes this. The Lead noticed by inspecting `plan.md`. The final state of these documents was not inspected for this report.
- **Potential impact:** Approved artifacts could disagree with each other if the gap had gone unnoticed. This was caught in-session.
- **Suspected cause:** Unknown.
- **Recommendation:** Consider asking leads to verify each file after any multi-file edit. This is already the effective practice shown here.
- **Priority and confidence:** P3 because it was self-corrected. Confidence 8/10.
- **Verification:** After multi-document edits, a per-file check (for example, a search for the old wording) is recorded.

### 4. US-002 acceptance blocked on a rich report from a live session (P2, application-specific to Feature 016)

- **Observed behavior:** QA's blind recipient exercise on the existing Feature 018 report failed. That report predates the US-002 format and lacks inline evidence and finding detail. QA then correctly refused to treat it as proof. T009–T012 remain open.
- **Evidence and provenance:** Checkpoint 3: 13 structural tests passed and source and bundled skills were byte-identical (6,114 bytes), but runtime portability was unverified.
- **Potential impact:** Passing unit tests alone cannot show reports are portable. Acceptance depends on real report output.
- **Suspected cause:** The test sample was generated before the requirement existed.
- **Recommendation:** Run the blind recipient exercise on this report only if it meets the criteria, and record the actual answers and any gaps. This report is a candidate sample but was generated by the skill's author context, so a recipient with no session context is needed.
- **Priority and confidence:** P2, since it gates a story. Confidence 9/10.
- **Verification:** A recipient with no source access can state scope, findings, evidence, impact, recommendation and limits from this file alone.

## Positive observations

- Approval gates were respected: the owner approved the spec, plan and each story. The Lead declined to treat "get this published" as acceptance of a blocked story.
- QA reported actual failures, such as the stale report, and a focused clarification corrected an over-strict witness standard.
- Existing reports were never overwritten. A rename was hash-verified and the destination was checked first.
- The Lead avoided workarounds that would create a nested Git repository or copy Factory files into `test-app/`.

## Handoff guidance for Factory Lead investigation

1. Review finding 1 first, using the raw review assignments if available, since they were not seen here.
2. Treat findings 2 and 3 as small hygiene checks.
3. Finding 4 is Feature 016-specific.
4. Usage, duration and cost are unknown beyond what is stated above, and no claim is made about them.
5. Nothing here has been independently verified beyond the evidence listed.
