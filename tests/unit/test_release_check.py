"""The release check and the publishing workflow must stop anything but the approved files."""

import contextlib
import hashlib
import io
from pathlib import Path
import re
import sys
import tarfile
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import check_release  # noqa: E402

VERSION = "1.2.3"


class ReleaseCheckTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "root"
        self.dist = Path(temporary.name) / "dist"
        self.root.mkdir()
        self.dist.mkdir()
        self.wheel = self.dist / f"specfactory-{VERSION}-py3-none-any.whl"
        self.sdist = self.dist / f"specfactory-{VERSION}.tar.gz"
        self.write_project()
        self.build()
        self.record()

    def write_project(self, version=VERSION, name="specfactory"):
        (self.root / "pyproject.toml").write_text(
            f'[project]\nname = "{name}"\nversion = "{version}"\n', encoding="utf-8")

    def build(self, metadata=VERSION, marker=f"specfactory-{VERSION}", package=VERSION, name="specfactory"):
        info = f"Metadata-Version: 2.4\nName: {name}\nVersion: {metadata}\n".encode()
        source = f'__version__ = "{package}"\n'.encode()
        with zipfile.ZipFile(self.wheel, "w") as archive:
            archive.writestr(f"specfactory-{VERSION}.dist-info/METADATA", info)
            archive.writestr("specfactory/assets/BUNDLE_VERSION", marker + "\n")
            archive.writestr("specfactory/__init__.py", source)
        with tarfile.open(self.sdist, "w:gz") as archive:
            for path, data in (("PKG-INFO", info), ("src/specfactory/__init__.py", source),
                               ("src/specfactory/assets/BUNDLE_VERSION", marker.encode())):
                member = tarfile.TarInfo(f"specfactory-{VERSION}/{path}")
                member.size = len(data)
                archive.addfile(member, io.BytesIO(data))

    def record(self, *, version=VERSION, result="**PASS**", wheel=None, sdist=None, extra=""):
        wheel = wheel or hashlib.sha256(self.wheel.read_bytes()).hexdigest()
        sdist = sdist or hashlib.sha256(self.sdist.read_bytes()).hexdigest()
        (self.root / "RELEASING.md").write_text(
            f"# Release\n\n## v{version} Release Notes\n\n- New.\n\n### Candidate Verification\n\n"
            f"- Suite: {result}.\n- SHA-256 wheel: `{wheel}`.\n- SHA-256 sdist: `{sdist}`.\n{extra}\n"
            f"## v1.2.2 Release Notes\n\n### Candidate Verification\n\n- Suite: **PASS**.\n"
            f"- SHA-256 wheel: `{'a' * 64}`.\n- SHA-256 sdist: `{'b' * 64}`.\n", encoding="utf-8")

    def problems(self, tag=f"v{VERSION}"):
        return "\n".join(check_release.check(tag, self.dist, self.root))

    def test_the_approved_files_pass(self):
        self.assertEqual(self.problems(), "")

    def test_the_tag_must_be_a_plain_version_and_match_the_project(self):
        for tag in ("1.2.3", "v1.2", "v1.2.3rc1", "v1.2.3\n", "main", ""):
            with self.subTest(tag=tag):
                self.assertIn("not a release tag", self.problems(tag))
        self.assertIn("pyproject.toml is", self.problems("v1.2.2"))
        self.write_project(name="other")
        self.assertIn("pyproject.toml is other", self.problems())

    def test_different_bytes_are_refused(self):
        for path in (self.wheel, self.sdist):
            with self.subTest(path=path.name):
                self.build()
                self.record()
                with path.open("ab") as handle:
                    handle.write(b"\0")
                self.assertIn(f"{path.name}: SHA-256", self.problems())

    def test_versions_inside_the_files_must_match_even_when_the_hash_does(self):
        for change, expected in (({"metadata": "1.2.4"}, "metadata is specfactory 1.2.4"),
                                 ({"name": "other"}, "metadata is other"),
                                 ({"marker": "specfactory-1.2.2"}, "bundle marker"),
                                 ({"package": "1.2.2"}, "package version")):
            with self.subTest(change=change):
                self.build(**change)
                self.record()
                self.assertEqual(self.problems().count(expected), 2)

    def test_missing_ambiguous_or_failed_verification_is_refused(self):
        self.record(version="9.9.9")
        self.assertIn("does not record one wheel", self.problems())
        self.record(extra=f"- SHA-256 wheel: `{'c' * 64}`.\n")
        self.assertIn("does not record one wheel", self.problems())
        for result in ("not run", "**FAIL**", "**PASS** then **FAIL**"):
            with self.subTest(result=result):
                self.record(result=result)
                self.assertIn("passing candidate verification", self.problems())

    def test_only_the_two_expected_files_are_accepted(self):
        (self.dist / "extra.whl").write_bytes(b"")
        self.assertIn("expected only", self.problems())
        (self.dist / "extra.whl").unlink()
        self.wheel.unlink()
        self.assertIn("expected only", self.problems())

    def test_a_missing_folder_is_reported(self):
        self.assertIn("is not a folder", "\n".join(check_release.check(f"v{VERSION}", self.dist / "x", self.root)))

    def test_unreadable_archives_are_refused(self):
        self.wheel.write_bytes(b"not a zip")
        self.sdist.write_bytes(b"not a tar")
        self.record()
        self.assertEqual(self.problems().count("could not be read"), 2)

    def test_the_command_exits_nonzero_on_any_problem(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(check_release.main(["--tag", "v0.0.0", "--dist", str(self.dist)]), 1)
        self.assertIn("Do not publish", output.getvalue())


class PublishWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / ".github/workflows/publish.yml").read_text(encoding="utf-8")
        cls.check, cls.publish = cls.text.split("\n  publish:\n")

    def test_it_starts_only_by_hand_from_main(self):
        triggers = self.text.split("\non:\n")[1].split("\npermissions:")[0]
        self.assertEqual(re.findall(r"^  (\w+):", triggers, re.MULTILINE), ["workflow_dispatch"])
        self.assertIn("if: github.ref == 'refs/heads/main'", self.check)

    def test_publishing_waits_for_the_check_and_the_protected_environment(self):
        self.assertIn("needs: check", self.publish)
        self.assertIn("name: pypi", self.publish)
        protection = self.check.split("- name: Check that the pypi environment")[1].split("- uses:")[0]
        for part in ("required_reviewers", "deployment_branch_policy == null then 0", "|| reviewers=0", "exit 1"):
            self.assertIn(part, protection)
        self.assertIn("run: git merge-base --is-ancestor HEAD origin/main", self.check)
        # Only the files that were checked are published; they are not downloaded or built again.
        self.assertEqual(re.findall(r"uses: ([^@]+)@", self.publish),
                         ["actions/download-artifact", "pypa/gh-action-pypi-publish"])
        self.assertNotIn("run:", self.publish)
        self.assertIn("scripts/check_release.py --tag", self.check)
        self.assertIn("set -o pipefail", self.check)
        self.assertNotIn("continue-on-error", self.text)

    def test_only_the_publish_job_can_prove_its_identity_and_nothing_is_stored(self):
        self.assertIn("\npermissions: {}\n", self.text)
        self.assertEqual(self.text.count("id-token: write"), 1)
        self.assertIn("id-token: write", self.publish)
        self.assertEqual(re.findall(r"[\w-]+: write", self.text), ["id-token: write"])
        self.assertNotRegex(self.text, r"secrets\.|password:|skip-existing")

    def test_actions_are_pinned_to_the_commits_recorded_in_the_release_guide(self):
        guide = (ROOT / "RELEASING.md").read_text(encoding="utf-8")
        actions = re.findall(r"uses: (\S+)(.*)", self.text)
        self.assertEqual(len(actions), 4)
        for action, comment in actions:
            with self.subTest(action=action):
                name, _, commit = action.partition("@")
                self.assertRegex(commit, r"^[0-9a-f]{40}$")
                self.assertRegex(comment, r"^ # v\d+\.\d+\.\d+$")
                row = next(line for line in guide.splitlines() if f"`{name}`" in line)
                self.assertIn(commit, row)
                self.assertIn(comment.removeprefix(" # "), row)

    def test_typed_input_never_becomes_part_of_a_command(self):
        for block in re.findall(r"run: (?:\|\n((?: {10}.*\n)+)|(.*))", self.text):
            self.assertNotIn("${{", "".join(block))


if __name__ == "__main__":
    unittest.main()
