# Implementation Plan: Specialist Engineers and Adaptive Engineering Skills

**Branch**: `028-specialist-engineering`, created locally from `main` when implementation starts (no push) | **Date**: 2026-12-28 | **Spec**: [spec.md](spec.md)
**Status**: Approved by the owner on 2026-12-28, amended as recorded under Owner Decisions
**Basis**: Prepared by Factory Lead from repository, ECC and provider-documentation inspection. No separate Architect pass was made.

## Summary

Two specialist profiles generated from the existing Engineer profile, eleven short technical skills (seven in US-001, four added in US-003), a selection section in the existing `factory-handoff` skill, and small additions to the existing analytics script. No new service, hook, controller, gate or dependency.

## UX Applicability

**Not applicable.** The outputs are agent instructions and a Markdown report.

## Risk Tier

| Story | Tier | Reason |
| --- | --- | --- |
| US-001 | Medium | Delegation, installation and model preferences. Specialists get exactly Engineer's tools. |
| US-002 | Medium | Recorder and report logic. |
| US-003 | Low to medium | On-demand guidance text, delivered by the mechanism built in US-001. |

## Design Decisions

1. **Specialists are generated, not hand-copied.** `scripts/generate_provider_assets.py` takes the packaged Engineer profile for each provider, replaces the name and description, and appends a short section from `factory-source/shared/roles/<role>.md`. The common rules keep one source, so three Engineers cannot drift apart. The section is held to about 2,000 characters.
2. **Seven skills in US-001 (US-003 adds four), one `SKILL.md` each, at most about 6,000 characters.** The `factory-` prefix marks them as managed and avoids colliding with a project's own skills.

   | Skill | Covers | Used by |
   | --- | --- | --- |
   | `factory-react` | Component boundaries, state placement, effects, data fetching; a short Next.js section | React applications (four) |
   | `factory-web-ui` | Responsive layout, accessibility, forms, loading, empty and error states; no framework assumed | All web applications |
   | `factory-typescript` | Types at boundaries, narrowing, shared types, avoiding unsafe escapes | TypeScript applications |
   | `factory-browser-testing` | Reliable targeted Playwright tests and resource use | Playwright applications |
   | `factory-api` | Contracts, validation, authentication and authorisation, errors, external services; Express notes | Node.js servers |
   | `factory-data` | Schemas, queries, transactions, safe migrations; SQLite and MongoDB notes | Applications with stored data |
   | `factory-python` | Structure, typing, errors, testing | Python applications and tools (three) |

   Performance, dependency and security points sit in the skill where they arise. Test strategy stays in the shared policy, which already defines it.
3. **Native selection.** Each description says when to use and when not to use the skill. Engineer profiles add one instruction: check the project's manifests and affected files, load only matching skills, normally one to three, and prefer the project's own. Lead may name likely skills. The Claude `skills:` profile field is not used, because it loads full skill text into every run.
4. **Selection and contract rules live in `factory-handoff`,** which Lead already uses for assignments. The Lead profiles get a short pointer, and existing Copilot Lead wording is condensed by at least as much as is added (FR-015).
5. **"Engineer" elsewhere means the assigned Engineering role.** One sentence in the shared policy says so, instead of editing every mention.
6. **Model preferences.** An unset specialist resolves to the `engineer` override, then to the preset. Existing preference files stay valid and costs do not change unexpectedly.
7. **ECC.** Ideas only; no text or code is copied, so no licence notice is required. The spec records the source, commit, licence and decisions (constitution V.3). If implementation finds text worth copying, the MIT notice is added with it.

## Stories Needing Both Specialists

One Engineer edits at a time. Lead records the contract in the story's section of `tasks.md`, or in `plan.md` where it is architectural, and normally assigns the provider side of the contract first. The last Engineer integrates and runs story verification once; one QA and one Code Review follow. A needed contract change goes back to Lead.

## Provider Differences (documentation read 2026-12-28)

| Topic | Claude Code | GitHub Copilot |
| --- | --- | --- |
| Skills | Descriptions listed, body loaded on use; descriptions may be dropped when the listing exceeds its budget | VS Code: description, then body, then referenced files. CLI subagent use is not documented |
| Several agents editing at once | Possible, with no protection in a shared checkout | Possible; VS Code warns that a shared folder can conflict |
| Project instructions | `CLAUDE.md` loads; the pages read did not confirm `.claude/rules` for subagents | Requires `include-custom-instructions`, which the profiles set |

Neither provider enforces one Engineer at a time. It is an instruction to Lead.

## Changes by Story

### US-001: Specialists and skills

- `factory-source/shared/roles/`, seven skill sources, the generator, generated assets for both providers and this repository's own copies.
- `factory-handoff`: engineer selection, and the assignment contents in FR-014. Lead profiles, shared policy sentence and Engineer skill instruction.
- Registration: `bundle.py`, `pyproject.toml`, readiness check and profile validator (new files optional for older installs), `specialist_models.py`, and role recognition in `factory_events.py` so specialist time is counted from the start.
- Tests: generated profiles keep every Engineer rule and exactly Engineer's tools; skill size, descriptions and provider parity; preference inheritance; fresh install, refresh from v0.8.0, customised and declined files; Copilot Lead size no greater than 36,847.
- README: the team, how selection works, and how to override it.

### US-002: Analytics

- `factory_events.py`: Engineering totals across the three roles, cumulative, elapsed and overlapping Engineering time, an `integration` dispatch purpose, and an optional `--found-by <role>` on `cycle`. The multi-story summary gains matching measures.
- `factory-retro` and Lead recording instructions updated to match.
- Fixtures with exact expected values, plus the existing and old-format fixtures.
- Feature-completion verification ran here, as the final story at that time.

### US-003: Database and operations skills (added at the owner's request)

- Four skills: `factory-postgres`, `factory-orm`, `factory-caching` (with Redis and rate limits) and `factory-background-jobs`. Separate skills, not longer ones, so an Engineer loads only what the task needs. Same size limits.
- MySQL and MariaDB notes in `factory-data`; logging and monitoring in `factory-api`.
- Engineer profiles list the new skills and normally load one to four instead of one to three, since a database task may need the general, engine and ORM skills.
- Registration, tests and README as in US-001. The skill listing grows by about 1,100 characters.
- Now the final story, so it carries feature-completion verification.

## Verification

- **Baseline:** the full suite once before any change, with counts recorded.
- **Speed without skipping:** the full suite is run as independent groups of test modules side by side, limited to a few processes. The relocation test, known to be sensitive to load, runs alone. Every test still runs.
- **Each story:** focused modules while working; story verification once when coherent; QA and Code Review in parallel on the finished story. The full suite runs for US-001, because it changes assets many modules assert on, and at feature completion (US-002, and again in US-003 after the owner's addition).
- **Representative cases:** the cases in section 14 of the brief are checked against the delivered text and by tests, and installation is exercised in disposable repositories. No live agent run is made, by owner decision.
- **Reporting:** live behaviour in both providers is reported as unverified.

## Constitution Check

- **I, II:** existing Spec Kit artifacts and approval gates; no parallel tracker.
- **III.2, III.3:** smallest team by default; skills are curated and loaded only when needed.
- **IV:** tiers above; no check removed or weakened.
- **V:** same tools as Engineer; provenance recorded; nothing external executed.
- **VI:** no worktrees or infrastructure; existing mechanisms reused.
- **VII:** ordinary Git revert undoes the change. No constitution is amended.

## Risks

- **Specialists may not reduce rework.** SC-006 measures it. If they do not help, Lead can default to the general Engineer without removing anything else.
- **Skills go stale.** They cover durable decisions, avoid version-specific detail, and defer to the project's installed versions and conventions.
- **More listed skills use context.** Eleven descriptions add roughly 3,000 characters to each session's skill listing; bodies load only on use.
- **The Copilot Lead profile may already be cut short in some runtimes (E6).** It is not tested here and remains separate work.

## Owner Decisions (2026-12-28)

- **D1:** reducing the Copilot Lead profile is separate work; this feature does not grow it.
- **D2:** parallel implementation is removed. The remaining stories are Medium risk.
- **D3:** no paid live runs. Problems found after release are corrected then.
