# Research: Requirements Discovery

## Upstream interviewing behavior

**Decision**: Adapt the dependency-aware decision tree and rounds, recommendations and shared-understanding confirmation from Matt Pocock's skills.

**Evidence**: The upstream `grill-me` skill delegates to `grilling`; `grilling` asks questions whose prerequisites are settled, recommends answers, and waits for the owner's answers before proceeding. Examined at revision `fe3b143d813e0d9f0b22531e4e4c5f239745d643` in [mattpocock/skills](https://github.com/mattpocock/skills), under `skills/productivity/grill-me/` and `skills/productivity/grilling/`. Its root license is MIT, copyright 2026 Matt Pocock.

**Rationale**: Reuse the useful interviewing approach while adapting its whole-frontier, exhaustive style to the owner's requested short rounds and material decisions only.

**Alternatives considered**: Bundle the complete collection (unnecessary); conduct an exhaustive interview or create a separate specialist (contrary to the lightweight scope).

## Provenance and distribution

**Decision**: Include the full upstream MIT notice and source revision in the distributed skill, alongside a concise explanation of adaptations.

**Rationale**: The notice travels with the relevant installed material and avoids a separate managed asset. Update the existing explicit asset and archive inventories rather than adding a second distribution path.

**Alternatives considered**: Attribution only in the source checkout would not reliably accompany distributed copies; a separate managed license file would require another installed asset without a demonstrated benefit.

## Workflow and scope

**Decision**: Use conversational confirmation and existing Spec Kit artifacts and handoffs, with explicit classifications and exclusions.

**Rationale**: This supports continuity across specification, planning and implementation without introducing a competing tracker or controller. The guidance is not deterministic enforcement.

**Alternatives considered**: New scope schemas, approval controllers or per-agent routing would introduce infrastructure and approval complexity excluded by the owner.

## Testing

**Decision**: Combine automated checks for guidance and distribution with scenario-based inspection of actual outputs, and identify whether a native Copilot session was available.

**Rationale**: Existing distribution tests build and exercise installed assets in disposable environments with simulated prerequisites; these tests cannot establish actual live interview behavior.

**Alternatives considered**: Keyword-only checks or invented transcripts as sole evidence would not demonstrate the requested user experience.
