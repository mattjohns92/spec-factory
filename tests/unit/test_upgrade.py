"""`specfactory upgrade` engine (scripts/upgrade_factory.py) and its CLI command."""

import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))
sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))

import check_factory_readiness as readiness  # noqa: E402
import install_factory as installer  # noqa: E402
import upgrade_factory as upgrade  # noqa: E402
from specfactory import __version__, bundle, cli  # noqa: E402
from tests.unit.test_installer import FakeReadiness, Runner, specify_on_path  # noqa: E402


MANAGED = readiness.MANAGED_FILES
WORKSPACE_MANAGED = (*readiness.COMMON_MANAGED_FILES, *readiness.COPILOT_FILES)
MANIFEST = readiness.MANIFEST_PATH
PREFERENCES = readiness.PREFERENCES_PATH
WORKSPACE_INDEX = readiness.WORKSPACE_MANIFEST_PATH
OLD_VERSION = "specfactory-0.1.1"
BUNDLED_VERSION = f"specfactory-{__version__}"


class UpgradeCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(os.path.realpath(temporary.name))
        patcher = mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CEILING_DIRECTORIES"):
            os.environ.pop(name, None)
        self.runner = Runner()
        self.readiness = FakeReadiness()
        bundled = mock.patch.object(installer, "_source_revision", return_value=BUNDLED_VERSION)
        bundled.start()
        self.addCleanup(bundled.stop)

    def git(self, *arguments, cwd=None):
        return subprocess.run(["git", *arguments], cwd=cwd, capture_output=True, text=True, check=True)

    def spec_kit(self, path):
        for relative in readiness.SPECKIT_FILES:
            file = path / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("content\n", encoding="utf-8")

    def make_repo(self, name="project"):
        path = self.base / name
        path.mkdir()
        self.git("init", "-q", str(path))
        self.spec_kit(path)
        return path

    def make_workspace(self):
        workspace = self.base / "workspace"
        workspace.mkdir()
        self.spec_kit(workspace)
        for relative in ("services/api", "clients/web"):
            child = workspace / relative
            child.mkdir(parents=True)
            self.git("init", "-q", str(child))
            (child / "tracked.txt").write_text("committed\n", encoding="utf-8")
            self.git("add", "tracked.txt", cwd=child)
            self.git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "i", cwd=child)
        return workspace

    def install_old(self, root, workspace=False):
        """Install with the current engine, then rewrite managed files and manifest as an older release."""
        mode = ["--workspace"] if workspace else ["--provider", "both"]
        code = installer.main(
            ["--target", str(root), *mode],
            runner=self.runner, environment={"PATH": ""}, which=specify_on_path,
            stdout=io.StringIO(), readiness_runner=FakeReadiness(),
        )
        self.assertEqual(code, 0)
        manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
        managed = WORKSPACE_MANAGED if workspace else MANAGED
        for relative in (path for path in manifest["files"] if path in managed):
            data = f"old {OLD_VERSION} {relative}\n".encode()
            (root / relative).write_bytes(data)
            manifest["files"][relative] = installer.fingerprint(data)
        (root / MANIFEST).write_bytes(installer._manifest_bytes(OLD_VERSION, manifest["files"]))

    def write_preferences(self, root):
        document = {
            "version": 1, "preset": "balanced",
            "tiers": {"budget": None, "balanced": "shared-model", "quality": None},
            "overrides": {"architect": "arch-override"},
        }
        path = root / PREFERENCES
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
        return path.read_bytes()

    def run_upgrade(self, root, *extra, readiness_runner=None):
        """Use legacy transactions to exercise earlier fixes and create recovery fixtures."""
        if "--recover" not in extra:
            stream = io.StringIO()
            replace = [extra[index + 1] for index, flag in enumerate(extra) if flag == "--replace"]
            workspace = (root / WORKSPACE_INDEX).exists()
            managed = WORKSPACE_MANAGED if workspace else MANAGED
            provider = "copilot" if workspace else "both"

            def refuse(text):
                print(f"Refused: {text} Nothing was written.", file=stream)
                return 2

            with mock.patch.object(upgrade, "MANAGED_FILES", managed), mock.patch.object(
                installer, "_read_source_files", return_value=installer._read_source_files(provider)
            ):
                code = upgrade._legacy_upgrade(
                    str(root), Namespace(replace=replace, dry_run="--dry-run" in extra),
                    installer._scrubbed(self.runner), lambda text="": print(text, file=stream),
                    refuse, readiness_runner or self.readiness, {"PATH": ""},
                )
            return code, stream.getvalue()
        return self.run_engine(root, *extra, readiness_runner=readiness_runner)

    def run_engine(self, root, *extra, readiness_runner=None):
        stream = io.StringIO()
        code = upgrade.main(
            ["--target", str(root), *extra], runner=self.runner, environment={"PATH": ""},
            stdout=stream, readiness_runner=readiness_runner or self.readiness,
        )
        return code, stream.getvalue()

    def snapshot(self, root, skip=(".git",)):
        found = {}
        for directory, directories, files in os.walk(root):
            directories[:] = [d for d in directories if d not in skip]
            for name in files:
                full = Path(directory, name)
                found[full.relative_to(root).as_posix()] = hashlib.sha256(full.read_bytes()).hexdigest()
        return found

    def source(self, relative):
        return (installer.SOURCE_ROOT / relative).read_bytes()

    def backups(self, root):
        if (root / WORKSPACE_INDEX).exists():
            base = root / ".factory" / "upgrade-backups"
        else:
            base = root / ".git" / "software-factory-upgrade-backups"
        return sorted(path for path in base.iterdir() if path.is_dir()) if base.is_dir() else []


class SingleRepositoryUpgradeTests(UpgradeCase):
    def setUp(self):
        super().setUp()
        self.root = self.make_repo()
        self.install_old(self.root)
        self.preferences = self.write_preferences(self.root)

    def test_direct_upgrade_is_disabled_before_touching_an_existing_installation(self):
        before = self.snapshot(self.root, skip=())
        for flags in ((), ("--dry-run",), ("--replace", MANAGED[0])):
            with self.subTest(flags=flags):
                code, output = self.run_engine(self.root, *flags)
                self.assertEqual(code, 2, output)
                self.assertIn("migrate approved changes side by side", output)
                self.assertEqual(self.snapshot(self.root, skip=()), before)
        self.assertEqual(self.readiness.calls, [])

    def test_upgrade_replaces_managed_files_and_updates_the_manifest(self):
        before = self.snapshot(self.root)
        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        for relative in MANAGED:
            self.assertEqual((self.root / relative).read_bytes(), self.source(relative))
        manifest = json.loads((self.root / MANIFEST).read_text(encoding="utf-8"))
        self.assertEqual(manifest["source_revision"], installer._source_revision(self.runner))
        self.assertEqual(
            manifest["files"], {r: installer.fingerprint(self.source(r)) for r in MANAGED}
        )
        self.assertIn(f"Installed: {OLD_VERSION}", output)
        self.assertIn(f"Plan: {len(MANAGED)} replace, 0 add, 0 unchanged, 0 locally modified, 0 conflict", output)
        self.assertEqual(self.readiness.calls, [str(self.root)])
        changed = {p for p, h in self.snapshot(self.root).items() if before.get(p) != h}
        outside = {p for p in changed if not p.startswith(".factory/upgrade-backups/")}
        self.assertEqual(outside, {*MANAGED, MANIFEST})

    def test_model_preferences_and_overrides_are_preserved(self):
        exclude = self.root / ".git" / "info" / "exclude"
        exclude_before = exclude.read_bytes()

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        self.assertEqual((self.root / PREFERENCES).read_bytes(), self.preferences)
        self.assertEqual(exclude.read_bytes(), exclude_before)
        self.assertIn(f"{PREFERENCES}: never modified", output)
        resolved = {
            role: subprocess.run(
                [sys.executable, "-B", str(self.root / "scripts" / "specialist_models.py"), "resolve", role],
                capture_output=True, text=True, check=True,
            ).stdout.strip()
            for role in ("architect", "engineer")
        }
        self.assertEqual(resolved, {"architect": "arch-override", "engineer": "shared-model"})

    def test_dry_run_changes_nothing_and_skips_readiness(self):
        before = self.snapshot(self.root)
        code, output = self.run_upgrade(self.root, "--dry-run")

        self.assertEqual(code, 0, output)
        self.assertEqual(self.snapshot(self.root), before)
        self.assertEqual(self.readiness.calls, [])
        self.assertEqual(self.backups(self.root), [])
        self.assertIn("DRY RUN: nothing was changed.", output)
        self.assertIn("[replace]", output)

    def test_second_run_is_up_to_date_and_makes_no_backup(self):
        self.assertEqual(self.run_upgrade(self.root)[0], 0)
        backups = self.backups(self.root)
        before = self.snapshot(self.root)

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        self.assertIn("already up to date", output)
        self.assertEqual(self.snapshot(self.root), before)
        self.assertEqual(self.backups(self.root), backups)

    def test_backup_holds_the_previous_files_and_is_marked_complete(self):
        self.assertEqual(self.run_upgrade(self.root)[0], 0)
        (backup,) = self.backups(self.root)
        for relative in (*MANAGED, MANIFEST):
            self.assertEqual(
                (backup / "files" / relative).read_text(encoding="utf-8").startswith(("old", "{")), True
            )
        record = json.loads((backup / "upgrade-record.json").read_text(encoding="utf-8"))
        self.assertEqual((record["status"], record["from"]), ("complete", OLD_VERSION))

    def test_single_repository_backups_stay_out_of_the_working_tree(self):
        self.assertEqual(self.run_upgrade(self.root)[0], 0)
        status = self.git("status", "--porcelain", "--untracked-files=all", cwd=self.root).stdout
        self.assertNotIn("upgrade-backups", status)
        self.assertEqual(len(self.backups(self.root)), 1)
        self.assertTrue(str(self.backups(self.root)[0]).startswith(str(self.root / ".git")))

    def test_upgrading_a_release_missing_managed_files_adds_them_and_keeps_everything_else(self):
        new = (MANAGED[0], MANAGED[1])
        manifest = json.loads((self.root / MANIFEST).read_text(encoding="utf-8"))
        for relative in new:
            (self.root / relative).unlink()
            del manifest["files"][relative]
        (self.root / MANIFEST).write_bytes(installer._manifest_bytes("specfactory-0.1.4", manifest["files"]))
        outside = self.root / "notes.txt"
        outside.write_text("unrelated\n", encoding="utf-8")

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        for relative in new:
            self.assertIn(f"[add]", output)
            self.assertEqual((self.root / relative).read_bytes(), self.source(relative))
        self.assertEqual((self.root / PREFERENCES).read_bytes(), self.preferences)
        self.assertEqual(outside.read_text(encoding="utf-8"), "unrelated\n")
        recorded = json.loads((self.root / MANIFEST).read_text(encoding="utf-8"))["files"]
        self.assertEqual(set(recorded), set(MANAGED))

    def test_line_ending_only_differences_are_not_local_customization(self):
        relative = MANAGED[0]
        text = (self.root / relative).read_bytes().replace(b"\n", b"\r\n")
        (self.root / relative).write_bytes(text)

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        self.assertEqual((self.root / relative).read_bytes(), self.source(relative))

    def test_locally_modified_file_blocks_the_whole_upgrade(self):
        custom = self.root / MANAGED[0]
        custom.write_text("my customized lead\n", encoding="utf-8")
        before = self.snapshot(self.root)

        for extra in ((), ("--dry-run",)):
            code, output = self.run_upgrade(self.root, *extra)
            self.assertEqual(code, 1, output)
            self.assertIn(f"[modified]  {MANAGED[0]}", output)
            self.assertIn(f"--replace {MANAGED[0]}", output)
            self.assertIn("Nothing was written", output)
        self.assertEqual(self.snapshot(self.root), before)
        self.assertEqual(self.readiness.calls, [])

    def test_approved_replacement_keeps_a_backup_of_the_customized_file(self):
        custom = self.root / MANAGED[0]
        custom.write_text("my customized lead\n", encoding="utf-8")

        code, output = self.run_upgrade(self.root, "--replace", MANAGED[0])

        self.assertEqual(code, 0, output)
        self.assertEqual(custom.read_bytes(), self.source(MANAGED[0]))
        (backup,) = self.backups(self.root)
        self.assertEqual((backup / "files" / MANAGED[0]).read_text(encoding="utf-8"), "my customized lead\n")
        self.assertIn("replacement approved", output)

    def test_approval_covers_only_the_named_file(self):
        (self.root / MANAGED[0]).write_text("custom one\n", encoding="utf-8")
        (self.root / MANAGED[1]).write_text("custom two\n", encoding="utf-8")
        before = self.snapshot(self.root)

        code, output = self.run_upgrade(self.root, "--replace", MANAGED[0])

        self.assertEqual(code, 1, output)
        self.assertEqual(self.snapshot(self.root), before)

    def test_replace_cannot_enable_an_upgrade(self):
        before = self.snapshot(self.root)
        for path in (MANAGED[0], PREFERENCES, MANIFEST, "README.md"):
            code, output = self.run_engine(self.root, "--replace", path)
            self.assertEqual(code, 2, output)
        self.assertEqual(self.snapshot(self.root), before)

    def test_unrecorded_existing_file_is_treated_as_customized(self):
        manifest = json.loads((self.root / MANIFEST).read_text(encoding="utf-8"))
        del manifest["files"][MANAGED[2]]
        (self.root / MANIFEST).write_bytes(installer._manifest_bytes(OLD_VERSION, manifest["files"]))

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 1, output)
        self.assertIn("not recorded in the manifest", output)

    def test_missing_managed_file_is_restored(self):
        (self.root / MANAGED[3]).unlink()

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        self.assertIn("[add]", output)
        self.assertEqual((self.root / MANAGED[3]).read_bytes(), self.source(MANAGED[3]))

    def test_symlinked_managed_file_is_a_conflict(self):
        link = self.root / MANAGED[0]
        target = self.root / "elsewhere.txt"
        target.write_text("outside\n", encoding="utf-8")
        link.unlink()
        try:
            os.symlink(target, link)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unavailable")
        before = self.snapshot(self.root)

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 1, output)
        self.assertIn("[conflict]", output)
        self.assertEqual(self.snapshot(self.root), before)
        self.assertEqual(target.read_text(encoding="utf-8"), "outside\n")

    def test_unrelated_readiness_failure_keeps_the_upgrade(self):
        failing = FakeReadiness(returncode=1)

        code, output = self.run_upgrade(self.root, readiness_runner=failing)

        self.assertEqual(code, 3, output)
        self.assertIn("unrelated to the files this upgrade wrote", output)
        self.assertEqual((self.root / MANAGED[0]).read_bytes(), self.source(MANAGED[0]))


class RefusalTests(UpgradeCase):
    def test_a_project_without_a_manifest_is_not_an_installation(self):
        root = self.make_repo()
        before = self.snapshot(root)
        code, output = self.run_upgrade(root)
        self.assertEqual(code, 2, output)
        self.assertIn("specfactory init", output)
        self.assertEqual(self.snapshot(root), before)

    def test_unsupported_manifests_are_refused_without_writes(self):
        root = self.make_repo()
        self.install_old(root)
        good = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
        variants = {
            "bad json": b"{not json",
            "wrong version": json.dumps({**good, "version": 2}).encode(),
            "unknown path": json.dumps({**good, "files": {**good["files"], "scripts/other.py": "sha256:" + "0" * 64}}).encode(),
            "bad fingerprint": json.dumps({**good, "files": {**good["files"], MANAGED[0]: "nope"}}).encode(),
        }
        for label, data in variants.items():
            with self.subTest(label):
                (root / MANIFEST).write_bytes(data)
                before = self.snapshot(root)
                code, output = self.run_upgrade(root)
                self.assertEqual(code, 2, output)
                self.assertEqual(self.snapshot(root), before)

    def test_downgrade_is_refused(self):
        root = self.make_repo()
        self.install_old(root)
        manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
        (root / MANIFEST).write_bytes(installer._manifest_bytes("specfactory-99.0.0", manifest["files"]))
        before = self.snapshot(root)
        code, output = self.run_upgrade(root)
        self.assertEqual(code, 2, output)
        self.assertIn("downgrades are not supported", output)
        self.assertEqual(self.snapshot(root), before)

    def test_subdirectory_of_a_repository_and_the_source_checkout_are_refused(self):
        root = self.make_repo()
        self.install_old(root)
        sub = root / "sub"
        sub.mkdir()
        self.assertEqual(self.run_upgrade(sub)[0], 2)
        self.assertEqual(self.run_engine(REPOSITORY_ROOT, "--recover")[0], 2)

    def test_missing_target_is_refused(self):
        self.assertEqual(self.run_engine(self.base / "nope", "--recover")[0], 2)

    def test_workspace_index_without_a_workspace_manifest_entry_is_refused(self):
        root = self.make_repo()
        self.install_old(root)
        (root / WORKSPACE_INDEX).parent.mkdir(exist_ok=True)
        (root / WORKSPACE_INDEX).write_text("{}\n", encoding="utf-8")
        code, output = self.run_upgrade(root)
        self.assertEqual(code, 2, output)


class RollbackTests(UpgradeCase):
    def setUp(self):
        super().setUp()
        self.root = self.make_repo()
        self.install_old(self.root)
        self.preferences = self.write_preferences(self.root)
        self.before = self.snapshot(self.root)

    def fail_on(self, relative, error=OSError("simulated failure")):
        def hook(path):
            if path == relative:
                raise error
        return mock.patch.object(upgrade, "_before_apply", hook)

    def assert_restored(self):
        now = self.snapshot(self.root)
        outside = {p: h for p, h in now.items() if not p.startswith(".factory/upgrade-backups/")}
        self.assertEqual(outside, {p: h for p, h in self.before.items()})

    def test_failure_midway_restores_every_file_and_the_old_manifest(self):
        with self.fail_on(MANAGED[3]):
            code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 1, output)
        self.assertIn("Rolled back", output)
        self.assert_restored()
        self.assertEqual(self.readiness.calls, [])
        (backup,) = self.backups(self.root)
        record = json.loads((backup / "upgrade-record.json").read_text(encoding="utf-8"))
        self.assertEqual(record["status"], "rolled-back")

    def test_failure_while_writing_the_manifest_restores_everything(self):
        with self.fail_on(MANIFEST):
            code, output = self.run_upgrade(self.root)
        self.assertEqual(code, 1, output)
        self.assert_restored()

    def test_added_files_are_removed_by_rollback(self):
        (self.root / MANAGED[0]).unlink()
        self.before = self.snapshot(self.root)
        with self.fail_on(MANIFEST):
            code, _ = self.run_upgrade(self.root)
        self.assertEqual(code, 1)
        self.assertFalse((self.root / MANAGED[0]).exists())
        self.assert_restored()

    def test_backup_failure_changes_nothing(self):
        with mock.patch.object(installer, "_create_exclusive", side_effect=OSError("disk full")):
            code, output = self.run_upgrade(self.root)
        self.assertEqual(code, 1, output)
        self.assertIn("backup could not be written", output)
        self.assert_restored()

    def test_file_appearing_before_add_is_not_discarded(self):
        relative = MANAGED[2]
        path = self.root / relative
        path.unlink()
        self.before = self.snapshot(self.root)

        def appear(planned):
            if planned == relative:
                path.write_bytes(b"new user file\n")

        with mock.patch.object(upgrade, "_before_apply", side_effect=appear):
            code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 1, output)
        self.assertEqual(path.read_bytes(), b"new user file\n")
        after = self.snapshot(self.root)
        del after[relative]
        self.assertEqual(after, self.before)

    def test_a_file_changed_after_planning_is_not_overwritten(self):
        relative = MANAGED[1]

        def hook(path):
            pass

        real_inspect = upgrade._inspect
        calls = {"count": 0}

        def sneaky(root, path):
            result = real_inspect(root, path)
            if path == relative:
                calls["count"] += 1
                if calls["count"] == 1:
                    (Path(root) / path).write_text("edited during planning\n", encoding="utf-8")
            return result

        with mock.patch.object(upgrade, "_inspect", sneaky):
            code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 1, output)
        self.assertIn("changed during planning", output)
        self.assertEqual((self.root / relative).read_text(encoding="utf-8"), "edited during planning\n")
        self.assertEqual(self.backups(self.root), [])

    def test_interrupted_upgrade_is_refused_until_recovered(self):
        with mock.patch.object(upgrade, "_restore", side_effect=OSError("crash")), self.fail_on(MANAGED[2]):
            code, output = self.run_upgrade(self.root)
        self.assertEqual(code, 1, output)
        self.assertIn("rollback did not complete", output)
        self.assertNotEqual({p: h for p, h in self.snapshot(self.root).items() if not p.startswith(".factory/upgrade-backups/")}, self.before)

        code, output = self.run_upgrade(self.root)
        self.assertEqual(code, 2, output)
        self.assertIn("--recover", output)

        code, output = self.run_upgrade(self.root, "--recover", "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertNotEqual(
            {p: h for p, h in self.snapshot(self.root).items() if not p.startswith(".factory/upgrade-backups/")}, self.before
        )

        code, output = self.run_upgrade(self.root, "--recover")
        self.assertEqual(code, 0, output)
        self.assert_restored()

        code, output = self.run_upgrade(self.root)
        self.assertEqual(code, 0, output)
        self.assertEqual((self.root / MANAGED[0]).read_bytes(), self.source(MANAGED[0]))

    def test_recover_with_nothing_to_recover_is_harmless(self):
        code, output = self.run_upgrade(self.root, "--recover")
        self.assertEqual(code, 0, output)
        self.assertIn("nothing to recover", output)
        self.assert_restored()

    def test_recovery_recognizes_old_controller_files_without_installing_them(self):
        directory = self.root / ".git/software-factory-upgrade-backups/interrupted"
        entries = []
        for relative in ("scripts/factory_workflow.py", ".github/hooks/factory-workflow.json"):
            live = self.root / relative
            live.parent.mkdir(parents=True, exist_ok=True)
            live.write_bytes(b"old installation\n")
            backup = directory / "files" / relative
            backup.parent.mkdir(parents=True, exist_ok=True)
            backup.write_bytes(live.read_bytes())
            entries.append({"path": relative, "backup": f"files/{relative}"})
            self.assertNotIn(relative, MANAGED)
        journal = directory / upgrade.RECORD_NAME
        journal.write_text(json.dumps({"version": 2, "status": "applying", "entries": entries}), encoding="utf-8")

        code, output = self.run_engine(self.root, "--recover")

        self.assertEqual(code, 0, output)
        self.assertEqual(json.loads(journal.read_text(encoding="utf-8"))["status"], "rolled-back")
        for entry in entries:
            self.assertEqual((self.root / entry["path"]).read_bytes(), b"old installation\n")

    def test_recovery_reports_stranded_newer_bytes_even_if_live_file_matches_backup(self):
        relative = MANAGED[0]
        path = self.root / relative
        directory = self.root / ".git/software-factory-upgrade-backups/interrupted"
        original = directory / "files" / relative
        original.parent.mkdir(parents=True)
        original.write_bytes(path.read_bytes())
        journal = directory / "upgrade-record.json"
        held = directory / "displaced" / (relative.replace("/", "_") + ".unjournaled")
        held.parent.mkdir()
        held.write_bytes(b"newer editor save\r\n")
        before = self.snapshot(self.root, skip=())
        record = {"version": 2, "entries": [{"path": relative, "backup": f"files/{relative}"}]}
        for status in ("applying", "rolled-back"):
            journal.write_text(json.dumps({**record, "status": status}), encoding="utf-8")
            expected = {**before, journal.relative_to(self.root).as_posix(): hashlib.sha256(journal.read_bytes()).hexdigest()}
            for flags in ((), ("--dry-run",)):
                with self.subTest(status=status, flags=flags):
                    code, output = self.run_engine(self.root, "--recover", *flags)
                    self.assertEqual(code, 1, output)
                    self.assertIn(held.name, output)
                    self.assertNotIn("Rolled back:", output)
                    after = self.snapshot(self.root, skip=())
                    after.pop(f"{directory.parent.relative_to(self.root).as_posix()}/.lock", None)
                    self.assertEqual(after, expected)

    def test_recovery_preserves_unjournaled_file_beside_journal(self):
        relative = MANAGED[0]
        directory = self.root / ".git/software-factory-upgrade-backups/interrupted"
        backup = directory / "files" / relative
        backup.parent.mkdir(parents=True)
        backup.write_bytes((self.root / relative).read_bytes())
        journal = directory / upgrade.RECORD_NAME
        record = {"version": 2, "status": "applying", "entries": [{"path": relative, "backup": f"files/{relative}"}]}
        journal.write_text(json.dumps(record), encoding="utf-8")
        journal_bytes = journal.read_bytes()
        held = directory / "unjournaled-save.txt"
        held_bytes = b"newer editor save\r\n"
        held.write_bytes(held_bytes)

        for flags in (("--dry-run",), ()):
            with self.subTest(flags=flags):
                code, output = self.run_engine(self.root, "--recover", *flags)
                self.assertEqual(code, 1, output)
                self.assertIn(f"at {upgrade._extended_path(str(held))}\n", output)
                self.assertEqual(held.read_bytes(), held_bytes)
                self.assertEqual(journal.read_bytes(), journal_bytes)

        held.rename(self.base / held.name)
        code, output = self.run_engine(self.root, "--recover", "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertEqual(journal.read_bytes(), journal_bytes)
        code, output = self.run_engine(self.root, "--recover")
        self.assertEqual(code, 0, output)
        self.assertEqual(json.loads(journal.read_bytes())["status"], "rolled-back")

    def test_recovery_reports_missing_journal_and_staging_remnant(self):
        directory = self.root / ".git/software-factory-upgrade-backups/interrupted"
        unjournaled = directory / "files/unjournaled.txt"
        unjournaled.parent.mkdir(parents=True)
        unjournaled.write_bytes(b"unjournaled backup bytes")
        temp = (self.root / MANAGED[0]).with_name(".sf-upgrade-unjournaled")
        temp.write_bytes(b"unresolved staged bytes")
        code, output = self.run_engine(self.root, "--recover", "--dry-run")
        self.assertEqual(code, 1, output)
        self.assertIn("interrupted\\upgrade-record.json" if os.name == "nt" else "interrupted/upgrade-record.json", output)
        self.assertIn(str(temp), output)
        self.assertIn(unjournaled.name, output)
        self.assertEqual(unjournaled.read_bytes(), b"unjournaled backup bytes")
        self.assertEqual(temp.read_bytes(), b"unresolved staged bytes")

    def test_recovery_preserves_a_file_created_after_interruption(self):
        relative = MANAGED[2]
        path = self.root / relative
        path.unlink()
        with mock.patch.object(upgrade, "_restore", side_effect=OSError("interrupted")), self.fail_on(relative):
            self.assertEqual(self.run_upgrade(self.root)[0], 1)
        path.write_bytes(b"new user file\r\n")
        expected = hashlib.sha256(path.read_bytes()).hexdigest()

        code, output = self.run_upgrade(self.root, "--recover")

        self.assertTrue(path.is_file(), output)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected)
        self.assertEqual(code, 1, output)
        self.assertIn(f"recovery conflict: {relative}", output)
        self.assertEqual((self.root / MANAGED[0]).read_bytes(), f"old {OLD_VERSION} {MANAGED[0]}\n".encode())
        self.assertEqual((self.root / PREFERENCES).read_bytes(), self.preferences)

    def test_edit_while_staging_replacement_aborts_without_overwriting(self):
        relative = MANAGED[1]
        path = self.root / relative
        original = path.read_bytes()
        wanted = self.source(relative)
        edited = b"user edit during staging\r\n"
        write = installer._write_all

        def edit_after_staging(fd, data):
            write(fd, data)
            if data == wanted:
                path.write_bytes(edited)

        with mock.patch.object(installer, "_write_all", side_effect=edit_after_staging):
            code, output = self.run_upgrade(self.root)

        self.assertEqual(path.read_bytes(), edited)
        self.assertEqual(code, 1, output)
        self.assertIn(f"{relative} changed", output)
        self.assertEqual(self.readiness.calls, [])
        (backup,) = self.backups(self.root)
        self.assertEqual((backup / "files" / relative).read_bytes(), original)
        self.assertEqual(self.snapshot(self.root), {**self.before, relative: hashlib.sha256(edited).hexdigest()})

    def test_external_atomic_save_at_publication_is_preserved(self):
        relative = MANAGED[1]
        path = self.root / relative
        original = path.read_bytes()
        edited = b"external editor atomic save\r\n"
        rename, replace = os.rename, os.replace
        saved = []

        def editor_then_move(move, source, destination):
            if not saved and upgrade._extended_path(str(path)) in (source, destination):
                subprocess.run(
                    [sys.executable, "-c", "import os, sys; from pathlib import Path; "
                     "path = Path(sys.argv[1]); temp = path.with_suffix('.editor-tmp'); "
                     "temp.write_bytes(bytes.fromhex(sys.argv[2])); os.replace(temp, path)",
                     str(path), edited.hex()], check=True, timeout=30,
                )
                saved.append(hashlib.sha256(path.read_bytes()).hexdigest())
            return move(source, destination)

        with mock.patch.object(os, "rename", side_effect=lambda *args: editor_then_move(rename, *args)), \
             mock.patch.object(os, "replace", side_effect=lambda *args: editor_then_move(replace, *args)):
            code, output = self.run_upgrade(self.root)

        self.assertEqual(saved, [hashlib.sha256(edited).hexdigest()])
        self.assertEqual(path.read_bytes(), edited, output)
        self.assertEqual(code, 1, output)
        self.assertIn(f"{relative} changed", output)
        self.assertNotIn("Upgraded ", output)
        self.assertEqual(self.readiness.calls, [])
        (backup,) = self.backups(self.root)
        self.assertEqual((backup / "files" / relative).read_bytes(), original)
        self.assertEqual(self.snapshot(self.root), {**self.before, relative: saved[0]})

    def test_file_appearing_after_displacement_keeps_both_versions(self):
        relative = MANAGED[1]
        path = self.root / relative
        original = path.read_bytes()
        edited = b"edit while the destination is vacant\r\n"
        publish = upgrade._publish_exclusive

        def editor_then_publish(source, destination):
            if destination == upgrade._extended_path(str(path)) and not path.exists():
                path.write_bytes(edited)
            return publish(source, destination)

        with mock.patch.object(upgrade, "_publish_exclusive", side_effect=editor_then_publish):
            code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 1, output)
        self.assertIn("rollback did not complete", output)
        (backup,) = self.backups(self.root)
        record = json.loads((backup / "upgrade-record.json").read_bytes())
        entry = next(item for item in record["entries"] if item["path"] == relative)
        self.assertIn(entry["conflict"], output)
        self.assertEqual(Path(entry["conflict"]).read_bytes(), original)
        self.assertEqual(path.read_bytes(), edited)
        code, output = self.run_upgrade(self.root, "--recover")
        self.assertEqual(code, 1, output)
        self.assertIn(entry["conflict"], output)
        self.assertEqual(path.read_bytes(), edited)
        self.assertEqual(Path(entry["conflict"]).read_bytes(), original)

    def test_interrupted_recovery_removes_only_the_owned_unchanged_addition(self):
        owned, replaced, edited = MANAGED[:3]
        (self.root / owned).unlink()
        (self.root / replaced).unlink()
        with mock.patch.object(upgrade, "_restore", side_effect=OSError("interrupted")), self.fail_on(MANAGED[3]):
            self.assertEqual(self.run_upgrade(self.root)[0], 1)
        equivalent = self.root / "equivalent"
        equivalent.write_bytes(self.source(replaced))
        os.replace(equivalent, self.root / replaced)
        newer = b"edit after interruption\r\n"
        (self.root / edited).write_bytes(newer)

        code, output = self.run_upgrade(self.root, "--recover")

        self.assertEqual(code, 1, output)
        self.assertFalse((self.root / owned).exists(), output)
        self.assertEqual((self.root / replaced).read_bytes(), self.source(replaced))
        self.assertEqual((self.root / edited).read_bytes(), newer)
        for relative in (replaced, edited):
            self.assertIn(f"recovery conflict: {relative}", output)

    def test_active_upgrade_prevents_concurrent_recovery(self):
        def try_recovery(relative):
            if relative == MANAGED[1]:
                code, output = self.run_upgrade(self.root, "--recover")
                self.assertEqual(code, 1, output)
                self.assertIn("upgrade lock is unavailable", output)
                self.assertEqual((self.root / MANAGED[0]).read_bytes(), self.source(MANAGED[0]))

        with mock.patch.object(upgrade, "_before_apply", side_effect=try_recovery):
            code, output = self.run_upgrade(self.root)
        self.assertEqual(code, 0, output)


class WorkspaceUpgradeTests(UpgradeCase):
    def setUp(self):
        super().setUp()
        self.root = self.make_workspace()
        self.install_old(self.root, workspace=True)
        self.preferences = self.write_preferences(self.root)
        self.children = [self.root / "services/api", self.root / "clients/web"]

    def child_state(self):
        return {str(path): self.snapshot(path, skip=()) for path in self.children}

    def test_side_by_side_install_preserves_original_workspace_and_child_history(self):
        profile = self.root / ".github/agents/local-review.agent.md"
        profile.write_bytes(b"custom local agent\r\n")
        (self.children[0] / "tracked.txt").write_bytes(b"uncommitted change\r\n")
        before = self.snapshot(self.root, skip=())
        code, output = self.run_engine(self.root)
        self.assertEqual(code, 2, output)

        new = self.base / "new-workspace"
        new.mkdir()
        self.spec_kit(new)
        for child in self.children:
            copy = new / child.relative_to(self.root)
            shutil.copytree(child, copy)
            self.assertEqual(self.git("rev-parse", "HEAD", cwd=copy).stdout,
                             self.git("rev-parse", "HEAD", cwd=child).stdout)
            self.assertEqual(self.snapshot(copy, skip=()), self.snapshot(child, skip=()))
        stream = io.StringIO()
        code = installer.main(
            ["--target", str(new), "--workspace"], runner=self.runner, environment={"PATH": ""},
            which=specify_on_path, stdout=stream, readiness_runner=self.readiness,
        )
        self.assertEqual(code, 0, stream.getvalue())
        self.assertEqual(json.loads((new / MANIFEST).read_bytes())["source_revision"], BUNDLED_VERSION)
        for relative in (PREFERENCES, profile.relative_to(self.root)):
            self.assertFalse((new / relative).exists())
            shutil.copyfile(self.root / relative, new / relative)
            self.assertEqual((new / relative).read_bytes(), (self.root / relative).read_bytes())
        for child in self.children:
            self.assertEqual(self.snapshot(new / child.relative_to(self.root), skip=()), self.snapshot(child, skip=()))
        self.assertEqual(self.snapshot(self.root, skip=()), before)

    def move_workspace_to_windows_length(self, longest_path_length):
        longest_relative = max(len(relative) for relative in (*WORKSPACE_MANAGED, MANIFEST))
        parent = self.base / ("x" * (longest_path_length - len(str(self.root)) - longest_relative - 2))
        parent.mkdir()
        short = self.root
        short.rename(parent / "workspace")
        self.root = parent / "workspace"
        self.addCleanup(os.rename, upgrade._extended_path(str(self.root)), str(short))
        self.assertEqual(max(len(str(self.root / relative)) for relative in (*WORKSPACE_MANAGED, MANIFEST)), longest_path_length)

    @unittest.skipUnless(os.name == "nt", "Windows legacy path limit")
    def test_upgrade_stages_and_publishes_beyond_windows_legacy_limit(self):
        self.move_workspace_to_windows_length(249)
        self.assertGreaterEqual(max(len(str((self.root / relative).parent)) + len("/.sf-upgrade-") + 32
                                    for relative in (*WORKSPACE_MANAGED, MANIFEST)), 260)
        base, problem = upgrade._backup_base(str(self.root), installer._scrubbed(self.runner))
        self.assertIsNone(problem)
        self.addCleanup(lambda: shutil.rmtree(base, ignore_errors=True))
        originals = {relative: (self.root / relative).read_bytes() for relative in (*WORKSPACE_MANAGED, MANIFEST)}

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        (backup,) = (path for path in Path(base).iterdir() if path.is_dir())
        for relative, original in originals.items():
            self.assertEqual((backup / "files" / relative).read_bytes(), original)
        for relative in WORKSPACE_MANAGED:
            self.assertEqual((self.root / relative).read_bytes(), self.source(relative))

    @unittest.skipUnless(os.name == "nt", "Windows legacy path limit")
    def test_upgrade_refuses_unsupported_windows_destination_before_writing(self):
        self.move_workspace_to_windows_length(265)
        extended = Path(upgrade._extended_path(str(self.root)))
        before = self.snapshot(extended, skip=())

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 2, output)
        self.assertIn("exceeds the supported length", output)
        self.assertEqual(self.snapshot(extended, skip=()), before)
        self.assertFalse((extended / ".factory" / "upgrade-backups").exists())

    def test_long_nested_backup_paths_preserve_originals(self):
        parent = self.base / ("nested-project-directory-" * 3)
        parent.mkdir()
        self.root.rename(parent / "workspace")
        self.root = parent / "workspace"
        self.children = [self.root / "services/api", self.root / "clients/web"]
        originals = {relative: (self.root / relative).read_bytes() for relative in (*WORKSPACE_MANAGED, MANIFEST)}
        children = self.child_state()
        base, problem = upgrade._backup_base(str(self.root), installer._scrubbed(self.runner))
        self.assertIsNone(problem)
        self.addCleanup(lambda: shutil.rmtree(base, ignore_errors=True))
        if os.name == "nt":
            self.assertTrue(base.startswith("\\\\?\\"))
            self.assertGreater(len(os.path.join(base, "x" * 70, "files", *WORKSPACE_MANAGED[0].split("/"))), 260)

        before = self.snapshot(self.root, skip=("upgrade-backups",))
        self.assertEqual(self.run_upgrade(self.root, "--dry-run")[0], 0)
        self.assertEqual(self.snapshot(self.root, skip=("upgrade-backups",)), before)
        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        (backup,) = (path for path in Path(base).iterdir() if path.is_dir())
        for relative, original in originals.items():
            self.assertEqual((backup / "files" / relative).read_bytes(), original)
        self.assertEqual(self.child_state(), children)
        self.assertEqual((self.root / PREFERENCES).read_bytes(), self.preferences)

    def test_partial_backup_failure_preserves_workspace_and_children(self):
        before = self.snapshot(self.root, skip=("upgrade-backups",))
        children = self.child_state()
        create = installer._create_exclusive
        calls = []

        def fail_after_one(path, data):
            calls.append(path)
            if len(calls) == 2:
                raise OSError("simulated backup failure")
            return create(path, data)

        with mock.patch.object(installer, "_create_exclusive", side_effect=fail_after_one):
            code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 1, output)
        self.assertIn("backup could not be written", output)
        self.assertEqual(len(calls), 2)
        self.assertTrue(Path(calls[0]).is_file())
        self.assertEqual(self.snapshot(self.root, skip=("upgrade-backups",)), before)
        self.assertEqual(self.child_state(), children)
        self.assertEqual((self.root / PREFERENCES).read_bytes(), self.preferences)
        self.assertEqual(self.readiness.calls, [])

    def test_failed_upgrade_preserves_children_and_preferences_after_writing(self):
        before = self.snapshot(self.root, skip=("upgrade-backups",))
        children = self.child_state()

        def fail_at_manifest(relative):
            if relative == MANIFEST:
                self.assertEqual((self.root / WORKSPACE_MANAGED[0]).read_bytes(), self.source(WORKSPACE_MANAGED[0]))
                raise OSError("simulated failure after managed writes")

        with mock.patch.object(upgrade, "_before_apply", side_effect=fail_at_manifest):
            code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 1, output)
        self.assertIn("Rolled back", output)
        self.assertEqual(self.snapshot(self.root, skip=("upgrade-backups",)), before)
        self.assertEqual(self.child_state(), children)
        self.assertEqual((self.root / PREFERENCES).read_bytes(), self.preferences)

    def test_workspace_upgrade_preserves_index_models_and_child_repositories(self):
        index = (self.root / WORKSPACE_INDEX).read_bytes()
        children = self.child_state()

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        self.assertIn("Mode: Gitless workspace", output)
        for relative in WORKSPACE_MANAGED:
            self.assertEqual((self.root / relative).read_bytes(), self.source(relative))
        self.assertEqual((self.root / WORKSPACE_INDEX).read_bytes(), index)
        self.assertEqual((self.root / PREFERENCES).read_bytes(), self.preferences)
        self.assertEqual(self.child_state(), children)
        self.assertFalse((self.root / ".git").exists())
        manifest = json.loads((self.root / MANIFEST).read_text(encoding="utf-8"))
        self.assertEqual(manifest["files"][WORKSPACE_INDEX], installer.fingerprint(index))
        self.assertEqual(set(manifest["files"]), {*WORKSPACE_MANAGED, WORKSPACE_INDEX})
        self.assertEqual(self.readiness.calls, [str(self.root)])
        self.assertIn(f"{WORKSPACE_INDEX}: never modified", output)

    def test_workspace_dry_run_and_customization_gate(self):
        before = self.snapshot(self.root)
        self.assertEqual(self.run_upgrade(self.root, "--dry-run")[0], 0)
        self.assertEqual(self.snapshot(self.root), before)

        (self.root / WORKSPACE_MANAGED[0]).write_text("custom\n", encoding="utf-8")
        before = self.snapshot(self.root)
        code, output = self.run_upgrade(self.root)
        self.assertEqual(code, 1, output)
        self.assertEqual(self.snapshot(self.root), before)

    def test_a_changed_workspace_index_is_left_alone_and_not_re_recorded(self):
        (self.root / WORKSPACE_INDEX).write_text('{"version": 1, "repositories": ["only/one"]}\n', encoding="utf-8")
        changed = (self.root / WORKSPACE_INDEX).read_bytes()
        recorded = json.loads((self.root / MANIFEST).read_text(encoding="utf-8"))["files"][WORKSPACE_INDEX]

        code, output = self.run_upgrade(self.root)

        self.assertEqual(code, 0, output)
        self.assertEqual((self.root / WORKSPACE_INDEX).read_bytes(), changed)
        self.assertEqual(json.loads((self.root / MANIFEST).read_text(encoding="utf-8"))["files"][WORKSPACE_INDEX], recorded)

    def test_missing_workspace_index_is_refused(self):
        (self.root / WORKSPACE_INDEX).unlink()
        before = self.snapshot(self.root)
        code, output = self.run_upgrade(self.root)
        self.assertEqual(code, 2, output)
        self.assertEqual(self.snapshot(self.root), before)


class StubReadiness:
    def __init__(self, stdout, returncode=0, error=None):
        self.stdout, self.returncode, self.error, self.calls = stdout, returncode, error, 0

    def __call__(self, target, environment):
        self.calls += 1
        if self.error:
            raise self.error
        return subprocess.CompletedProcess([], self.returncode, self.stdout, "")


LIMITED = (
    "[PASS] tool-specify: ok\n[NOT VERIFIED] tool-copilot: not found\n"
    "[PASS] specialist-profiles: five specialist profiles and skill are valid\n"
    "[PASS] install-manifest: 9 managed files match the install manifest\n"
    "[NOT VERIFIED] unverifiable: authentication, live dispatch, effective sandbox enforcement\n"
    "    expected: confirmation in a live session\n"
    "Verdict: ready with limitations\nLimitations: authentication, live dispatch, effective sandbox enforcement\n"
)


def not_ready(*lines):
    return "\n".join(lines) + "\nVerdict: not ready\n"


class ReadinessVerificationTests(UpgradeCase):
    """A failed check of the files this upgrade wrote rolls it back; other outcomes do not."""

    def setUp(self):
        super().setUp()
        self.root = self.make_repo()
        self.install_old(self.root)
        self.preferences = self.write_preferences(self.root)
        self.before = self.snapshot(self.root)

    def state(self):
        return {p: h for p, h in self.snapshot(self.root).items() if not p.startswith(".factory/upgrade-backups/")}

    def record_status(self):
        (backup,) = self.backups(self.root)
        return json.loads((backup / "upgrade-record.json").read_text(encoding="utf-8"))["status"]

    def assert_rolled_back(self, code, output):
        self.assertEqual(code, 1, output)
        self.assertIn("Post-upgrade verification FAILED", output)
        self.assertIn("Rolled back", output)
        self.assertEqual(self.state(), self.before)
        self.assertEqual(self.record_status(), "rolled-back")
        self.assertEqual(json.loads((self.root / MANIFEST).read_text(encoding="utf-8"))["source_revision"], OLD_VERSION)

    def assert_kept(self, code, output, expected_code):
        self.assertEqual(code, expected_code, output)
        self.assertNotIn("Rolled back", output)
        for relative in MANAGED:
            self.assertEqual((self.root / relative).read_bytes(), self.source(relative))
        self.assertEqual(self.record_status(), "complete")

    def test_ready_with_limitations_is_never_rolled_back(self):
        code, output = self.run_upgrade(self.root, readiness_runner=StubReadiness(LIMITED, 0))
        self.assert_kept(code, output, 0)
        self.assertEqual((self.root / PREFERENCES).read_bytes(), self.preferences)

    def test_failed_manifest_integrity_check_rolls_back_to_the_previous_files(self):
        report = not_ready(
            "[PASS] tool-specify: ok",
            f"[FAIL] install-manifest: {MANAGED[0]}: differs from the installed fingerprint",
        )
        code, output = self.run_upgrade(self.root, readiness_runner=StubReadiness(report, 1))
        self.assert_rolled_back(code, output)
        self.assertIn(f"install-manifest: {MANAGED[0]}", output)

    def test_failed_profile_validation_rolls_back(self):
        report = not_ready(f"[FAIL] specialist-profiles: {MANAGED[4]}: invalid")
        code, output = self.run_upgrade(self.root, readiness_runner=StubReadiness(report, 1))
        self.assert_rolled_back(code, output)

    def test_invalid_manifest_finding_rolls_back(self):
        report = not_ready(f"[FAIL] install-manifest: {MANIFEST}: not a valid install manifest")
        code, output = self.run_upgrade(self.root, readiness_runner=StubReadiness(report, 1))
        self.assert_rolled_back(code, output)

    def test_unrelated_failures_keep_the_upgrade_and_say_so(self):
        report = not_ready(
            "[FAIL] tool-specify: not found", "[FAIL] speckit-config: missing",
            "[FAIL] interactive-hooks: broken", "[FAIL] git-state: dirty",
        )
        code, output = self.run_upgrade(self.root, readiness_runner=StubReadiness(report, 1))
        self.assert_kept(code, output, 3)
        self.assertIn("unrelated to the files this upgrade wrote", output)

    def test_report_without_a_verdict_cannot_verify_but_keeps_the_upgrade(self):
        code, output = self.run_upgrade(self.root, readiness_runner=StubReadiness("Traceback...\n", 1))
        self.assert_kept(code, output, 3)
        self.assertIn("could not be verified", output)

    def test_readiness_that_cannot_run_keeps_the_verified_upgrade_and_says_so(self):
        runner = StubReadiness("", error=subprocess.TimeoutExpired("readiness", 1))
        code, output = self.run_upgrade(self.root, readiness_runner=runner)
        self.assert_kept(code, output, 3)
        self.assertIn("could not run", output)
        self.assertIn("byte-for-byte", output)

    def test_failed_rollback_leaves_an_interrupted_record_that_recover_restores(self):
        report = not_ready(f"[FAIL] install-manifest: {MANAGED[0]}: differs from the installed fingerprint")
        with mock.patch.object(upgrade, "_restore", side_effect=OSError("disk error")):
            code, output = self.run_upgrade(self.root, readiness_runner=StubReadiness(report, 1))
        self.assertEqual(code, 1, output)
        self.assertIn("rollback did not complete", output)
        self.assertEqual(self.record_status(), "applying")
        self.assertNotEqual(self.state(), self.before)

        self.assertEqual(self.run_upgrade(self.root)[0], 2)
        code, output = self.run_upgrade(self.root, "--recover")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.state(), self.before)

    def test_rollback_that_does_not_match_the_backup_is_not_reported_as_success(self):
        report = not_ready(f"[FAIL] install-manifest: {MANAGED[0]}: differs from the installed fingerprint")
        real_restore = upgrade._restore

        def restore_and_corrupt(root, directory, record):
            real_restore(root, directory, record)
            (Path(root) / MANAGED[1]).write_text("corrupted after restore\n", encoding="utf-8")

        with mock.patch.object(upgrade, "_restore", restore_and_corrupt):
            code, output = self.run_upgrade(self.root, readiness_runner=StubReadiness(report, 1))
        self.assertEqual(code, 1, output)
        self.assertNotIn("Rolled back: every file", output)
        self.assertIn("does not match its backup", output)
        self.assertEqual(self.record_status(), "applying")

    def test_real_readiness_failure_preserves_an_edit_to_a_written_file(self):
        relative = MANAGED[0]
        edited = b"user edit before readiness\r\n"

        def tamper_then_check(target, environment):
            (Path(target) / relative).write_bytes(edited)
            return installer._run_readiness(target, dict(os.environ))

        code, output = self.run_upgrade(self.root, readiness_runner=tamper_then_check)

        self.assertEqual(code, 1, output)
        self.assertIn("Post-upgrade verification FAILED", output)
        self.assertIn("differs from the installed fingerprint", output)
        self.assertIn(f"recovery conflict: {relative}", output)
        self.assertEqual(self.state(), {**self.before, relative: hashlib.sha256(edited).hexdigest()})
        self.assertEqual(self.record_status(), "applying")

    def test_real_readiness_passes_on_an_untampered_upgrade_and_keeps_it(self):
        def real(target, environment):
            return installer._run_readiness(target, dict(os.environ))

        code, output = self.run_upgrade(self.root, readiness_runner=real)
        self.assertIn(code, (0, 3), output)
        self.assertNotIn("Rolled back", output)
        self.assertNotIn("Post-upgrade verification FAILED", output)
        for relative in MANAGED:
            self.assertEqual((self.root / relative).read_bytes(), self.source(relative))

    def test_workspace_index_drift_alone_does_not_roll_back(self):
        workspace = self.make_workspace()
        self.install_old(workspace, workspace=True)
        before = self.snapshot(workspace)
        report = not_ready(f"[FAIL] install-manifest: {WORKSPACE_INDEX}: differs from the installed fingerprint")
        code, output = self.run_upgrade(workspace, readiness_runner=StubReadiness(report, 1))
        self.assertEqual(code, 3, output)
        self.assertNotIn("Rolled back", output)
        self.assertNotEqual(self.snapshot(workspace), before)

    def test_workspace_managed_file_failure_rolls_back_and_preserves_children(self):
        workspace = self.make_workspace()
        self.install_old(workspace, workspace=True)
        self.write_preferences(workspace)
        before = self.snapshot(workspace)
        children = {p: self.snapshot(workspace / p, skip=()) for p in ("services/api", "clients/web")}
        report = not_ready(f"[FAIL] specialist-profiles: {MANAGED[0]}: invalid")
        code, output = self.run_upgrade(workspace, readiness_runner=StubReadiness(report, 1))
        self.assertEqual(code, 1, output)
        self.assertIn("Rolled back", output)
        after = {p: h for p, h in self.snapshot(workspace).items() if not p.startswith(".factory/upgrade-backups/")}
        self.assertEqual(after, {p: h for p, h in before.items() if not p.startswith(".factory/upgrade-backups/")})
        self.assertEqual({p: self.snapshot(workspace / p, skip=()) for p in children}, children)


class FakeEngine:
    """Stands in for the engine subprocess and records each invocation."""

    def __init__(self, dry=(0, "Would check and restore eligible files.\n"), real=(0, "Rolled back.\n")):
        self.dry = dry
        self.real = real
        self.calls = []

    def __call__(self, arguments, cwd, environment):
        arguments = list(arguments)
        self.calls.append(arguments)
        assert Path(arguments[2]) == bundle.asset_root() / "scripts" / "upgrade_factory.py"
        status, text = self.dry if "--dry-run" in arguments else self.real
        if callable(status):
            status, text = status(arguments)
        return subprocess.CompletedProcess(arguments, status, text, "")

    def dry_calls(self):
        return [c for c in self.calls if "--dry-run" in c]

    def real_calls(self):
        return [c for c in self.calls if "--dry-run" not in c]


class UpgradeCliTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.target = Path(os.path.realpath(temporary.name))
        self.output = io.StringIO()
        self.prompts = []

    def run_cli(self, engine, *argv, answers=(), interactive=True):
        pending = list(answers)

        def ask(prompt):
            self.prompts.append(prompt)
            if not pending:
                raise AssertionError(f"unexpected prompt: {prompt}")
            return pending.pop(0)

        code = cli.main(
            list(argv), stdout=self.output, environment={"PATH": "", "FACTORY_X": "1", "PYTHONPATH": "p"},
            script_runner=engine, input_fn=ask, interactive=interactive, cwd=str(self.target),
        )
        self.assertEqual(pending, [], "scripted answers were not all consumed")
        return code

    def test_the_upgrade_command_still_exists(self):
        self.assertEqual(list(cli._build_parser()._subparsers._group_actions[0].choices), ["init", "update", "project-update", "upgrade", "refresh"])

    def test_recovery_dry_run_runs_only_the_engine_preview_and_never_asks(self):
        engine = FakeEngine()
        self.assertEqual(self.run_cli(engine, "upgrade", "--recover", "--dry-run"), 0)
        self.assertEqual(len(engine.dry_calls()), 1)
        self.assertEqual(engine.real_calls(), [])
        self.assertEqual(self.prompts, [])
        self.assertIn("Preview only: nothing was changed", self.output.getvalue())
        call = engine.calls[0]
        self.assertEqual(call[call.index("--target") + 1], str(self.target))

    def test_automatic_upgrade_does_not_dispatch_or_prompt(self):
        for flags, interactive in (
            ((), True), ((), False), (("--dry-run",), True), (("--non-interactive",), False),
            (("--non-interactive", "--yes", "--replace", MANAGED[0]), False),
        ):
            with self.subTest(flags=flags, interactive=interactive):
                engine = FakeEngine()
                self.output = io.StringIO()
                self.assertEqual(self.run_cli(engine, "upgrade", *flags, interactive=interactive), 2)
                self.assertEqual(engine.calls, [])
                self.assertIn("To update, run `specfactory update`", self.output.getvalue())
        self.assertEqual(self.prompts, [])

    def test_recovery_conflict_preview_is_returned_without_applying(self):
        for flags in (("--dry-run",), ("--non-interactive", "--yes"), ()):
            with self.subTest(flags=flags):
                engine = FakeEngine(dry=(1, "Recovery conflict: unresolved material at displaced/save\n"))
                self.output = io.StringIO()
                self.assertEqual(self.run_cli(engine, "upgrade", "--recover", *flags), 1)
                self.assertEqual(engine.real_calls(), [])
                self.assertIn("displaced/save", self.output.getvalue())
                self.assertEqual(self.prompts, [])

    def test_recover_requires_consent(self):
        engine = FakeEngine(dry=(0, "Would restore 3 file(s).\n"))
        self.assertEqual(self.run_cli(engine, "upgrade", "--recover", answers=["n"]), 2)
        self.assertEqual(engine.real_calls(), [])
        engine = FakeEngine(dry=(0, "Would restore 3 file(s).\n"))
        self.assertEqual(self.run_cli(engine, "upgrade", "--recover", answers=["y"]), 0)
        self.assertIn("--recover", engine.real_calls()[0])

    def test_conflicting_flags_are_rejected(self):
        engine = FakeEngine()
        import contextlib

        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.run_cli(engine, "upgrade", "--yes"), 2)
            self.assertEqual(self.run_cli(engine, "upgrade", "--non-interactive", "--yes", "--dry-run"), 2)
        self.assertEqual(engine.calls, [])


if __name__ == "__main__":
    unittest.main()
