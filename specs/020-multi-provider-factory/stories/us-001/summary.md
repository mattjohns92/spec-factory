# US-001 Checkpoint Summary

**Status:** Ready for owner decision for the scoped packaged implementation. **Unqualified acceptance of the complete worktree is blocked** pending owner disposition of KI-003. This story has not been accepted, and US-002 has not started.

## Approved behavior

US-001 installs Copilot-only, Claude-only, or Both Factory asset groups in standard application Git repositories, defaults to Copilot, preserves existing assets/customizations, and does not silently switch or co-install Spec Kit integrations. Live provider workflow verification remains US-002; owner-operated provider changes between accepted features are US-003.

## Delivered changes

- Added provider selection to `specfactory init`, additive provider inventory/manifest behavior, readiness reporting, and packaging allowlists.
- Added canonical shared Factory policy and skills plus a generator for provider-native Copilot and Claude shared assets.
- Added packaged Claude Code specialist profiles and refactored packaged Copilot profiles into thin adapters that inherit shared instructions.
- Preserved correction-authority and serious-risk report/pause/escalation safeguards in canonical policy and both generated provider instruction assets.
- Extended profile validation, installation/package tests, distribution checks, and provider-mode documentation.
- Updated package/distribution/profile test sources to use the approved packaged asset tree instead of unapproved root Claude copies.

**Approximate size:** 30 tracked files changed, with 1,368 insertions and 383 deletions, plus untracked canonical sources, generator, packaged assets, and Feature 020 artifacts. Generated assets are included in those added paths.

## Actual changed paths

Tracked paths:

- `.github/agents/architect.agent.md`, `.github/agents/code-reviewer.agent.md`, `.github/agents/engineer.agent.md`, `.github/agents/factory-lead.agent.md`, `.github/agents/qa-engineer.agent.md` — root changes remain outside the approved packaged paths; see KI-003.
- `README.md`, `docs/known-issues.md`, `pyproject.toml`
- `scripts/check_factory_readiness.py`, `scripts/install_factory.py`, `scripts/validate_specialist_profiles.py`
- `src/specfactory/assets/.github/agents/architect.agent.md`, `code-reviewer.agent.md`, `engineer.agent.md`, `factory-lead.agent.md`, `qa-engineer.agent.md`
- `src/specfactory/assets/scripts/check_factory_readiness.py`, `install_factory.py`, `validate_specialist_profiles.py`
- `src/specfactory/bundle.py`, `src/specfactory/cli.py`
- `tests/integration/test_install_workflow.py`, `tests/integration/test_public_distribution.py`
- `tests/unit/test_agent_profiles.py`, `test_factory_retro_skill.py`, `test_installer.py`, `test_public_cli.py`, `test_public_package.py`, `test_readiness_check.py`, `test_story_delivery_profiles.py`

New Feature 020 implementation and evidence paths:

- `factory-source/shared/factory-policy.md`
- `factory-source/shared/skills/factory-handoff/SKILL.md`, `factory-source/shared/skills/factory-retro/SKILL.md`, `factory-source/shared/skills/requirements-discovery/SKILL.md`
- `scripts/generate_provider_assets.py`
- `src/specfactory/assets/.claude/agents/architect.md`, `code-reviewer.md`, `engineer.md`, `factory-lead.md`, `qa-engineer.md`
- `src/specfactory/assets/.claude/rules/software-factory.md`
- `src/specfactory/assets/.claude/skills/factory-handoff/SKILL.md`, `factory-retro/SKILL.md`, `requirements-discovery/SKILL.md`
- `src/specfactory/assets/.github/instructions/software-factory.instructions.md`
- `tests/unit/test_provider_asset_generation.py`
- `specs/020-multi-provider-factory/` feature artifacts, including this checkpoint, [QA evidence](./qa.md), and [review](./review.md)

Preserved but not treated as approved Feature 020 deliverables:

- Root `.claude/` and `.github/instructions/` assets: origin/approval unresolved; see KI-003.
- `.specify/integrations/claude.manifest.json`: untracked and origin/effects unresolved; see KI-004. It was not modified or removed.

## Verification

- `python scripts/generate_provider_assets.py` — exit 0.
- `python -m unittest tests.unit.test_story_delivery_profiles tests.unit.test_agent_profiles` — 91 passed.
- Exact T019 command — 341 passed, 6 skipped; the suite printed a missing-directory diagnostic for a negative test fixture but completed successfully.
- `python -m unittest tests.integration.test_public_distribution tests.unit.test_provider_asset_generation tests.unit.test_public_package tests.unit.test_agent_profiles` — 123 passed.
- `python scripts/validate_specialist_profiles.py --root src/specfactory/assets` — exit 0.
- `python src/specfactory/assets/scripts/validate_specialist_profiles.py` — exit 0.
- `git diff --check` — exit 0.
- QA manually verified default Copilot, Claude-only, Both, additive preservation, conflict/no-write, and active-integration mismatch/no-write scenarios in disposable Git repositories. The initial Copilot install helper did not capture its exit code; subsequent manifest/inventory state was verified. One initial conflict setup lacked its parent directory; a fresh correctly staged conflict scenario passed.
- No live Copilot/Claude session, runtime compatibility check, network action, dependency installation, model call, or Spec Kit integration switch was performed. Prior QA's main-repository initialization incident and its limitations are documented in the QA artifact.

## QA and review

- QA verdict: **PASS for the tested US-001 installation and packaged-asset criteria**, with the limitations recorded in [qa.md](./qa.md). Manual installation evidence predates the final policy/test-only corrections and remains applicable because installer/readiness behavior did not change.
- Code Review verdict: **Qualified PASS** for the scoped package implementation. The actual diff was reviewed; no remaining technical blocker was identified for the scoped package. The reviewer did not run commands.
- KI-003 requires owner disposition before accepting the whole diff as-is. KI-004 is a separate repository-state concern; preserve the manifest pending owner direction.
- No live-provider compatibility claim is made. That verification belongs to US-002.

## Owner checkpoint

The scoped packaged US-001 implementation is ready for owner decision. Please decide whether the root `.github/agents/` changes are separately approved or excluded from this story before accepting the complete diff. Do not treat the root `.claude/`/`.github/instructions/` assets or the untracked Claude manifest as approved deliverables. Stop here pending explicit owner acceptance; do not advance to US-002.
