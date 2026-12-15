"""Disposable refresh acceptance cases; never operates on a real project."""

import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from specfactory import bundle, cli, refresh


def snapshot(root):
    return {
        p.relative_to(root).as_posix(): p.read_bytes() if p.is_file() else None
        for p in root.rglob("*")
    }


class RefreshWorkflow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(os.path.realpath(self.tmp.name))
        self.installer = bundle.load_script("install_factory")
        self.readiness = bundle.load_script("check_factory_readiness")
        self.assets = self.installer._read_source_files("both")
        self.manifest = self.readiness.MANIFEST_PATH
        self.git(self.root, "init", "-q")

    def git(self, root, *args):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_OPTIONAL_LOCKS="0")
        for name in self.installer.SCRUBBED_GIT_VARIABLES:
            env.pop(name, None)
        subprocess.run(["git", "-C", str(root), *args], env=env, check=True,
                       capture_output=True, timeout=30)

    def put(self, path, data):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

    def seed(self, contents):
        for path, data in contents.items():
            self.put(path, data)
        self.put(self.manifest, self.installer._manifest_bytes(
            "older", {p: self.readiness.fingerprint(data) for p, data in contents.items()}))

    def run_refresh(self, *answers, workspace=False, interactive=True, dry_run=False):
        output = io.StringIO()
        prompts = []
        iterator = iter(answers)

        def answer(prompt):
            prompts.append(prompt)
            try:
                result = next(iterator)
                return result() if callable(result) else result
            except StopIteration:
                raise EOFError from None

        with mock.patch.object(self.installer, "_read_source_files", return_value=self.assets):
            code = cli.main(["refresh"] + (["--workspace"] if workspace else []) +
                            (["--dry-run"] if dry_run else []),
                            cwd=str(self.root), stdout=output, input_fn=answer,
                            interactive=interactive)
        return code, output.getvalue(), prompts

    def test_recorded_updates_ignore_uninstalled_assets(self):
        packaged = dict(self.assets)
        old = {path: b"old managed content\n" for path in packaged}
        self.seed(old)
        new_skill = ".github/skills/fixture-new/SKILL.md"
        self.assets[new_skill] = b"---\nname: fixture\n---\n"
        before = snapshot(self.root)
        code, output, prompts = self.run_refresh("n")
        self.assertNotEqual(code, 0)
        self.assertEqual(output.count("[outdated]"), len(old))
        self.assertNotIn(new_skill, output)
        self.assertEqual(len(prompts), 1)
        self.assertEqual(snapshot(self.root), before)
        code, output, prompts = self.run_refresh("y")
        self.assertEqual(code, 0, output)
        self.assertEqual(len(prompts), 1)
        for path, data in packaged.items():
            self.assertEqual((self.root / path).read_bytes(), data)
        self.assertFalse((self.root / new_skill).exists())
        self.assertIn("Backup", output)
        backups = list((self.root / ".factory/refresh-backups").glob("*"))
        self.assertEqual(len(backups), 1)
        for path, data in old.items():
            self.assertEqual((backups[0] / path).read_bytes(), data)
        self.assertEqual((backups[0] / self.manifest).read_bytes(), before[self.manifest])
        manifest = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(manifest["files"], {p: self.readiness.fingerprint(d) for p, d in packaged.items()})

    def test_refresh_updates_only_recorded_providers_and_preserves_history_and_customization(self):
        copilot = self.installer._read_source_files("copilot")
        claude = self.installer._read_source_files("claude")
        historical = "scripts/formerly-managed.py"
        old = {path: b"old managed content\n" for path in copilot}
        old[historical] = b"retired asset\n"
        self.seed(old)

        code, output, _ = self.run_refresh("y")
        self.assertEqual(code, 0, output)
        for path, data in copilot.items():
            self.assertEqual((self.root / path).read_bytes(), data)
        claude_assets = {path for path in claude if path.startswith(".claude/")}
        self.assertFalse(any((self.root / path).exists() for path in claude_assets))
        manifest = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(manifest["files"][historical], self.readiness.fingerprint(old[historical]))
        self.assertFalse(claude_assets.intersection(manifest["files"]))

        customized = next(iter(claude_assets))
        self.put(customized, b"owner customization\n")
        before = snapshot(self.root)
        code, output, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn("[unknown] " + customized, output)
        self.assertEqual(snapshot(self.root), before)

    def test_refresh_then_init_adds_the_session_handoff_skill_to_an_older_install(self):
        skills = {path for path in self.assets if "factory-session-handoff" in path}
        self.assertEqual(len(skills), 2)
        self.seed({path: b"old managed content\n" for path in self.assets if path not in skills})

        def check():
            # The refreshed scripts in the target, as the owner would run them.
            with mock.patch.dict(sys.modules):
                sys.modules.pop("validate_specialist_profiles", None)
                installed = runpy.run_path(str(self.root / "scripts/check_factory_readiness.py"))
                return (installed["check_install_manifest"](self.root, installed["default_runner"]),
                        installed["check_profiles"](self.root))

        code, output, _ = self.run_refresh("y")
        self.assertEqual(code, 0, output)
        self.assertFalse(any((self.root / path).exists() for path in skills))
        recorded = json.loads((self.root / self.manifest).read_text())["files"]
        self.assertFalse(skills.intersection(recorded))
        for result in check():
            self.assertNotEqual(result.status, self.readiness.FAIL, result.finding)

        output = io.StringIO()
        with mock.patch.object(self.installer, "_spec_kit_refusal", return_value=None):
            code = self.installer.main(
                ["--target", str(self.root), "--provider", "both"], stdout=output,
                readiness_runner=lambda *args: subprocess.CompletedProcess(args, 0, "ready\n", ""),
            )
        self.assertEqual(code, 0, output.getvalue())
        for path, data in self.assets.items():
            self.assertEqual((self.root / path).read_bytes(), data)
        recorded = json.loads((self.root / self.manifest).read_text())["files"]
        self.assertEqual(recorded, {p: self.readiness.fingerprint(d) for p, d in self.assets.items()})
        for result in check():
            self.assertEqual(result.status, self.readiness.PASS, result.finding)

    def test_fresh_repeat_and_unknown(self):
        with mock.patch.object(self.installer, "_spec_kit_refusal", return_value=None):
            output = io.StringIO()
            result = self.installer.main(
                ["--target", str(self.root)], stdout=output,
                readiness_runner=lambda *args: subprocess.CompletedProcess(args, 0, "ready\n", ""),
            )
        self.assertEqual(result, 0, output.getvalue())
        before = snapshot(self.root)
        for _ in range(2):
            code, output, prompts = self.run_refresh()
            self.assertEqual(code, 0, output)
            self.assertEqual(prompts, [])
            self.assertEqual(snapshot(self.root), before)
        path = ".github/skills/unknown/SKILL.md"
        self.assets[path] = b"package"
        self.put(path, b"personal")
        code, output, _ = self.run_refresh()
        self.assertNotEqual(code, 0)
        self.assertIn(path, output)
        self.assertEqual((self.root / path).read_bytes(), b"personal")

    def test_customized_keep_and_batch_replace(self):
        self.seed(self.assets)
        paths = list(self.assets)[:2]
        for path in paths:
            self.put(path, b"my edits\n")
        self.put(".github/agents/custom.agent.md", b"mine")
        self.put(".github/skills/custom/SKILL.md", b"mine")
        self.put(".factory/model-preferences.json", b"my preferences")
        code, out, _ = self.run_refresh("")
        self.assertEqual(code, 0, out)
        self.assertIn("-my edits", out)
        for path in paths:
            self.assertEqual((self.root / path).read_bytes(), b"my edits\n")
        code, out, prompts = self.run_refresh(",".join(paths), "y")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(prompts), 2)
        for path in paths:
            self.assertEqual((self.root / path).read_bytes(), self.assets[path])
        self.assertEqual((self.root / ".factory/model-preferences.json").read_bytes(), b"my preferences")
        self.assertEqual((self.root / ".github/agents/custom.agent.md").read_bytes(), b"mine")
        self.assertEqual((self.root / ".github/skills/custom/SKILL.md").read_bytes(), b"mine")

    def test_model_preference_preserved_and_ambiguous_requires_selection(self):
        path = ".github/agents/engineer.agent.md"
        self.seed(self.assets)
        old = b"---\nname: engineer\nmodel: my-model\n---\nold\n"
        self.put(path, old)
        manifest = json.loads((self.root / self.manifest).read_text())
        manifest["files"][path] = self.readiness.fingerprint(old)
        self.put(self.manifest, (json.dumps(manifest) + "\n").encode())
        code, out, _ = self.run_refresh("y")
        self.assertEqual(code, 0, out)
        self.assertIn(b"model: my-model", (self.root / path).read_bytes())
        self.assertIn("model", out.lower())
        # A complex YAML model is visible but is never automatically replaced.
        old = b"---\nname: engineer\nmodel: [first, second]\n---\nold\n"
        self.put(path, old)
        manifest = json.loads((self.root / self.manifest).read_text())
        manifest["files"][path] = self.readiness.fingerprint(old)
        self.put(self.manifest, (json.dumps(manifest) + "\n").encode())
        code, out, _ = self.run_refresh("")
        self.assertEqual(code, 0, out)
        self.assertIn("model: [first, second]", out)
        self.assertEqual((self.root / path).read_bytes(), old)
        code, out, _ = self.run_refresh(path, "y")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.root / path).read_bytes(), self.assets[path])
        self.assertTrue(any((backup / path).is_file() and (backup / path).read_bytes() == old
                            for backup in (self.root / ".factory/refresh-backups").iterdir()))

    def test_recorded_quoted_model_key_survives_confirmed_refresh(self):
        path = ".github/agents/engineer.agent.md"
        self.seed(self.assets)
        old = b'---\nname: engineer\n"model": my-model\n---\nold\n'
        self.put(path, old)
        document = json.loads((self.root / self.manifest).read_text())
        document["files"][path] = self.readiness.fingerprint(old)
        self.put(self.manifest, (json.dumps(document) + "\n").encode())
        code, out, prompts = self.run_refresh("y")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(prompts), 1)
        self.assertIn("model: my-model", out)
        self.assertIn(b"model: my-model", (self.root / path).read_bytes())
        backup = next((self.root / ".factory/refresh-backups").iterdir())
        self.assertEqual((backup / path).read_bytes(), old)
        document = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(document["files"][path],
                         self.readiness.fingerprint((self.root / path).read_bytes()))

    def test_packaged_model_addition_requires_opt_in_and_verified_backup(self):
        path = ".github/agents/engineer.agent.md"
        self.seed(self.assets)
        original = (self.root / path).read_bytes()
        manifest_before = (self.root / self.manifest).read_bytes()
        self.assertNotIn(b"\nmodel:", original)
        newline = b"\r\n" if original.startswith(b"---\r\n") else b"\n"
        self.assets[path] = original.replace(b"---" + newline, b"---" + newline +
                                             b"model: package-model" + newline, 1)
        before = snapshot(self.root)

        code, out, prompts = self.run_refresh(dry_run=True)
        self.assertNotEqual(code, 0)
        self.assertIn("[customized] " + path, out)
        self.assertIn("+model: package-model", out)
        self.assertIn("may change inherited preferences", out)
        self.assertIn("replacement requires selection", out)
        self.assertEqual(prompts, [])
        self.assertEqual(snapshot(self.root), before)

        code, out, prompts = self.run_refresh("")
        self.assertEqual(code, 0, out)
        self.assertIn("[keep] " + path, out)
        self.assertEqual(len(prompts), 1)
        self.assertEqual(snapshot(self.root), before)

        code, out, prompts = self.run_refresh(path, "y")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(prompts), 2)
        self.assertEqual((self.root / path).read_bytes(), self.assets[path])
        backup = next((self.root / ".factory/refresh-backups").iterdir())
        self.assertEqual((backup / path).read_bytes(), original)
        self.assertEqual((backup / self.manifest).read_bytes(), manifest_before)
        document = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(document["files"][path], self.readiness.fingerprint(self.assets[path]))

    def test_ambiguous_packaged_model_requires_explicit_selection(self):
        path = ".github/agents/engineer.agent.md"
        self.seed(self.assets)
        original = (self.root / path).read_bytes()
        newline = b"\r\n" if original.startswith(b"---\r\n") else b"\n"
        setting = b'"mo\\u0064el": package-model'
        self.assets[path] = original.replace(b"---" + newline, b"---" + newline + setting + newline, 1)
        before = snapshot(self.root)

        code, out, _ = self.run_refresh("")
        self.assertEqual(code, 0, out)
        self.assertIn("[customized] " + path, out)
        self.assertIn("Ambiguous packaged", out)
        self.assertIn(setting.decode(), out)
        self.assertEqual(snapshot(self.root), before)

        code, out, prompts = self.run_refresh(path, "y")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(prompts), 2)
        self.assertEqual((self.root / path).read_bytes(), self.assets[path])
        backup = next((self.root / ".factory/refresh-backups").iterdir())
        self.assertEqual((backup / path).read_bytes(), original)

    def test_quoted_model_preference_and_mixed_manifest(self):
        customized, outdated = list(self.assets)[:2]
        self.seed(self.assets)
        old = b'---\nname: lead\nmodel: "My Model"\n---\nold\n'
        self.put(customized, b"personal edit\n")
        self.put(outdated, old)
        document = json.loads((self.root / self.manifest).read_text())
        document["files"][outdated] = self.readiness.fingerprint(old)
        self.put(self.manifest, (json.dumps(document) + "\n").encode())
        code, out, _ = self.run_refresh("", "y")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.root / customized).read_bytes(), b"personal edit\n")
        self.assertIn(b'model: "My Model"', (self.root / outdated).read_bytes())
        document = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(document["source_revision"], "mixed")
        self.assertEqual(document["files"][customized], self.readiness.fingerprint(self.assets[customized]))

    def test_retained_history_and_customization_are_truthful_in_installed_readiness(self):
        historical = ".github/skills/factory-retro/SKILL.md"
        self.assertIn(historical, self.assets)
        self.assets.pop(historical)
        old = {path: b"old\n" for path in self.assets}
        old[historical] = b"historical\n"
        self.seed(old)
        code, out, _ = self.run_refresh("y")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.root / historical).read_bytes(), old[historical])
        document = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(document["files"][historical], self.readiness.fingerprint(old[historical]))
        self.assertEqual(document["source_revision"], "mixed")
        installed = runpy.run_path(str(self.root / "scripts/check_factory_readiness.py"))
        runner = lambda args, **kwargs: subprocess.CompletedProcess(args, 0, "", "")
        result = installed["check_install_manifest"](self.root, runner)
        self.assertEqual(result.status, installed["NOT_VERIFIED"])
        self.assertIn("mixed", result.finding.lower())
        customized, outdated = list(self.assets)[:2]
        self.put(customized, b"personal edit\n")
        self.put(outdated, b"another older version\n")
        document = json.loads((self.root / self.manifest).read_text())
        document["files"][outdated] = self.readiness.fingerprint(b"another older version\n")
        self.put(self.manifest, (json.dumps(document) + "\n").encode())
        code, out, _ = self.run_refresh("", "y")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.root / customized).read_bytes(), b"personal edit\n")
        self.assertEqual((self.root / historical).read_bytes(), old[historical])
        document = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(document["source_revision"], "mixed")
        result = installed["check_install_manifest"](self.root, runner)
        self.assertEqual(result.status, installed["FAIL"])
        self.assertIn(customized, result.finding)

    def test_backup_failure_refuses_exact_file_and_reports_partial(self):
        self.seed({p: b"old\n" for p in self.assets})
        failed = next(iter(self.assets))
        original_backup = refresh._backup

        def fail(root, directory, relative, data):
            if relative == failed:
                raise OSError("injected backup failure")
            return original_backup(root, directory, relative, data)

        with mock.patch.object(refresh, "_backup", side_effect=fail):
            code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn(failed, out)
        self.assertIn("injected backup failure", out)
        self.assertEqual((self.root / failed).read_bytes(), b"old\n")
        manifest = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(manifest["files"][failed], self.readiness.fingerprint(b"old\n"))
        self.assertIn("incomplete", out.lower())

    def test_declined_and_unavailable_confirmation_are_read_only(self):
        self.seed({p: b"old\n" for p in self.assets})
        before = snapshot(self.root)
        for answers, interactive, dry_run in ((("n",), True, False), ((), True, False),
                                               ((), False, False), ((), True, True)):
            code, _, _ = self.run_refresh(*answers, interactive=interactive, dry_run=dry_run)
            self.assertNotEqual(code, 0)
            self.assertEqual(snapshot(self.root), before)

    def test_backup_readback_failure_keeps_original(self):
        self.seed({p: b"old\n" for p in self.assets})
        failed = next(iter(self.assets))
        read = refresh._read_backup

        def corrupt(path):
            return b"not original" if str(path).replace("\\", "/").endswith(failed) else read(path)

        with mock.patch.object(refresh, "_read_backup", side_effect=corrupt):
            code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn(failed, out)
        self.assertIn("verification failed", out)
        self.assertEqual((self.root / failed).read_bytes(), b"old\n")
        document = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(document["files"][failed], self.readiness.fingerprint(b"old\n"))

    def test_file_replacement_failure_retains_original_and_records_successes(self):
        self.seed({p: b"old\n" for p in self.assets})
        failed = next(iter(self.assets))
        replace = refresh._replacement

        def fail(root, directory, relative, observed, proposed, children):
            if relative == failed:
                raise OSError("injected replacement failure")
            return replace(root, directory, relative, observed, proposed, children)

        with mock.patch.object(refresh, "_replacement", side_effect=fail):
            code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn(failed, out)
        self.assertIn("injected replacement failure", out)
        self.assertEqual((self.root / failed).read_bytes(), b"old\n")
        document = json.loads((self.root / self.manifest).read_text())
        self.assertEqual(document["files"][failed], self.readiness.fingerprint(b"old\n"))
        for path in self.assets:
            if path != failed:
                self.assertEqual(document["files"][path], self.readiness.fingerprint(self.assets[path]))
        self.assertEqual(document["source_revision"], "mixed")

    def test_manifest_backup_failure_stops_before_file_replacement(self):
        self.seed({p: b"old\n" for p in self.assets})
        with mock.patch.object(refresh, "_read_backup", return_value=b"wrong"):
            code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn(self.manifest, out)
        for path in self.assets:
            self.assertEqual((self.root / path).read_bytes(), b"old\n")

    def test_manifest_failure_and_interrupted_state_are_incomplete(self):
        self.seed({p: b"old\n" for p in self.assets})
        before_manifest = (self.root / self.manifest).read_bytes()
        replace = refresh._replacement

        def fail(root, directory, relative, observed, proposed, children):
            if relative == self.manifest:
                raise OSError("injected manifest failure")
            return replace(root, directory, relative, observed, proposed, children)

        with mock.patch.object(refresh, "_replacement", side_effect=fail):
            code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn(self.manifest, out)
        self.assertIn("injected manifest failure", out)
        self.assertEqual((self.root / self.manifest).read_bytes(), before_manifest)
        for path, data in self.assets.items():
            self.assertEqual((self.root / path).read_bytes(), data)
        before = snapshot(self.root)
        code, out, _ = self.run_refresh()
        self.assertNotEqual(code, 0)
        self.assertIn("recorded baseline", out)
        self.assertEqual(snapshot(self.root), before)

    def test_restoring_backup_leaves_customization_detectable(self):
        self.seed({p: b"old\n" for p in self.assets})
        code, out, _ = self.run_refresh("y")
        self.assertEqual(code, 0, out)
        backup = next((self.root / ".factory/refresh-backups").iterdir())
        path = next(iter(self.assets))
        self.put(path, (backup / path).read_bytes())
        code, out, _ = self.run_refresh("")
        self.assertEqual(code, 0, out)
        self.assertIn("[customized] " + path, out)
        self.assertEqual((self.root / path).read_bytes(), b"old\n")

    def test_changed_target_after_preview_refuses_all_writes(self):
        self.seed({p: b"old\n" for p in self.assets})
        path = next(iter(self.assets))
        manifest = (self.root / self.manifest).read_bytes()

        def change():
            self.put(path, b"concurrent edit")
            return "y"

        code, out, _ = self.run_refresh(change)
        self.assertNotEqual(code, 0)
        self.assertIn("changed after preview", out)
        self.assertIn(path, out)
        self.assertEqual((self.root / path).read_bytes(), b"concurrent edit")
        self.assertEqual((self.root / self.manifest).read_bytes(), manifest)
        self.assertFalse((self.root / ".factory/refresh-backups").exists())

    def test_invalid_manifest_is_read_only(self):
        self.seed({p: b"old\n" for p in self.assets})
        self.put(self.manifest, b"invalid")
        before = snapshot(self.root)
        code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn(self.manifest, out)
        self.assertEqual(snapshot(self.root), before)

    def test_child_repository_at_managed_parent_is_not_modified(self):
        self.seed({p: b"old\n" for p in self.assets})
        child = self.root / ".github"
        self.git(child, "init", "-q")
        before = snapshot(self.root)
        code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn("child repository", out)
        self.assertEqual(snapshot(self.root), before)

    def test_backup_cannot_enter_child_git_repository(self):
        self.seed({p: b"old\n" for p in self.assets})
        child = self.root / ".factory"
        child.mkdir()
        self.git(child, "init", "-q")
        before = snapshot(self.root)
        code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn("child-repository", out)
        self.assertIn(self.manifest, out)
        self.assertEqual(snapshot(self.root), before)

    def test_source_checkout_is_refused(self):
        self.put("pyproject.toml", b"")
        (self.root / "src/specfactory").mkdir(parents=True)
        self.put("scripts/install_factory.py", b"")
        before = snapshot(self.root)
        code, out, _ = self.run_refresh("y")
        self.assertNotEqual(code, 0)
        self.assertIn("source checkout", out)
        self.assertEqual(snapshot(self.root), before)

    def test_gitless_workspace_preserves_children_and_git_metadata(self):
        # Use a separate root outside the test Git repository.
        with tempfile.TemporaryDirectory() as name:
            workspace = Path(os.path.realpath(name))
            for child in ("one", "two"):
                path = workspace / child
                path.mkdir()
                self.git(path, "init", "-q")
                (path / "dirty.txt").write_text("dirty", encoding="utf-8")
            old_root = self.root
            self.root = workspace
            try:
                install_output = io.StringIO()
                with mock.patch.object(self.installer, "_spec_kit_refusal", return_value=None):
                    code = self.installer.main(
                        ["--target", str(workspace), "--workspace"], stdout=install_output,
                        readiness_runner=lambda *args: subprocess.CompletedProcess(args, 0, "ready\n", ""),
                    )
                self.assertEqual(code, 0, install_output.getvalue())
                document = json.loads((workspace / self.manifest).read_text())
                for path in self.assets:
                    self.put(path, b"old\n")
                    document["files"][path] = self.readiness.fingerprint(b"old\n")
                self.put(self.manifest, (json.dumps(document) + "\n").encode())
                workspace_index = (workspace / ".factory/workspace.json").read_bytes()
                self.put("notes.txt", b"unrelated")
                children = {name: snapshot(workspace / name) for name in ("one", "two")}
                code, output, _ = self.run_refresh("y", workspace=True)
                self.assertEqual(code, 0, output)
                self.assertEqual(children, {name: snapshot(workspace / name) for name in children})
                self.assertEqual((workspace / "notes.txt").read_bytes(), b"unrelated")
                self.assertEqual((workspace / ".factory/workspace.json").read_bytes(), workspace_index)
                document = json.loads((workspace / self.manifest).read_text())
                self.assertEqual(document["files"][".factory/workspace.json"],
                                 self.readiness.fingerprint(workspace_index))
            finally:
                self.root = old_root
