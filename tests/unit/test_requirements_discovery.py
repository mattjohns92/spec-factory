"""Structural checks only: these do not exercise a live Copilot interview."""

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "factory-source/shared/skills/requirements-discovery/SKILL.md"
LEAD = ROOT / ".github/agents/factory-lead.agent.md"
HANDOFF = ROOT / "factory-source/shared/skills/factory-handoff/SKILL.md"
SHARED_HANDOFFS = (
    HANDOFF,
    ROOT / "src/specfactory/assets/.github/skills/factory-handoff/SKILL.md",
    ROOT / "src/specfactory/assets/.claude/skills/factory-handoff/SKILL.md",
)
SHARED_POLICY = ROOT / "factory-source/shared/factory-policy.md"
SHARED_POLICIES = (
    SHARED_POLICY,
    ROOT / "src/specfactory/assets/.github/instructions/software-factory.instructions.md",
    ROOT / "src/specfactory/assets/.claude/rules/software-factory.md",
)
MIT_NOTICE = """MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE."""


class DiscoveryGuidanceTests(unittest.TestCase):
    def test_native_skill_and_dependency_aware_interview(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: requirements-discovery\n"))
        for phrase in (
            "2–4", "prerequisites", "project evidence", "problem", "intended outcome",
            "users", "options", "recommendation", "trade-offs", "accept, reject or modify",
            "material decisions", "provider constraints", "confirmation before specification",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_scope_categories_and_declined_ideas(self):
        text = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "Problem", "Intended outcome", "Core features", "Approved recommendations",
            "Constraints and safeguards", "Explicit exclusions", "Deferred features",
            "Unresolved decisions", "explicitly accepts", "declined",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        for path in SHARED_HANDOFFS:
            guidance = path.read_text(encoding="utf-8")
            self.assertIn("exclusions", guidance)
            self.assertIn("optional", guidance)
            self.assertIn("owner", guidance)

    def test_decision_provenance_and_session_restrictions(self):
        skill = SKILL.read_text(encoding="utf-8")
        for phrase in (
            "explicit acceptance of each optional recommendation",
            "a proposal, silence or a factual answer is not acceptance",
            "general scope confirmation as acceptance of an unaccepted proposal",
            "safeguards as safeguards, not approved recommendations",
            "do not relabel optional proposals as safeguards",
            "each item's decision provenance in the summary, normal Spec Kit artifacts and Architect/Engineer handoffs",
            "restrictions on the current testing or agent session from product requirements and features",
            "Do not invent implementation or deferred features from execution restrictions",
            "actual source requirements and leave source feasibility unresolved",
        ):
            with self.subTest(path=SKILL, phrase=phrase):
                self.assertIn(phrase, skill)
        for path in SHARED_HANDOFFS:
            guidance = path.read_text(encoding="utf-8")
            for phrase in (
                "decision provenance", "each optional recommendation requires explicit owner acceptance",
                "proposals, silence and factual answers are not acceptance",
                "essential, proportionate safeguards", "not approved recommendations",
                "current session execution restrictions from product scope",
                "implementation or deferred features", "actual source requirements and unresolved feasibility",
            ):
                with self.subTest(path=path, phrase=phrase):
                    self.assertIn(phrase, guidance.lower())

    def test_shared_policy_safeguards_are_present_in_provider_rules(self):
        for path in SHARED_POLICIES:
            policy = " ".join(path.read_text(encoding="utf-8").split())
            for phrase in (
                "Factory Lead may assign routine, in-scope corrections required by approved criteria or directly "
                "blocking implementation or meaningful verification without additional owner approval.",
                "Engineers may implement only those authorized, bounded corrections and must refer material, "
                "out-of-scope, or unassigned work to Factory Lead.",
                "Consequential, materially ambiguous, or out-of-scope changes still require explicit owner approval.",
                "Report serious privacy, safety, financial-integrity, data-loss, security, or comparable risks "
                "prominently.",
            ):
                with self.subTest(path=path, phrase=phrase):
                    self.assertIn(phrase, policy)

    def test_guidance_matches_bundled_copies(self):
        for source, paths in (
            (
                SKILL,
                (
                    ROOT / "src/specfactory/assets/.github/skills/requirements-discovery/SKILL.md",
                    ROOT / "src/specfactory/assets/.claude/skills/requirements-discovery/SKILL.md",
                ),
            ),
            (
                HANDOFF,
                (
                    ROOT / "src/specfactory/assets/.github/skills/factory-handoff/SKILL.md",
                    ROOT / "src/specfactory/assets/.claude/skills/factory-handoff/SKILL.md",
                ),
            ),
        ):
            for path in paths:
                with self.subTest(path=path):
                    self.assertEqual(source.read_bytes(), path.read_bytes())
        lead = (ROOT / "src/specfactory/assets" / LEAD.relative_to(ROOT)).read_text(encoding="utf-8")
        self.assertIn("Follow the shared Factory policy inherited through project instructions.", lead)

    def test_measurable_outcomes_do_not_invent_targets(self):
        # A CSV spec must not turn an unapproved row count and time into a criterion.
        for path in (SKILL, *SHARED_HANDOFFS):
            guidance = path.read_text(encoding="utf-8")
            for phrase in (
                "derive measurable functional outcomes from confirmed scope",
                "Preserve owner-supplied or explicitly accepted metrics and proportionate safeguards",
                "Do not present unapproved quantitative performance, capacity, workload or other targets as confirmed requirements",
                "generic measurable-outcomes guidance, even as revisable assumptions",
                "Keep material unsupported thresholds explicitly unresolved or recommend them for owner decision",
                "retain latitude for ordinary implementation details",
            ):
                with self.subTest(path=path, phrase=phrase):
                    self.assertIn(phrase, guidance)

    def test_exclusions_and_owner_intended_deferrals_are_distinct(self):
        for path in (SKILL, *SHARED_HANDOFFS):
            guidance = path.read_text(encoding="utf-8")
            for phrase in (
                "Classify excluded or declined ideas as excluded, not also deferred.",
                "Mark an idea deferred only when the owner intentionally leaves it for later",
                "do not present a decline as accepted future work or propose it again unless the owner reopens it.",
                "Do not treat unrelated implementation details as owner decisions.",
            ):
                with self.subTest(path=path, phrase=phrase):
                    self.assertIn(phrase, guidance)

    def test_proportionate_work_and_distinct_approval_gates(self):
        skill = SKILL.read_text(encoding="utf-8")
        lead = LEAD.read_text(encoding="utf-8")
        self.assertIn("small", skill)
        self.assertIn("credentials", skill)
        self.assertIn("unrelated authentication", skill)
        self.assertIn("ordinary implementation details", skill)
        self.assertIn("load `requirements-discovery`", lead)
        self.assertIn("before specification generation", lead)
        self.assertIn("not specification, plan or implementation approval", lead)
        self.assertIn("obtain the owner's approval", lead)
        self.assertIn("obtain its approval before implementation", lead)

    def test_short_clarification_is_not_discovery(self):
        skill = SKILL.read_text(encoding="utf-8")
        lead = LEAD.read_text(encoding="utf-8")
        for guidance in (skill, lead):
            self.assertIn(
                "Assess smallness before ambiguity: a localized small change with one or a few bounded decisions needs only brief clarification, not full discovery or discovery scope confirmation",
                guidance,
            )
            self.assertIn(
                "an undecided choice of which vehicle-delete entry points need a confirmation dialog does not by itself warrant discovery",
                guidance,
            )
            self.assertIn("substantial request or genuinely multi-dimensional ambiguity", guidance)
            self.assertIn("A short clarification for a clear small change is not full discovery", guidance)
            self.assertIn(
                "do not invoke full discovery or require discovery scope confirmation solely because that clarification was needed",
                guidance.lower(),
            )
        self.assertIn("Do not automatically invoke for a localized small change with only a few bounded decisions", skill.split("---")[1])
        self.assertIn("Do not load `requirements-discovery` for that reason alone, even on the first turn", lead)
        self.assertIn("If the owner explicitly invokes the skill, honor that request", lead)
        self.assertIn("If the owner explicitly invokes this skill or actual discovery is otherwise appropriate", skill)
        self.assertIn("Ask for explicit owner confirmation before generating a specification", skill)
        self.assertIn("After discovery, obtain explicit owner confirmation of the eight-category scope summary", lead)

    def test_owner_decision_and_lightweight_continuation(self):
        for path in (SKILL, *SHARED_HANDOFFS):
            guidance = path.read_text(encoding="utf-8")
            for phrase in (
                "Never treat silence as owner acceptance or execute work dependent on an unanswered material decision; wait for the owner's answer.",
                "For a small bounded change needing only ordinary clarification, honor the answer and continue the appropriate normal workflow",
                "without a separate scope confirmation or creating a specification and plan solely because clarification was needed.",
            ):
                with self.subTest(path=path, phrase=phrase):
                    self.assertIn(phrase, guidance)
        for path in SHARED_HANDOFFS:
            with self.subTest(path=path):
                handoff = path.read_text(encoding="utf-8")
                self.assertIn("The owner approves the feature specification and plan before implementation", handoff)

    def test_pinned_provenance_and_complete_notice(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn(MIT_NOTICE, text)
        for phrase in (
            "mattpocock/skills", "fe3b143d813e0d9f0b22531e4e4c5f239745d643",
            "skills/productivity/grill-me/", "skills/productivity/grilling/",
            "Copyright (c) 2026 Matt Pocock", "Permission is hereby granted, free of charge",
            "The above copyright notice and this permission notice",
            'THE SOFTWARE IS PROVIDED "AS IS"', "OUT OF OR IN CONNECTION WITH THE SOFTWARE",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
