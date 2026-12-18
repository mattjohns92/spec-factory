import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from specfactory import bundle, refresh


class RefreshInspectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.readiness = bundle.load_script("check_factory_readiness")
        self.name = ".github/agents/engineer.agent.md"
        self.manifest = self.readiness.MANIFEST_PATH

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def record(self, files, version=1):
        self.put(self.manifest, json.dumps({"version": version, "source_revision": "older", "files": files}).encode())

    def inspect(self, data=b"new", children=()):
        return refresh.inspect(self.root, {self.name: data}, children)

    def test_recorded_classification_and_read_only_preview(self):
        old = b"old\n"
        self.put(self.name, old)
        self.record({self.name: self.readiness.fingerprint(old)})
        snapshot = lambda: {p.relative_to(self.root): p.read_bytes() if p.is_file() else None
                            for p in self.root.rglob("*")}
        before = snapshot()
        preview = self.inspect(b"new\n")
        self.assertEqual(preview.entries[0].classification, "outdated")
        self.assertEqual(before, snapshot())
        self.put(self.name, b"custom\n")
        preview = self.inspect(b"new\n")
        self.assertEqual(preview.entries[0].classification, "customized")
        self.assertIn("-custom", preview.entries[0].diff)
        self.assertIn("+new", preview.entries[0].diff)
        self.assertEqual(self.inspect(b"custom\n").entries[0].classification, "unchanged")

    def test_unknown_ownership_is_not_inferred_even_if_equal(self):
        self.put(self.name, b"new")
        for manifest in (None, b"broken", b'{"version":2,"files":{}}',
                         b'{"version":1,"files":{}}',
                         b'{"version":1,"files":{"bad":"bad"}}'):
            if manifest is not None:
                self.put(self.manifest, manifest)
            preview = self.inspect()
            self.assertFalse(preview.entries[0].owned)
            self.assertEqual(preview.entries[0].classification, "unknown")

    def test_incomplete_records_do_not_claim_ownership(self):
        self.put(self.name, b"old")
        self.record({"scripts/other.py": self.readiness.fingerprint(b"other")})
        preview = self.inspect()
        self.assertIsNone(preview.manifest_problem)
        self.assertEqual(preview.entries[0].classification, "unknown")
        self.assertIn("scripts/other.py", preview.records)

    def test_current_inventory_comes_from_bundled_installer(self):
        installer = bundle.load_script("install_factory")
        assets = installer._read_source_files("both")
        claude_name = ".claude/agents/engineer.md"
        self.put(self.name, assets[self.name])
        self.put(claude_name, assets[claude_name])
        self.record({
            self.name: self.readiness.fingerprint(assets[self.name]),
            claude_name: self.readiness.fingerprint(assets[claude_name]),
        })
        preview = refresh.inspect_current(self.root)
        # Neither Factory Lead profile is recorded, so only missing common support files are offered.
        common = set(self.readiness.COMMON_MANAGED_FILES)
        self.assertEqual({entry.path for entry in preview.entries}, {self.name, claude_name} | common)
        self.assertEqual({entry.path for entry in preview.entries if entry.classification == "new"}, common)
        entry = next(entry for entry in preview.entries if entry.path == self.name)
        self.assertTrue(entry.owned)
        self.assertEqual(entry.classification, "unchanged")

        (self.root / claude_name).unlink()
        self.record({self.name: self.readiness.fingerprint(assets[self.name])})
        preview = refresh.inspect_current(self.root)
        self.assertEqual({entry.path for entry in preview.entries}, {self.name} | common)
        self.assertFalse((self.root / claude_name).exists())

    def test_older_install_without_the_event_recorder_is_offered_it(self):
        r = self.readiness
        for provider, group in (("copilot", r.COPILOT_FILES), ("claude", r.CLAUDE_FILES)):
            with self.subTest(provider=provider):
                for path in r.MANAGED_FILES:
                    (self.root / path).unlink(missing_ok=True)
                common = set(r.COMMON_MANAGED_FILES) - {"scripts/factory_events.py"}
                self.seed_inventory(set(group) | common)
                self.assertEqual(self.new_paths(), {"scripts/factory_events.py"})

    def test_older_copilot_install_is_offered_the_analytics_hook_and_claude_is_not(self):
        r = self.readiness
        hook = ".github/hooks/factory-analytics.json"
        for provider, group, expected in (("copilot", r.COPILOT_FILES, {hook}), ("claude", r.CLAUDE_FILES, set())):
            with self.subTest(provider=provider):
                for path in r.MANAGED_FILES:
                    (self.root / path).unlink(missing_ok=True)
                self.seed_inventory((set(group) - {hook}) | set(r.COMMON_MANAGED_FILES))
                self.assertEqual(self.new_paths(), expected)

    def test_existing_user_analytics_hook_file_is_never_claimed(self):
        r = self.readiness
        hook = ".github/hooks/factory-analytics.json"
        self.seed_inventory((set(r.COPILOT_FILES) - {hook}) | set(r.COMMON_MANAGED_FILES))
        self.put(hook, b'{"version": 1, "hooks": {}}\n')
        preview = refresh.inspect_current(self.root)
        entry = next(entry for entry in preview.entries if entry.path == hook)
        self.assertFalse(entry.owned)
        self.assertEqual(entry.classification, "unknown")

    def seed_inventory(self, paths):
        assets = bundle.load_script("install_factory")._read_source_files("both")
        for path in paths:
            self.put(path, assets[path])
        self.record({path: self.readiness.fingerprint(assets[path]) for path in paths})

    def new_paths(self):
        preview = refresh.inspect_current(self.root)
        self.assertIsNone(preview.manifest_problem)
        return {entry.path for entry in preview.entries if entry.classification == "new"}

    def test_new_files_are_offered_only_for_installed_providers(self):
        r = self.readiness
        added = set(r.ADDED_AFTER_V0_3_0)
        copilot, claude, legacy = set(r.COPILOT_FILES), set(r.CLAUDE_FILES), set(r.LEGACY_COPILOT_FILES)
        cases = {
            "copilot": (copilot - added, added & copilot),
            "claude": (claude - added, added & claude),
            "both": ((copilot | claude) - added, added & (copilot | claude)),
            "legacy copilot": (legacy, copilot - legacy),
        }
        for name, (recorded, expected) in cases.items():
            with self.subTest(installation=name):
                for path in r.MANAGED_FILES:
                    (self.root / path).unlink(missing_ok=True)
                self.seed_inventory(recorded | set(r.COMMON_MANAGED_FILES))
                self.assertEqual(self.new_paths(), expected)

    def test_incomplete_provider_is_completed_and_does_not_hide_the_other(self):
        r = self.readiness
        groups = {"copilot": set(r.COPILOT_FILES), "claude": set(r.CLAUDE_FILES)}
        for complete, incomplete in (("copilot", "claude"), ("claude", "copilot")):
            with self.subTest(complete=complete):
                for path in r.MANAGED_FILES:
                    (self.root / path).unlink(missing_ok=True)
                new = groups[complete] & set(r.ADDED_AFTER_V0_3_0)
                recorded = (groups[complete] - new) | {refresh.LEAD_PROFILES[incomplete]}
                self.seed_inventory(recorded | set(r.COMMON_MANAGED_FILES))
                self.assertEqual(
                    self.new_paths(), new | groups[incomplete] - {refresh.LEAD_PROFILES[incomplete]})

    def test_stray_record_does_not_add_a_provider(self):
        r = self.readiness
        groups = {"copilot": set(r.COPILOT_FILES), "claude": set(r.CLAUDE_FILES)}
        for installed, other in (("copilot", "claude"), ("claude", "copilot")):
            for stray in groups[other] - {refresh.LEAD_PROFILES[other]}:
                with self.subTest(stray=stray):
                    for path in r.MANAGED_FILES:
                        (self.root / path).unlink(missing_ok=True)
                    new = groups[installed] & set(r.ADDED_AFTER_V0_3_0)
                    self.seed_inventory((groups[installed] - new) | {stray, *r.COMMON_MANAGED_FILES})
                    self.assertEqual(self.new_paths(), new)

    def test_missing_common_file_does_not_hide_the_installed_provider(self):
        r = self.readiness
        missing = {r.COMMON_MANAGED_FILES[0], ".github/agents/ux-designer.agent.md"}
        self.seed_inventory(set(r.COPILOT_FILES + r.COMMON_MANAGED_FILES) - missing)
        self.assertEqual(self.new_paths(), missing)

    def test_recorded_but_missing_file_is_still_offered(self):
        self.seed_inventory(self.readiness.COPILOT_FILES + self.readiness.COMMON_MANAGED_FILES)
        (self.root / self.name).unlink()
        self.assertEqual(self.new_paths(), {self.name})

    def test_invalid_manifest_never_allows_new_files_to_be_applied(self):
        self.put(self.manifest, b"broken")
        preview = refresh.inspect_current(self.root)
        self.assertEqual(refresh.apply(self.root, preview, set(), emit=lambda text: None), 1)
        files = [path for path in self.root.rglob("*") if path.is_file()]
        self.assertEqual(files, [self.root / self.manifest])

    def test_new_and_obstructed_paths(self):
        self.assertEqual(self.inspect().entries[0].classification, "new")
        self.put(".github", b"blocking file")
        self.assertEqual(self.inspect().entries[0].classification, "blocked")

    def test_child_repository_and_unsafe_inventory_are_blocked(self):
        entry = self.inspect(children=(".github",)).entries[0]
        self.assertEqual(entry.classification, "blocked")
        self.assertIn("child repository", self.inspect(children=(".github",)).manifest_problem)
        for name in ("../escape", "/absolute", "scripts/../escape", "C:/escape", "a\\b",
                     ".git/config", "a/\0b", "a./file"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                refresh.inspect(self.root, {name: b"x"})
        with self.assertRaises(ValueError):
            refresh.inspect(self.root, {"scripts/A": b"a", "scripts/a": b"b"})

    def test_duplicate_manifest_keys_are_not_trusted(self):
        self.put(self.name, b"old")
        digest = self.readiness.fingerprint(b"old")
        self.put(self.manifest, ('{"version":1,"version":1,"files":{"%s":"%s"}}' %
                                 (self.name, digest)).encode())
        self.assertEqual(self.inspect().entries[0].classification, "unknown")

    def test_case_colliding_manifest_records_are_not_trusted(self):
        self.put(self.name, b"old")
        digest = self.readiness.fingerprint(b"old")
        self.record({self.name: digest, self.name.upper(): digest})
        preview = self.inspect()
        self.assertIsNotNone(preview.manifest_problem)
        self.assertEqual(preview.entries[0].classification, "unknown")

    def test_recorded_quoted_model_key_is_not_silently_discarded(self):
        current = b'---\nname: engineer\n"model": my-model\n---\nold\n'
        self.put(self.name, current)
        self.record({self.name: self.readiness.fingerprint(current)})
        entry = self.inspect(b"---\nname: engineer\n---\nnew\n").entries[0]
        self.assertTrue(
            b"model: my-model" in entry.proposed or
            (entry.classification == "customized" and '"model": my-model' in entry.diff)
        )

    def test_unrecognized_yaml_model_forms_require_explicit_selection(self):
        for line in (b"'model': [one, two]", b'"mo\\u0064el": my-model',
                     b"!!str model: my-model", b"? model\n: my-model",
                     b"{name: engineer, model: my-model}", b"<<: *defaults"):
            with self.subTest(line=line):
                current = b"---\nname: engineer\n" + line + b"\n---\nold\n"
                self.put(self.name, current)
                self.record({self.name: self.readiness.fingerprint(current)})
                entry = self.inspect(b"---\nname: engineer\n---\nnew\n").entries[0]
                self.assertEqual(entry.classification, "customized")
                self.assertIn("model", entry.preference.lower())
                self.assertTrue(entry.diff)

    def test_packaged_quoted_model_key_does_not_duplicate_preserved_setting(self):
        current = b"---\nname: engineer\nmodel: my-model\n---\nold\n"
        self.put(self.name, current)
        self.record({self.name: self.readiness.fingerprint(current)})
        entry = self.inspect(b'---\nname: engineer\n"model": package-model\n---\nnew\n').entries[0]
        self.assertTrue(
            (entry.classification == "customized" and entry.diff) or
            (b"model: my-model" in entry.proposed and b"package-model" not in entry.proposed)
        )

    def test_new_packaged_model_requires_selection_when_baseline_inherits(self):
        for current in (b"---\nname: engineer\n---\nold\n", b"old content\n"):
            for setting in (b"model: package-model", b'"model": package-model',
                            b"'model': [one, two]", b'"mo\\u0064el": package-model',
                            b"!!str model: package-model", b"<<: *defaults",
                            b"? model\n: package-model"):
                with self.subTest(current=current, setting=setting):
                    self.put(self.name, current)
                    self.record({self.name: self.readiness.fingerprint(current)})
                    proposed = b"---\nname: engineer\n" + setting + b"\n---\nnew\n"
                    entry = self.inspect(proposed).entries[0]
                    self.assertEqual(entry.classification, "customized")
                    self.assertIn("model", entry.preference.lower())
                    self.assertTrue(entry.diff)

    def test_ambiguous_packaged_frontmatter_requires_selection(self):
        current = b"---\nname: engineer\n---\nold\n"
        self.put(self.name, current)
        self.record({self.name: self.readiness.fingerprint(current)})
        for proposed in (b"---\nname: engineer\nmodel: x\n", b'--- # comment\n"model": x\n---\n',
                         b"---\nname: engineer\n  model: x\n---\n"):
            with self.subTest(proposed=proposed):
                entry = self.inspect(proposed).entries[0]
                self.assertEqual(entry.classification, "customized")
                self.assertIn("model", entry.preference.lower())
                self.assertTrue(entry.diff)

    def test_no_model_in_either_profile_remains_a_routine_update(self):
        current = b"---\nname: engineer\n---\nold\n"
        self.put(self.name, current)
        self.record({self.name: self.readiness.fingerprint(current)})
        entry = self.inspect(b"---\nname: engineer\n---\nnew\n").entries[0]
        self.assertEqual(entry.classification, "outdated")
        self.assertFalse(entry.preference)


if __name__ == "__main__":
    unittest.main()
