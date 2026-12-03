# Implementation Plan: Factory Lead Bug-Fixing Workflow

**Branch**: `main` | **Date**: 2026-12-03 | **Spec**: [spec.md](spec.md)

**Status**: Approved by owner on 2026-12-03; implementation prerequisites and checks remain.

## Summary

Add a small, skill-driven bug route to Factory Lead. Reuse Spec Kit's opt-in bug extension and existing specialists, with read-only QA returning actual verification evidence for Lead to write the official-format report. Preserve prior reports across bounded retries, using fresh linked attempt slugs when the upstream process and runtime support them. See [research.md](research.md) for the source evidence, owner decisions and feasibility limits.

## Technical Context

**Language/Version**: Markdown agent and skill instructions; Python 3.11+ for existing package and test tooling.

**Primary Dependencies**: Spec Kit's official opt-in bug extension, VS Code Copilot native skills and specialist delegation. The local Specify CLI reports 1.0.6; the upstream v1.0.6 bug extension declares `>=0.9.0`. Installed-package availability and delegated skill access are not yet demonstrated.

**Storage**: Official `.specify/bugs/<slug>/` assessment, fix and test reports in the affected disposable or owner-authorized project. No new database or controller.

**Testing**: Existing Python `unittest` suites, package and refresh checks, and disposable-project scenario exercises. Structural instruction tests alone do not prove live agent behavior.

**Target Platform**: Existing Spec Factory Git-repository and supported workspace installations using native Copilot.

**Project Type**: Packaged instructions, skills and installation assets.

**Performance Goals**: No quantitative performance target was requested.

**Constraints**: Preserve native permissions, read-only QA, user work and model preferences; do not silently install the extension, overwrite reports or claim unobserved delegation. Do not modify an existing application, commit, publish or release without authorization.

**Scale/Scope**: Five owner-specified acceptance scenarios, one initial fix and a configurable default of two correction attempts after an initial failure. No separate workflow engine.

## Constitution Check

*The constitution is a draft pending owner ratification; its applicable safeguards are used as planning guidance.*

- **Foundation and separation**: Reuse the official extension; do not force routine bugs through the feature specification and plan process.
- **Owner authority and permissions**: Gate high-risk, destructive and materially ambiguous repairs; preserve native permissions and pause on denied or unavailable operations. This feature's specification is approved; this plan still requires approval.
- **Roles and evidence**: Engineer implements, QA independently verifies, and Code Reviewer reviews the actual final change. Actual runtime independence and effective permissions must be evidenced rather than assumed.
- **Safety and simplicity**: Keep prior artifacts and unrelated work intact; no extra controller, permission engine, provenance subsystem, telemetry prerequisite or mandatory model-resolution command.
- **Bounded correction**: Default to two correction attempts after initial failure. Respect the constitution's three automatic cycles per failure category unless the owner explicitly approves more.
- **Post-design assessment**: No intentional violation identified. Direct delegated execution, the Lead-authored test artifact adaptation and linked unique-slug retries remain feasibility gates, not proven capabilities.

## Project Structure

### Documentation

```text
specs/011-factory-bug-fixing/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── contracts/
│   └── bug-workflow.md
├── quickstart.md
└── tasks.md             # Generated after plan approval
```

### Product and verification surfaces

```text
.github/agents/                         # Factory Lead and relevant specialists
.github/skills/factory-handoff/         # Existing bounded handoffs, if needed
src/specfactory/assets/.github/         # Matching distributable copies
src/specfactory/bundle.py               # Asset list only if a new skill is needed
pyproject.toml                          # Package allowlists only if assets change
scripts/check_factory_readiness.py      # Only if managed asset inventory changes
tests/unit/                             # Instruction and asset regression checks
tests/integration/                      # Installation, refresh and distribution checks
README.md                               # Owner-facing workflow and limitations
```

**Structure Decision**: Prefer existing Lead and specialist profiles and `factory-handoff`; add a dedicated packaged skill only if needed to keep the route understandable. If an asset is added, wire its bundled copy, package allowlists, inventory, installer/refresh behavior and relevant checks together. Do not vendor or rewrite the official extension.

## Design and Execution Sequence

1. **Establish compatibility in disposable projects.** Inspect the installed Spec Kit distribution and use the extension's supported installation path only with necessary permission. Verify whether its three skills are installed and usable in actual delegated contexts. Do not change the existing application or install the extension silently in a user's project. Treat missing skills, denied actions and unavailable live evidence as blockers or limitations.
2. **Route and assess.** Teach Lead to recognize a bug, ask only for essential missing information, record the starting worktree state, and delegate official assessment to Engineer. Carry the original report, slug, reproduction, assessment, proposed files and risks in the handoff. Preserve unrelated work. If the symptom remains unreproduced, record the evidence and request essential missing information rather than claim a fix.
3. **Apply the risk gate and fix.** For straightforward low-risk work, delegate the official fix to Engineer within the assessed scope. Seek explicit owner approval before consequential high-risk, destructive or materially ambiguous repairs. Reassess and pause if new evidence materially changes scope or risk.
4. **Verify and write the report.** Delegate QA the official bug-test verification procedure and the exact attempt's assessment, fix, implementation state and original reproduction. QA runs checks and returns its real verdict, commands, results, findings and limitations without editing source, tests or reports. Lead faithfully writes the official-format `test.md`, identifying QA as the verifier and Lead as the report writer. If direct official skill invocation requires QA to write, label this as a procedural adaptation, not a completed direct invocation. Missing or inconsistent evidence blocks a verified verdict.
5. **Review and repeat.** Delegate Code Reviewer the actual change, relevant artifacts and QA evidence. Each correction attempt receives fresh QA verification and review; no earlier verification may certify changed implementation. Record enough changed-file and content identity in the handoff to detect whether relevant implementation changed after verification or review, including relevant untracked files. Repeat affected checks and review after a change; do not add mandatory telemetry.
6. **Use linked, non-destructive retries.** When QA or review finds an actionable defect, Lead coordinates another bounded Engineer → QA → Code Reviewer cycle. Prefer a new unique bug slug and run a fresh official assessment and fix with the original reproduction and previous attempt's findings as inputs; link all reports back to the original bug and preceding attempt. Preserve all prior reports. Test this exact sequence, including Lead-authored verification, before claiming it works. If it cannot safely proceed, pause and report the limitation; if an overwrite is genuinely unavoidable, explain it and seek approval for that specific operation.
7. **Limit retries and report.** An owner may set a non-negative correction-attempt limit for the request; absent a setting, use two after the initial failure. Reject invalid settings explicitly instead of silently defaulting; values exceeding existing approval boundaries require owner approval. Escalate when the configured limit is reached, safe continuation is unavailable, or scope materially changes. Report changed files, actual delegation and model observations, checks and review, report locations, limitations and outstanding decisions.
8. **Ship consistently.** Update the relevant repository and bundled instructions, package and refresh surfaces where applicable, plus concise user documentation. Add targeted tests for route, risk gate, artifact handoff, retry identity and limit, preservation of existing work, and missing prerequisites. Do not change the feature-development workflow beyond what is necessary.

## Verification and Handoffs

- Engineer implements only after owner plan approval, using the approved specification, owner decisions, baseline and this plan.
- QA Engineer verifies the actual feature change and the five requested scenarios in disposable projects, recording exact results and distinguishing static checks from observed live delegation.
- Code Reviewer reviews the actual final diff against the approved requirements and plan. Any code change after review requires focused re-review.
- Run the smallest relevant existing tests first; include package/distribution and refresh checks when changed assets require them. See [quickstart.md](quickstart.md).
- If the delegated runtime, extension installation, original reproduction, QA report handoff or retry mechanism cannot be exercised, report the exact blocked or partial result; do not mark the acceptance scenario complete.
- No model-resolution script or telemetry is a prerequisite. Use configured model preferences where supported and report observable actual models; otherwise report unknown. Do not silently exceed the approved cost policy.

## Complexity Tracking

No new workflow engine, approval engine, permission controller or provenance system is proposed. Linked attempt reports reuse official artifacts; their feasibility must be demonstrated rather than assumed.
