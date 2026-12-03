# Data Model: Bug Workflow Handoffs

These are existing artifacts and handoff fields, not a new database or mandatory tracking system.

## Original Bug

- Owner report, intended behavior, observed symptom and any supplied reproduction evidence.
- Original bug slug and links to the initial assessment, fix and verification reports.
- Missing evidence, risk classification and any required owner decision.

## Attempt

- Unique slug, relationship to the original bug and preceding attempt, and correction-attempt number.
- Official assessment and fix reports, including the original reproduction, proposed scope, changes and deviations.
- Relevant implementation state, including changed files and sufficient content identity to identify stale verification or review.
- Prior reports remain intact. Slugs must be unique and must not be used to circumvent official guardrails.

## QA Handoff and Verification Report

- Attempt identity and implementation state actually checked.
- Actual verifier, original reproduction, commands or actions, results, verdict (`verified`, `partial` or `failed`), findings and limitations.
- Lead writes the official-format `test.md` faithfully from the handoff and identifies Lead as writer and QA as verifier. Missing or inconsistent evidence cannot support `verified`.
- Verification applies only to the checked implementation state; a subsequent relevant change requires fresh affected checks.

## Review and Retry State

- Reviewer, attempt and actual change reviewed, findings, and whether re-review is required.
- Correction-attempt limit: owner-configurable non-negative count, default two after the initial failure; invalid input is reported. Existing approval boundaries still apply.
- States: assessment → approval if required → fix → QA → review → complete, or a bounded linked correction attempt. Block or escalate if evidence is missing, safe continuation is unavailable, scope materially changes or the limit is reached.
