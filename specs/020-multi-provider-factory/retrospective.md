# Factory Retrospective — Feature 020 Release

**Project:** `mattjohns92/spec-factory`
**Reviewed scope:** The Feature 020 v0.2.8 release work visible in this session, from release-readiness follow-up through GitHub publication on 2026-12-11 UTC.

## Executive summary

Feature 020 was released as v0.2.8. The 748-test suite passed with seven skips; candidate archives matched the explicit allowlists, the sdist rebuilt to identical wheel contents, and hashes of the published assets matched the candidate. A release-specific code review passed.

Two process improvements are supported by this session: provide a reviewer the actual diff and current verification evidence in the initial handoff, and include untracked files in final whitespace checks. Both issues were caught and resolved before publication. No product defect or release failure was identified in the reviewed evidence.

## Scope and evidence

This report uses the current conversation and these project records: `RELEASING.md`, `stories/us-004/qa.md`, `stories/us-004/review.md`, and `stories/us-004/summary.md`. The release and artifact results below were directly observed in this session; earlier story-level checks and provider exercises are cited from the QA and review records rather than re-run here.

The final release was [Spec Factory v0.2.8](https://github.com/mattjohns92/spec-factory/releases/tag/v0.2.8). The published tag points to commit `3f3d3d57c58b87e3a708b9e651e6e74ac9ee18e8`. The full suite reported 748 tests in 685.355 seconds, with seven skips. The wheel and sdist matched their explicit allowlists (34 and 35 members); all 24 bundled assets matched source bytes, and rebuilding the wheel from the sdist produced identical contents. Downloaded release-asset hashes matched the candidate.

**Limitations:** I did not inspect raw provider transcripts or independently repeat the QA, build, or publication checks. Reviewer model/identity and the reasons for the seven skips were not established in the inspected artifacts. The Code Review record says no clean pre-US-004 baseline was available, so attribution of earlier dirty changes remains unknown. No live Spec Kit integration switch was performed.

## Findings

### R1 — Initial release-review handoff omitted the actual diff and final evidence

- **Classification:** Potential Factory-wide process issue; this is one observed handoff, not evidence of a recurring pattern.
- **Observed behavior:** The first release-specific Code Reviewer response was `INCOMPLETE`. It said the actual diff and current v0.2.8 test/build evidence were not available. The Lead then supplied the exact version hunks, tag state, and candidate details; after the full test and archive evidence was available, the reviewer returned PASS. A later review also identified a missing build-environment entry in the QA records; that entry was added and the finding was closed.
- **Evidence and provenance:** The reviewer’s first response explicitly listed “Actual diff: Not provided” and said final test/archive evidence was pending. In this conversation, the Lead subsequently supplied the release diff and candidate results. The reviewer’s later response confirmed PASS on the release hunks and closed the documentation finding after Python, uv, OS, and architecture were recorded. No sensitive information is included.
- **Potential impact:** The review remained incomplete until additional handoffs supplied evidence, requiring extra coordination before release. No product defect or publication error resulted.
- **Suspected cause:** The initial assignment described the scope but did not include the actual patch or the final candidate evidence. The reviewer reported that the diff was not available through its read-only tools. Any broader cause is unknown.
- **Recommendation:** For release reviews, include the bounded diff (or an accessible patch artifact), current test results, archive checksums, and tag/release state in the first handoff. This is a recommendation for Factory Lead evaluation, not authorization to change the workflow.
- **Priority and confidence:** **P2 — Moderate**, because the missing evidence blocked review completion for a release gate; confidence is **high** that the evidence was absent initially and later supplied, but the amount of avoidable delay is not measured.
- **Verification:** In a future release, check that the reviewer’s first response can cite the exact reviewed diff and candidate evidence without reporting missing inputs.

### R2 — Earlier diff checks did not cover newly added files

- **Classification:** Potential Factory-wide verification-process issue; one occurrence only.
- **Observed behavior:** An earlier `git diff --check` passed while Feature 020 documents were untracked. After staging, `git diff --cached --check` reported five trailing-whitespace lines in `checklists/requirements.md` and `stories/us-001/qa.md`. The formatting was corrected; the staged check then passed before the release commit.
- **Evidence and provenance:** The direct tool output identified two lines in the checklist and three lines in the US-001 QA document. The subsequent staged check returned PASS. This is a formatting-only issue; no released package asset or runtime behavior was affected.
- **Potential impact:** A check limited to tracked changes can miss whitespace issues in new files, allowing avoidable formatting noise into a commit.
- **Suspected cause:** `git diff --check` does not include untracked files. The initial check was run before staging; the cause of the original whitespace itself is not established.
- **Recommendation:** Include newly created files in the final whitespace check, for example by checking the staged diff before committing. This is an evidence-backed suggestion for Factory Lead evaluation, not authorization to implement it.
- **Priority and confidence:** **P3 — Low**, because the issue was limited to documentation formatting and was corrected before commit; confidence is **high**.
- **Verification:** Confirm the staged-diff check passes after all new files are staged and before future commits.

## Other observed retry

An ad-hoc version-consistency assertion initially failed because it required every README wheel URL to use v0.2.8, including valid historical v0.1.8 examples. The check was corrected to require each URL and filename to agree with one another and to confirm that the current version was present; it then passed. This was a check assumption error, not a product defect.

## Positive observations

- The existing v0.2.7 tag and published assets were checked before release. They were left untouched; v0.2.8 used a new version and tag.
- Full tests, explicit archive inventories, source-byte parity, and sdist-to-wheel reproducibility were checked before publication.
- The published wheel and sdist were downloaded and their hashes matched the verified candidate.
- Provider behavior claims remained bounded: both provider CLIs had representative role/delegation, approval-boundary, and remediation checks in the QA record, while no live Spec Kit switch was claimed.
- The staged whitespace check caught the untracked-document issue before commit, and the final repository status was clean after publication records were pushed.

## Factory Lead handoff

Evaluate the two findings as process-improvement evidence. The review-handoff concern has one observed instance; the untracked-file check gap was corrected in this release. Neither finding authorizes implementation or establishes a general failure without further evidence.
