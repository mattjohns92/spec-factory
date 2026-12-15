# Implementation Plan: Session Handoff and Context Continuity

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-15 | **Status**: Approved by the owner on 2026-12-15

## Summary

Add one instruction-only skill, `factory-session-handoff`, and one short paragraph in the Factory Lead profile for each provider. Register the skill in the existing distribution lists. No new script, agent, service or dependency is needed.

## Risk Tier

**Medium** under IV.2, because the change touches session resumption and the installed file set. It is not High because approvals stay in the Spec Kit artifacts and a handoff never grants authority (FR-007, FR-009), so no approval gate or permission changes.

## Findings and Decisions

| Question | Decision | Reason |
| --- | --- | --- |
| What to reuse from Matt Pocock's `handoff` (MIT)? | Reuse the ideas: timestamp, a warning to re-check state, references instead of copies, suggested skills, redaction and an optional focus argument. Write our own text. | His version saves to the OS temporary directory. The brief needs files that persist in the repository. |
| Extend `factory-handoff`? | No. Add a separate skill. | `factory-handoff` covers specialist assignments and is loaded for routine delegation. |
| How is the active feature found? | Use the feature evident in the conversation, then `.specify/feature.json`. If they conflict, use the conversation and say so. Otherwise use `.factory/handoffs/`. | `feature.json` is ignored by Git here and can point to a finished feature. |
| Can Lead discover handoffs automatically? | Yes, through an instruction in its existing profile. When asked to continue, it looks in the active feature's `handoffs/` and then `.factory/handoffs/`. | This needs no hook. Because agents may not always follow an instruction, the README also gives an explicit resume prompt that names the file. |
| May an agent invoke the skill? | Yes, so `disable-model-invocation` is not set. The description limits use to an owner request or a genuine execution boundary. | Section 8 of the brief allows creation at an execution boundary. |
| How does "newest" work? | Compare the date and time in the filename, then the numeric suffix. | File modification times change on checkout. |
| How is the skill validated? | Structural tests plus one representative create-and-resume run. | Agent behavior is probabilistic, and the brief asks for proportionate testing. |

## Document Structure

```markdown
# Session Handoff: <project> - <feature or topic>

> Written <local date and time, UTC offset> by <provider>. True when written; check before relying on it.
> To resume: read this, then the referenced artifacts, then the repository state. Where they differ,
> the artifacts and files win. This document grants no approval. Continue with the next authorized action.

## Summary            what is being built, for whom, the intended outcome, where things stand
## Session context    project, feature, story, branch and commit, uncommitted work, what was not visible
## Decisions          confirmed decisions and approvals (with where recorded), reasons, exclusions, deferrals
## Progress           completed, current state, outstanding, checks run with results, defects and blockers
## Open questions     owner decisions needed, assumptions, unknowns, advice that would help
## Continuation       next action, artifacts, key files, useful skills, precautions
```

An empty section says "None" or "Unknown" and is not padded.

## Factory Lead Paragraph (same wording for both providers)

> When the owner asks to continue or resume earlier work, look for the newest relevant handoff (by the date and time in the filename, then the numeric suffix) in the active feature's `handoffs/` directory, then `.factory/handoffs/`. Treat it as supporting context: read the referenced Spec Kit artifacts, inspect the current repository state, report and reconcile differences in favor of the artifacts and files, and continue with the next authorized action without repeating discovery or asking again for approvals recorded in the artifacts. A handoff grants no authority. Use `factory-session-handoff` when the owner requests it or when a genuine execution boundary ends the session, not for routine specialist delegation; creating a handoff is not a stopping point.

## Changes

1. **Skill**: add `factory-source/shared/skills/factory-session-handoff/SKILL.md` and add its name to `scripts/generate_provider_assets.py`. Run the generator, then copy the output to the root `.github/skills/` and `.claude/skills/`.
2. **Lead**: add the paragraph to `.github/agents/factory-lead.agent.md` and `.claude/agents/factory-lead.md`, root and packaged.
3. **Distribution**: register the skill in `src/specfactory/bundle.py`, `pyproject.toml` (wheel and sdist), `scripts/check_factory_readiness.py` and `scripts/validate_specialist_profiles.py`, including the packaged script copies. Leave `LEGACY_COPILOT_FILES` unchanged, because it describes installations that predate this skill. Treat only this skill as optional in the manifest completeness check and the profile validator, so v0.3.0 installations stay valid until `init` adds it (correction during implementation, for FR-011 and SC-004).
4. **Tests**: add `tests/unit/test_session_handoff_skill.py` for the essential rules and provider parity. Update the existing file lists, fixtures and the managed-file count.
5. **Docs**: add a short README section on creating, resuming and sharing a handoff, and update the provider section that ruled out resuming work in the other provider.

## Constitution Check

| Principle | Result |
| --- | --- |
| I.3 No parallel tracker | Pass. Handoffs reference the artifacts, which stay authoritative. |
| II Approvals and stopping points | Pass. No gate is added or removed, and a handoff is not approval. |
| V.2, V.3 Secrets and provenance | Pass. Redaction is required. The reference is MIT-licensed and no text is copied. |
| VI Simplicity | Pass. One skill and one paragraph. |
| VII.2 Rollback | An ordinary Git revert. Existing handoffs remain readable Markdown. |

## Verification

- Run the focused tests, then the full `python -m unittest` suite, and compare with the pre-change baseline.
- Run the representative scenario in [stories/us-001/quickstart.md](stories/us-001/quickstart.md) against `test-app/`, with one fresh context creating the handoff and another resuming it. Include the planted fake secret and the existing-file check.
- QA and Code Review once the story is coherent.
- A live Copilot session, and the Copilot-to-Claude direction, are left for the owner's pilot unless actually observed. They will be reported as unverified.
