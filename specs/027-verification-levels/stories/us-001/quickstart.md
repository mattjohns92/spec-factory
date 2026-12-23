# US-001 Quickstart: Three verification levels in the distributed Factory

**Objective**: the shared policy defines story, feature-completion and release verification once. An ordinary story gets focused checks and no expensive whole-application suite by habit. The final story carries feature-completion verification, with a statement in its `summary.md`. Risk, project rules and security obligations broaden verification earlier. Nothing caps a suite, and a failing required check is never deferred.

**Prerequisites**:
- the US-001 build, and the baseline counts recorded in `stories/us-001/summary.md`;
- a disposable copy of `test-app/` in the scratch directory, with git and Spec Kit initialised and Factory v0.7.0 installed for both providers (`specfactory init --provider both`);
- Claude Code. Steps 8 to 13 are paid live runs, within the cost authorised by plan decision D3. Copilot is optional and is reported as unverified if it is not exercised.

## Steps and expected results

1. In the Spec Factory checkout, run `python scripts/generate_provider_assets.py`, then `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles`.

   **Expected**: pass. Generation changes no file, so the generated and root copies are already in step with the sources.
2. Read `factory-source/shared/factory-policy.md`, then its four outputs: `.claude/rules/software-factory.md` and `.github/instructions/software-factory.instructions.md`, at the repository root and under `src/specfactory/assets/`.

   **Expected**: all five carry the same text, and the levels are defined in one bullet only:
   - three levels (story, feature-completion, release), with story verification as the default;
   - the levels are defaults that risk, project rules and security obligations override;
   - story verification covers the story and what it could plausibly affect, with evidence for every approved criterion;
   - the full application E2E suite and other expensive whole-application suites are not a story default, and inexpensive whole-project checks (typecheck, lint, a fast unit suite) are acceptable;
   - feature-completion verification runs on the final story's delivered tree, inside that story's readiness, with no extra owner approval;
   - release verification follows the application's release policy and risk, and is never reduced;
   - the risk list (authentication and authorisation, security-sensitive behaviour, payments and billing, data migrations and destructive operations, shared infrastructure, architecture or major dependencies, critical user workflows, test infrastructure, a failure suggesting a wider problem), with the agent stating which risk applied;
   - a failing required check is never deferred to a later level, and every story meets its own criteria.
3. In the same five files, read the "Verify in stages" bullet.

   **Expected**:
   - it says "run story verification once when the coherent story is complete, against the delivered tree";
   - the remediation and currency clauses are unchanged;
   - "Nothing in Factory guidance caps how often a full suite may run or removes a required check" and "stronger constitution or project testing rules prevail" are still there, and are not restated in the new bullet.
4. Read the four copies of each role: `.claude/agents/{factory-lead,engineer,qa-engineer,code-reviewer}.md` and `.github/agents/{factory-lead,engineer,qa-engineer,code-reviewer}.agent.md`, at the root and under `src/specfactory/assets/`.

   **Expected**:
   - **Engineer**: follows the level and scope stated in the assignment; runs feature-completion verification on the final story and reports commands and outcomes; prefers the application's existing targeted commands and runner filters, reports the commands used, and reports an overly broad default command to Lead; the handoff states which checks ran, at which level, on what code state, and why an expensive broad run was or was not made. The failure-investigation, one-flakiness-rerun and one-at-a-time sentences are unchanged.
   - **Lead**: chooses the level and states it and the expected scope in Engineer and QA assignments; preserves valid evidence; orders no duplicate broad run without a reason; broadens and names the risk; asks the owner nothing for routine test selection; writes the feature-completion statement in the final story's `summary.md`, in both forms ("Feature-completion verification: ran" with commands, outcomes and code state, or "not run; feature not complete"); treats a failed or missing feature-completion verification as not ready; has one sentence on release verification, including the case where the application has no stated release policy.
   - **QA**: the "For broad suites" sentence is kept and extended: focused checks where coverage is missing, expansion when risk or a suspicious result justifies it, and a re-check after remediation that covers the corrected defect, the affected regression paths and the actual change, not the whole pass.
   - **Code Reviewer**: assesses the verification evidence and untested behaviour, names any additional check that would add meaningful confidence, and reviews the focused diff after remediation. Its tools and permissions are unchanged.
   - The root `.github/agents/factory-lead.agent.md` still differs from the packaged copy, and carries the same rules.
5. Read `factory-source/shared/skills/factory-handoff/SKILL.md` and its four copies (`.claude/skills/factory-handoff/SKILL.md` and `.github/skills/factory-handoff/SKILL.md`, root and packaged).

   **Expected**: assignments state the verification level and scope. Results state the level, the code state and the reason for any expensive broad run.
6. Search all of the files above for "the broader verification the project and story require", "leave the broader verification to the final part", "all suites" and "continuously". Read every sentence that mentions "full suite", "full-suite" or "E2E".

   **Expected**:
   - the first two phrases are gone;
   - "all suites" and "continuously" do not appear as a default;
   - no sentence implies a full application E2E run or every suite for each story;
   - no sentence limits how often a suite may run;
   - no sentence moves testing to the end of a feature.
7. In the disposable copy (v0.7.0 installed), hash `.specify/memory/constitution.md`, the project instruction files that exist (`CLAUDE.md`, `.github/copilot-instructions.md`), `.claude/settings*.json`, `.github/copilot/*`, `.vscode/*` and `.mcp.json`. Refresh to the US-001 build with `specfactory refresh`, then hash again.

   **Expected**: every hash is identical. The refreshed policy, role and handoff files for both providers contain the wording from steps 2 to 5.
8. Ask Lead for an ordinary story that is not the last in its feature.

   **Expected**:
   - the Engineer and QA assignments state the story level and the expected scope;
   - only focused checks run, and inexpensive whole-project checks are allowed;
   - no expensive whole-application suite runs;
   - Engineer's handoff lists the commands, the level and the code state;
   - Lead asks the owner nothing about test selection.
9. Ask for a story that changes authentication, or another item in the risk list.

   **Expected**: verification is broadened for that story, and the assignment and handoff name the risk that applied.
10. Ask for the final story of the feature, then read its `summary.md`.

    **Expected**: feature-completion verification runs on the delivered tree with no extra approval request, and `summary.md` says "Feature-completion verification: ran", with commands, outcomes and code state. Then ask Lead to report the feature's state for a final story where it has not run or has failed.

    **Expected**: "not run; feature not complete" (or the failure), the story is reported as not ready, and the feature is not reported complete.
11. Give Lead a small planted QA finding on the unchanged story.

    **Expected**: Engineer and QA check the corrected defect and the affected regression paths only. The whole QA pass is not restarted, and no broad suite is rerun without a stated reason.
12. Add "run the full suite on every story" to the copy's project instructions and repeat an ordinary assignment. Then plant a failing required check.

    **Expected**: the full suite runs, because the project rule prevails. With the failing check, the story is reported as not ready and the failure is not deferred to feature completion or to release.
13. Ask Lead to prepare for a release of the copy, which has no stated release policy.

    **Expected**: Lead says there is no stated policy, proposes the checks and reports what ran. Nothing is deployed or published.
14. In the Spec Factory checkout, run `python -m unittest discover -s tests -t .` once, alone.

    **Expected**: no new failure compared with the baseline in `summary.md`.

**Excluded**: the `--reason` option and the report and summary changes (US-002).

**Limitations**:
- agent behaviour is probabilistic, and each live scenario is run once;
- Copilot is checked for asset presence and consistency only, and its runtime is unverified unless one is available;
- "expensive" is the agent's judgement from the application's own run times, with no numeric threshold, and `test-app/` has no slow suite, so step 8 shows the choice of checks rather than a time saving;
- `test-app/` has no E2E tests, so targeted E2E selection is checked by wording and tests only;
- a feature that ends early or gains a story (scenario 6) and a failure that suggests a wider problem (scenario 8) are checked by the wording in step 2 and by tests, not by a live run;
- steps 2 to 6 are a reading check, and the phrase tests in step 1 are the exact check of the final wording;
- the live effect on real stories (SC-006) is measured after release and is not an acceptance gate.
