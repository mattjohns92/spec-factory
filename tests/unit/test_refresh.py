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
        claude_name = self.readiness.PROVIDER_FILES["claude"][0]
        self.put(self.name, assets[self.name])
        self.put(claude_name, assets[claude_name])
        self.record({
            self.name: self.readiness.fingerprint(assets[self.name]),
            claude_name: self.readiness.fingerprint(assets[claude_name]),
        })
        preview = refresh.inspect_current(self.root)
        self.assertEqual({entry.path for entry in preview.entries}, {self.name, claude_name})
        entry = next(entry for entry in preview.entries if entry.path == self.name)
        self.assertTrue(entry.owned)
        self.assertEqual(entry.classification, "unchanged")

        (self.root / claude_name).unlink()
        self.record({self.name: self.readiness.fingerprint(assets[self.name])})
        preview = refresh.inspect_current(self.root)
        self.assertEqual({entry.path for entry in preview.entries}, {self.name})
        self.assertFalse((self.root / claude_name).exists())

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
