# Conceptual Data Model: Requirements Discovery

This is a conversational and artifact-level contract, not a new persistent schema.

## Scope item

- **Description**: The feature, recommendation, constraint, safeguard or decision being considered.
- **Classification**: Requested; explicitly approved recommendation; necessary safeguard; deferred; excluded; or unresolved material decision.
- **Owner decision**: Acceptance, rejection, modification, or not yet resolved, where relevant.
- **Rule**: An optional recommendation is not approved unless the owner explicitly accepts it. A declined item stays excluded unless the owner changes that decision.
- **Rule**: Safeguards are explained and proportionate; a disputed essential safeguard remains visible for owner decision.

## Confirmed scope

- **Contents**: Problem, intended outcome, core features, approved recommendations, important constraints and safeguards, explicit exclusions, deferred features, and unresolved decisions.
- **Transition**: Draft summary → owner confirmation → input to specification and subsequent handoffs. A material unresolved decision stays visible and must not be silently resolved.
- **Authority**: Confirmation permits the normal specification process; it does not approve the specification, plan or implementation.
- **Persistence**: Record decisions in existing Spec Kit artifacts and handoffs as appropriate; no new tracking file or runtime enforcement mechanism.
