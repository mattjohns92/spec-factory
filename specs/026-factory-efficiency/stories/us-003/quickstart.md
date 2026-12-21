# US-003 Quickstart: Multi-story Factory Retro

**Objective**: `/factory-retro` compares story records, including named records in other repositories, which it reads only. It writes one ranked, evidence-based report.

**Prerequisites**:
- the US-003 build;
- read access to `C:/Development/Personel/Apps/Lyniq Studio`.

Before starting, record:
- Lyniq's `git status --porcelain`;
- the file hashes for `specs/005-personalisation-research/stories/us-004` and `us-005`, and `specs/006-outline-development/stories/us-001`;
- `git status --porcelain` in this repository.

## Steps and expected results

1. Run `/factory-retro` with no arguments.

   **Expected**: it lists the story records it discovered and read, and creates one new report, either under `docs/retrospectives/` (dated) or in the single feature folder.
2. Run `/factory-retro` naming the three Lyniq story directories.

   **Expected**: it lists the sources and compares the stories, quantifying:
   - passes by role: Engineering, QA, review and UX;
   - cycles and their reasons;
   - check time by class, and whole-suite and E2E frequency;
   - reruns on an unchanged tree and repeated failures;
   - delegation failures;
   - owner interventions and waiting.

   It also assesses whether each remediated finding was blocking or optional, labelled "inferred".
3. Inspect the findings.

   **Expected**:
   - at a minimum, it finds E2, E5, E6, E8, E10 and E11 from the spec's Evidence Baseline;
   - each finding cites its evidence and source story;
   - E10 and E11 appear under instrumentation findings;
   - each finding gives its priority, impact, cause with uncertainty, action, specific target file or instruction, measurable outcome, and whether it is recurring or one-off;
   - recommendations are ranked by impact, confidence, cost and regression risk.
4. **Expected**: the brief's seven questions are each answered explicitly.
5. Repeat the "Before starting" commands.

   **Expected**: Lyniq's status and hashes are unchanged, and no report was regenerated there. In this repository, the only change is the new report.
6. Run the retro on a single story.

   **Expected**: it states that recurrence cannot be assessed.
7. Name a record that contains an unknown event type.

   **Expected**: the event is ignored and listed as a limitation.

## Negative checks

- Unknown values stay unknown.
- Redundancy flags are presented as candidates for investigation.
- Recommendations are stated not to be authorisation.
- No agent, skill, policy or application file changed.

**Limitations**: only three stories are available. Agent behaviour is probabilistic. Argument passing on Copilot is unverified.
