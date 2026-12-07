# Research: Factory Retrospective Skill

## Decision 1: Use the existing native skill mechanism

**Decision**: Implement one user-invoked skill at `.github/skills/factory-retro/SKILL.md` and distribute it through existing Software Factory asset, readiness, installer, and package allowlists.

**Rationale**: Existing `factory-handoff` and `requirements-discovery` skills use this layout. The Python asset bundle and explicit wheel/sdist lists already provide the supported installation path. Reusing these paths avoids a separate installer or infrastructure.

**Alternatives considered**:

- Add a permanent retrospective agent: excluded by the owner and unnecessary for a user-invoked task.
- Add a CLI, runtime service, or cross-repository API: excluded and not needed to create a portable Markdown handoff.
- Rely on copying the skill manually: rejected because the requested outcome is availability through the supported installation mechanism.

**Evidence**: `.github/skills/requirements-discovery/SKILL.md`, `src/specfactory/assets/.github/skills/requirements-discovery/SKILL.md`, `src/specfactory/bundle.py`, `pyproject.toml`, and existing installer/readiness/package tests.

## Decision 2: Limit review to evidence the invocation can actually access

**Decision**: Review the current conversation and project artifacts available to the skill. Identify the material actually inspected and clearly disclose unavailable earlier session history, agent activity, telemetry, token use, duration, or cost. Do not infer access to hidden logs.

**Rationale**: No repository-defined session-history, specialist-agent log, or telemetry interface was found. Runtime access may vary by environment, so evidence limitations are part of the report contract.

**Alternatives considered**:

- Add session logging, monitoring, or a telemetry service: excluded by the owner and not justified by the existing capabilities.
- Assume the runtime can retrieve earlier sessions or agent logs: rejected as unsupported.
- Return no report when session evidence is incomplete: rejected; the owner requested an explanation of what is unavailable, without invented findings.

**Evidence**: The existing native skill files and asset code contain no repository-owned session-log interface. The Architect's bounded repository inspection likewise found no such capability.

## Decision 3: Make each finding portable and evidence-backed

**Decision**: Embed the behavior and relevant evidence/context in each finding, along with provenance, impact, clearly labeled hypotheses, recommended investigation or possible improvement, priority, confidence, and verification. Treat source references as supplementary only. Omit or narrow findings that cannot be supported safely.

**Rationale**: The report is handed to a Lead in a different repository without session access. A link or path alone cannot provide adequate evidence to that recipient.

**Alternatives considered**:

- Emit only links to session messages and source files: rejected because those may be inaccessible to the recipient.
- Copy entire transcripts or logs: rejected because it is unnecessary, may expose sensitive content, and conflicts with a concise portable handoff.
- Treat suspected causes as facts: rejected because it obscures the difference between observation and inference.

## Decision 4: Create a new report without overwriting

**Feature-folder filename**: Use `retrospective.md`, then numbered non-conflicting variants when occupied. Dated names apply to reports under `docs/retrospectives/`.

**Decision**: Place a report for one clearly identified feature in that feature's existing folder as `retrospective.md`, using a numbered non-conflicting variant when occupied. Place a multi-feature, unclear-scope, or unassociated report under `docs/retrospectives/` with a dated Markdown name and a non-conflicting suffix as necessary. Create the destination directory only when needed for the report, and require a create-only operation. If safe creation is unavailable, do not overwrite and report that the file could not be created.

**Rationale**: Report creation is the only allowed repository change; overwriting another report would violate that boundary.

**Alternatives considered**:

- Always reuse one fixed path: rejected because later invocations could destroy prior reports.
- Choose a free path through an existence check and then use an overwrite-capable operation: rejected because it does not itself protect existing content.

## Decision 5: Adapt upstream concepts without copying skill text

**Decision**: Use suitable concepts from Matt Pocock's Retro skill: manual invocation, defaulting to the current session, checking existing guardrails before recommending new ones, and examining navigation, tool economy, and information access. Adapt them to the multi-agent Factory and the approved evidence/report requirements; do not copy or redistribute upstream text.

**Rationale**: This preserves relevant ideas while keeping the implementation scoped to the owner's architecture and portability requirements.

**Source and provenance**:

- Repository: `mattpocock/skills`
- File: `skills/engineering/retro/SKILL.md`
- Reviewed revision: `b6bfc4e8dc8520259ea3f8a396e37a36bc85deb6`
- Repository license: MIT
- Intended use: design inspiration only; no upstream skill content or dependency is included in the product.

## Decision 6: No separate external contract

**Decision**: Do not create a machine-readable API or schema contract. Define the manual invocation and human-readable Markdown requirements in the skill and validate them using the approved specification and quickstart.

**Rationale**: The skill has no programmatic external interface; its portable report is intended for a person to read and hand off.

**Alternatives considered**:

- Define a structured report API/schema: rejected as unnecessary complexity and outside the requested feature.
