# US-004 Code Review

**Overall status: PASS for the supplied tracked diff.** The final Code Reviewer inspected the complete supplied working diff against HEAD, the approved criteria, and the QA evidence; no actionable defect was identified. A clean pre-story baseline was unavailable, so the origin of previously dirty changes cannot be attributed confidently to US-004. This attribution limitation does not change the PASS verdict for the supplied diff.

**Review record:** The Code Reviewer returned read-only reports for the original T040 hunks, omitted fixture/distribution hunks, T044 test changes, a final focused re-review, and the complete supplied tracked diff. The T040 excerpts had no findings. The T044 review found that semantic assertions in the requirements-discovery test still read a root copy rather than the canonical shared source; Engineer corrected the target and final review confirmed the gap is closed. The final complete-diff verdict is PASS with no actionable findings. The Factory Lead recorded these handoffs here; the reviewers did not write this artifact.

**Reviewer model and identity:** Unknown. The review handoffs did not establish a distinct reviewer/author identity, so no independent-identity claim is made.

## Scope and evidence

Reviewed against Feature 020's approved specification and plan, US-004 tasks T035-T044, `stories/us-004/quickstart.md`, and QA evidence in `qa.md`. The final review covered the supplied complete tracked diff, including:

- `src/specfactory/refresh.py`
- `src/specfactory/cli.py`
- `src/specfactory/bundle.py`
- `src/specfactory/assets/scripts/install_factory.py`
- `src/specfactory/assets/scripts/check_factory_readiness.py`
- `src/specfactory/assets/scripts/upgrade_factory.py`
- `tests/unit/test_refresh.py`
- `tests/unit/test_upgrade.py`
- `tests/unit/test_public_package.py`
- `tests/integration/test_refresh_workflow.py`
- `tests/integration/test_public_distribution.py`
- `README.md`
- The supplied US-004 diff excerpts and the US-004 QA report

The worktree was already dirty before US-004. In particular, `README.md`, `tests/integration/test_public_distribution.py`, and `tests/unit/test_public_package.py` already contained uncommitted changes. Feature 020 artifacts were untracked. The origin of pre-existing changes in those files is unknown; this review does not attribute their complete repository diff to US-004.

## Review observations

- The reviewed refresh path uses the full bundled provider inventory while limiting applicable updates to validated assets recorded in the existing manifest. The supplied tests cover not adding unrecorded assets, preserving historical records, and refusing to replace an unknown customized provider path.
- The reviewed workspace upgrade fixtures remain Copilot-only; standard-repository fixtures explicitly install Both. The fixtures rewrite manifest-recorded paths and use the matching managed inventory.
- The supplied wheel test verifies Both-mode manifest membership and installed bytes against the wheel assets.
- The README distinguishes explicit additive `init --provider`, refresh of validated manifest-recorded assets, and disabled recovery-only `upgrade`.

These are static review observations; they do not establish live provider compatibility.

## Findings and classification

**No actionable implementation finding was identified in the originally supplied T040 code hunks.** The later T044 test-coverage finding and its disposition are recorded below.

The supplied complete tracked diff was reviewed and received a **PASS**. The worktree was already dirty before US-004, and some tracked files had unrelated or pre-existing changes. Because no clean pre-story baseline exists, the origin of those changes cannot be confidently attributed to this story. This limits attribution, not the verdict on the supplied diff.

**Acceptance impact:** No code defect blocking an approved criterion was found in the supplied diff.

**Direct-blocker status:** No implementation blocker was identified by review.

**Origin confidence:** No defect origin is claimed. Missing baseline evidence is not proof of either introduced or pre-existing origin.

## QA evidence and separate runtime limitation

QA's final cross-story verification is **PASS WITH LIMITATIONS**. It records the final full-suite result, post-correction focused tests, install integration suite, offline wheel/sdist build and exact bundle-byte parity, and live provider role/delegation/remediation evidence. An earlier workspace test invocation failed during unittest selection; the correctly qualified test then passed. This was a QA selector error, not a demonstrated product failure.

Both provider CLIs were exercised for Factory Lead invocation, native specialist delegation, approval-boundary handling, and bounded Engineer remediation in disposable targets. These checks do not establish a live Spec Kit integration switch, and no switch was performed. The stale US-003 test-app copy is not treated as current-US-004 evidence. QA did not claim broader live workflows than those actually exercised.

The Code Reviewer ran no commands or tests and did not inspect the built archives. QA's test/build results and provider-session transcripts are cited as supplied evidence, not as reviewer-executed checks. The review does not claim distinct author/reviewer identity and is not a security audit.

## T044 final focused review

The initial T044 hunk review identified a test-coverage defect: `tests/unit/test_requirements_discovery.py` compared the packaged skill bytes to the canonical shared source, but its semantic safeguard assertions still read the root `.github/skills/requirements-discovery/SKILL.md` copy. That left the canonical/package semantic safeguards without those assertions.

- **Evidence:** The supplied T044 hunk redirected the byte-parity comparison to `factory-source/shared/skills/requirements-discovery/SKILL.md` but left the semantic assertions on the root copy.
- **Acceptance impact:** No current policy-content failure was observed; the issue weakened future verification that canonical/package safeguards remain present.
- **Direct-blocker status:** It blocked meaningful execution of those specific semantic assertions against the canonical/package skill; it did not block implementation.
- **Feature 012 relationship/origin:** The initial reviewer attributed the coverage regression to the supplied T044 test hunk. The final focused reviewer did not have a clean baseline and did not independently establish origin; that limitation is retained.
- **Feature 019 triage:** In-scope defect in test verification, corrected.
- **Disposition:** Engineer changed the semantic assertions to read the canonical shared requirements-discovery skill while retaining canonical-to-package byte comparisons. The full suite then passed under independent QA.

The final focused review inspected the corrected test and the Lead-made local parity edits in `.github/instructions/software-factory.instructions.md`, `.claude/rules/software-factory.md`, and both root `factory-handoff` skill copies. It found the prior semantic-oracle concern closed and no issue in the local parity edits. QA reported all 16 root and packaged rendered assets matched the canonical renderer.

**Final verdict: PASS for the supplied tracked diff.** No actionable finding remains. The reviewer inspected the complete diff against HEAD and the QA evidence, but did not have a clean pre-story baseline; authorship/origin attribution for pre-existing dirty changes remains unknown. The final reviewer ran no commands or tests; the 748-test result, package checks, and live-provider evidence are QA/session evidence, not reviewer-executed checks. This verdict is not owner acceptance of US-004.
