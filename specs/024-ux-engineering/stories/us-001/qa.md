# US-001 QA Record

**Date**: 2026-12-17 | **Verdict**: PASS for the corrected deterministic behaviour; agent behaviour and the rendered walkthrough are covered in [summary.md](summary.md).

## First pass: PARTIAL

Refresh, packaging, profile and failure-case checks passed in disposable projects built from released packages, with these exceptions:

| Finding | Severity | Outcome |
| --- | --- | --- |
| Refresh offered nothing to Copilot installs from v0.1.8 and v0.2.2-v0.2.5 and reported success | Medium | Fixed |
| `test-app/web.py` was ignored by Git although a test needs it | Medium | Fixed |
| A duplicate `tools:` key passed the UX Designer validator | Low | Fixed for `ux-designer`; other roles unchanged |
| Faults in `test-app/web.py`, including cross-site writes and Mark done acting as a toggle | Low to Medium | Not changed: local sample page with in-memory data, flawed on purpose |
| An unowned file at a new path for an uninstalled provider keeps refresh "incomplete" | Low | Not changed: existing rule, file preserved |

## Focused recheck after corrections: PASS

- Validator: `memory` and duplicate keys rejected for both providers; shipped and `model:` profiles accepted; other roles unaffected.
- Refresh from v0.1.8, v0.2.2, v0.2.5, v0.3.0 and v0.4.0: correct files listed, dry run and decline changed nothing, confirmation left the manifest and profile checks passing, no provider was added, customized files were byte-identical.
- An unrecorded Copilot instructions file gives NOT VERIFIED, and its printed next step resolves it.
- `.gitignore` admits only the three intended `test-app/` files.

Setup limits: the Spec Kit precondition was stubbed and answers were injected, and refresh ran from source rather than a built wheel.

## Notes for the release

Manifests still record `specfactory-0.4.0`, while the README says these features come after v0.4.0. The version must be bumped at release, which is outside this feature.
