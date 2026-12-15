"""Structural checks for the factory-session-handoff skill and its Factory Lead guidance."""

import re
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PACKAGED = ROOT / "src/specfactory/assets"
SKILL = "skills/factory-session-handoff/SKILL.md"
CANONICAL = ROOT / "factory-source/shared" / SKILL
sys.path.insert(0, str(ROOT / "scripts"))

import check_factory_readiness as readiness  # noqa: E402


def words(path):
    return " ".join(path.read_text(encoding="utf-8").split())


class SessionHandoffSkillTests(unittest.TestCase):
    def assert_phrases(self, text, phrases):
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_frontmatter_allows_agent_use_only_for_requests_and_execution_boundaries(self):
        frontmatter = CANONICAL.read_text(encoding="utf-8").split("---\n")[1]
        self.assertEqual(re.findall(r"(?m)^([\w-]+):", frontmatter), ["name", "description"])
        self.assert_phrases(frontmatter, (
            "name: factory-session-handoff\n",
            "owner asks for a session handoff",
            "genuine execution boundary",
            "Do not use for routine specialist delegation",
        ))

    def test_destination_and_filename_rules_protect_earlier_handoffs(self):
        self.assert_phrases(words(CANONICAL), (
            "do not ask follow-up questions",
            "otherwise the one in `.specify/feature.json`",
            "If they conflict, follow the conversation and say so",
            "`specs/<feature>/handoffs/`",
            "save to `.factory/handoffs/` and state why",
            "`YYYY-MM-DD-HHMM-<provider>.md`",
            "from the system clock",
            "`copilot`, `claude`, or otherwise `unknown`",
            "append `-2`",
            "Never overwrite, edit, or delete an earlier handoff",
        ))

    def test_only_explicit_visible_approvals_are_recorded(self):
        self.assert_phrases(words(CANONICAL), (
            "explicitly approved a specification, plan, or story in this visible conversation",
            "existing status text",
            "Never infer approval from silence",
            "Record only an unconditional approval that still applies to the artifact as it now stands",
            "approval given together with a requested change, later withdrawn, or followed by a "
            "material change to the artifact does not count",
            "needing one owner confirmation",
            "This is the only permitted edit besides the new handoff file",
        ))

    def test_document_has_the_approved_structure_and_resume_note(self):
        text = CANONICAL.read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"(?m)^(# Session Handoff: .*|## [A-Z].*)$", text), [
            "# Session Handoff: <project> - <feature or topic>",
            "## Summary",
            "## Session context",
            "## Decisions",
            "## Progress",
            "## Open questions",
            "## Continuation",
        ])
        self.assert_phrases(text, (
            "> To resume: read this",
            "the artifacts and files win. This document grants no approval.",
        ))

    def test_content_rules_cover_honesty_redaction_and_continuation(self):
        self.assert_phrases(words(CANONICAL), (
            "neither the conversation nor the repository",
            "assumption, recommendation, or unknown",
            "Do not invent history",
            "compacted or only partly visible",
            "Leave out credentials, secrets, personal data, and raw transcripts",
            "uncommitted and untracked files",
            "each affected repository",
            "A handoff is not a stopping point",
        ))

    def test_every_provider_copy_matches_the_canonical_skill(self):
        for root in (ROOT, PACKAGED):
            for provider in (".github", ".claude"):
                path = root / provider / SKILL
                with self.subTest(path=path):
                    self.assertEqual(path.read_bytes(), CANONICAL.read_bytes())

    def test_lead_resume_paragraph_is_identical_in_all_four_profiles(self):
        paragraphs = set()
        for root in (ROOT, PACKAGED):
            for profile in (".github/agents/factory-lead.agent.md", ".claude/agents/factory-lead.md"):
                with self.subTest(profile=root / profile):
                    blocks = [
                        " ".join(block.split())
                        for block in (root / profile).read_text(encoding="utf-8").split("\n\n")
                    ]
                    index = next(
                        i for i, block in enumerate(blocks)
                        if block.startswith("When the owner asks to continue or resume earlier work")
                    )
                    self.assertTrue(blocks[index - 1].startswith("Refine the active story"))
                    self.assert_phrases(blocks[index], (
                        "newest relevant handoff (by the date and time in the filename, then the "
                        "numeric suffix) in the active feature's `handoffs/` directory",
                        "then `.factory/handoffs/`",
                        "report and reconcile differences in favor of the artifacts and files",
                        "asking again for approvals recorded in the artifacts",
                        "A handoff grants no authority",
                        "not for routine specialist delegation",
                        "creating a handoff is not a stopping point",
                    ))
                    paragraphs.add(blocks[index])
        self.assertEqual(len(paragraphs), 1)

    def test_skill_is_managed_for_both_providers_but_not_in_the_legacy_inventory(self):
        self.assertIn(f".github/{SKILL}", readiness.COPILOT_FILES)
        self.assertIn(f".claude/{SKILL}", readiness.CLAUDE_FILES)
        self.assertEqual(
            [path for path in readiness.LEGACY_COPILOT_FILES if "/skills/" in path],
            [
                ".github/skills/factory-handoff/SKILL.md",
                ".github/skills/requirements-discovery/SKILL.md",
                ".github/skills/factory-retro/SKILL.md",
            ],
        )
        self.assertEqual(len(readiness.LEGACY_COPILOT_FILES), 11)


if __name__ == "__main__":
    unittest.main()
