# Verification Guide: Requirements Discovery

## Prerequisites

Use the approved spec and plan, a supported local Spec Kit/Copilot environment when available, Python 3.11+, Git, and the project's existing test and offline build prerequisites. Do not publish, access credentials, install new dependencies or invoke a costly external service without the necessary authorization. Use disposable projects for installation tests.

## Automated and distribution checks

Run the relevant focused unit and integration modules after updating their fixtures and adding feature-specific assertions:

```powershell
python -m unittest tests.unit.test_requirements_discovery tests.unit.test_agent_profiles tests.unit.test_installer tests.unit.test_readiness_check tests.unit.test_public_package tests.integration.test_install_workflow tests.integration.test_public_distribution
```

Include any new scenario test module in the command. The distribution module uses `uv`, pinned locally available build dependencies and simulated prerequisites; it builds wheel and sdist offline and installs the wheel into disposable environments. Verify exact archive membership, source/bundle parity, the full MIT notice in distributed and installed skill files, skill manifest fingerprints, dry-run, collision preservation and fresh single-project and workspace installation. Report missing prerequisites, failures and skips rather than claiming success.

## Behavioral acceptance scenarios

Where a real supported Copilot session is available and authorized, exercise the installed skill and retain non-sensitive evidence of the actual interaction. Otherwise inspect scenario-based simulated outputs and guidance as limited evidence, and explicitly mark native behavior unverified.

1. **Vague feature**: Ask for an application researching sports betting opportunities. Check that the interview covers purpose and outcome, users, research approach and provider constraints; presents meaningful options and recommendations in manageable rounds; and does not create a large specification before scope confirmation.
2. **Small change**: Ask for a confirmation dialog before deleting a vehicle. Check for no extensive interview and at most a short clarification if needed, without an invented approval gate.
3. **Declined recommendation**: Have the skill suggest historical report tracking, then decline it. Confirm scope and inspect the resulting specification and Architect/Engineer handoffs: tracking is explicitly excluded, not a required feature. Check that measurable outcomes do not introduce unapproved performance or capacity targets.
4. **Credentials**: Request an application using external API credentials. Verify explained, proportionate credential handling, with no unrequested authentication system or enterprise infrastructure.

For discovery, inspect the scope summary for all eight categories and confirm that owner confirmation precedes specification generation. Check that specification and plan approvals still precede implementation, while ordinary details do not trigger repeated approvals. Test explicit invocation and automatic discovery in an actual supported runtime if available; file presence alone does not demonstrate either.

## Completion

QA checks the actual final change and approved requirements. Code Reviewer independently reviews the actual final change, and changes made after review receive focused re-review. Record exact checks and outcomes, missing runtime or test evidence, and any remaining risk before requesting owner acceptance.
