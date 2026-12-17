# Implementation Plan: UX Engineering and Usability Assurance

**Spec**: [spec.md](spec.md) | **Date**: 2026-12-17 | **Status**: Approved by the owner on 2026-12-17

## Summary

Add one specialist (`ux-designer`), four instruction-only skills, one paragraph in the shared policy, and short additions to the Lead, Engineer and QA profiles. Extend refresh to offer new files. Add a small web page to `test-app/` so the walkthrough can be exercised. Deliver in three stories.

## Risk Tier

**High** under IV.2 and VII.3: the feature adds a blocking verification rule and gives an agent browser access. The owner authorized both on 2026-12-17. Verification therefore includes failure cases, regression tests, and independent QA and Code Review.

## Decisions

- **Dedicated specialist.** Architect is technical, QA checks prescribed criteria, and Code Reviewer is restricted to three read-only tools, so none fits.
- **One role for design and review.** Independence comes from a fresh context that attempts the tasks before reading the design.
- **Single home for shared content.** Principles live in the specialist profile. Severity levels and the walkthrough method live in `factory-ux-review`, and the audit refers to them.
- **Who starts the app.** The specialist has no shell. Lead or QA starts it and supplies the address, role and test account.
- **Who writes the design.** The specialist returns it and Lead records it in `plan.md`, as with Architect.
- **Guidelines location.** `.specify/memory/ux-guidelines.md` sits beside the constitution and is outside the Factory's managed files. Its template is built into the skill, so Spec Kit's template set is unchanged.
- **Dependent templates.** The upstream constitution skill updates only its own file because dependants read it at runtime. The guidelines skill does the same.
- **Browser.** Microsoft Playwright MCP, optional. The README gives a pinned, isolated, headless example and says that its origin filter is not a security boundary.
- **Tool names.** Both providers list the 17 safe browser tools individually, so an unknown or later tool is not granted. Corrected during implementation: the whole-server form with `disallowedTools` let an unknown tool through in a Claude Code 2.1.350 check against an inert stand-in server, while individual names were granted exactly. The agent also starts when the server is absent.

## External Skills Reviewed (2026-12-17)

None is adopted and no text is copied. Last-commit dates were not visible, so maintenance is unconfirmed.

| Skill | Licence | Reason not adopted |
| --- | --- | --- |
| UI/UX Pro Max | MIT | Mostly visual catalogues; needs Python scripts |
| Impeccable | Apache-2.0 | Adds edit hooks, a downloaded engine and default-on telemetry |
| Anthropic Frontend Design | Apache-2.0 | Visual distinctiveness, not usability |
| Design Review | MIT | Closest fit, but relies on scores and caps findings at six |
| Design Audit | None found | Unknown licence blocks reuse (V.3) |

## Changes by Story

**US-001**
1. `ux-designer` profiles for both providers, root and packaged.
2. `factory-ux-design` and `factory-ux-review` skills in `factory-source/shared/skills/`, generated for both providers.
3. Lead, Engineer and QA profile additions, and the shared policy paragraph.
4. Registration: asset generator, `bundle.py`, `pyproject.toml`, readiness check, profile validator (including a forbidden-tool check for `ux-designer`) and model roles. New files are optional for older manifests.
5. Refresh offers new files for installed providers.
6. `test-app/web.py`: a Python standard-library page bound to localhost, with in-memory data.
7. Tests and README.

**US-002**: `factory-ux-guidelines` skill, its registration, preservation tests and README.

**US-003**: `factory-ux-audit` skill, its registration, tests and README.

Root and packaged profiles already differ for some roles. Each copy receives the same addition, and existing differences are preserved.

## Constitution Check

| Principle | Result |
| --- | --- |
| I.3 No parallel tracker | Pass. Design lives in `plan.md`; guidelines hold conventions, not requirements or tasks. |
| II Approvals | Pass. Only the approved usability gate is added, with an owner waiver. |
| III.2 Smallest set of specialists | Pass. UX involvement is conditional. |
| V.1, V.3 Least privilege and provenance | Pass. No edit or shell tools, optional browser, nothing third-party shipped. |
| VI Simplicity | Pass. Existing distribution and delegation are reused. |
| VII Rollback | Ordinary Git revert. Approved guidelines stay readable Markdown. |

## Verification

- Focused tests during development, then the full suite compared with the pre-change baseline.
- Failure cases: forbidden tools in the profile, missing specialist, missing browser, declined refresh, customized files, an unrecorded file already at a new path, older manifests.
- A live Claude Code walkthrough of `test-app/web.py`, with the reviewer told nothing about the planted flaws. If browser tools are unavailable in the session, this is reported as unverified.
- QA and Code Review once each story is coherent.
