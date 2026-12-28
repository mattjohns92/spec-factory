"""Real `specfactory update` runs: uv replaces the command that is running, then the project is updated.

Everything uses temporary uv folders and a local package source. The machine's own tools are not touched.
"""

import base64
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from specfactory import __version__, bundle  # noqa: E402

NEWER, NEWEST = "99.0.0", "99.1.0"
CHANGED = ".claude/agents/architect.md"
EDITED = ".claude/agents/engineer.md"
ADDED = ".claude/skills/factory-python/SKILL.md"
WORK = None


def environment(**extra):
    env = {key: value for key, value in os.environ.items()
           if not key.upper().startswith(("FACTORY_", "GIT_", "UV_", "PYTHON"))}
    return {**env, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", **extra}


def run(command, cwd=None, env=None):
    return subprocess.run(
        [str(part) for part in command], cwd=cwd, env=env or environment(), stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240,
    )


def make_version(wheel, version, directory):
    """Derive a later release from the built wheel: new version numbers and one changed profile."""
    old, new = f"specfactory-{__version__}", f"specfactory-{version}"
    files = {}
    with zipfile.ZipFile(wheel) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            if name == "specfactory/__init__.py" or name.endswith(("METADATA", "BUNDLE_VERSION")):
                data = data.replace(__version__.encode(), version.encode(), 1)
            elif name == f"specfactory/assets/{CHANGED}":
                data += f"\nChanged in {version}.\n".encode()
            files[name.replace(f"{old}.dist-info", f"{new}.dist-info")] = data
    record = f"{new}.dist-info/RECORD"
    files[record] = "".join(
        f"{name},sha256={base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()},{len(data)}\n"
        for name, data in files.items() if name != record
    ).encode() + f"{record},,\n".encode()
    path = Path(directory) / wheel.name.replace(old, new)
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return path


def setUpModule():
    global WORK
    if shutil.which("uv") is None or shutil.which("git") is None:
        raise RuntimeError("uv and git are required for the update tests")
    temporary = tempfile.TemporaryDirectory(prefix="sf-update-", ignore_cleanup_errors=True)
    unittest.addModuleCleanup(temporary.cleanup)
    WORK = Path(os.path.realpath(temporary.name))
    built = run(["uv", "build", "--offline", "--wheel", "--require-hashes", "--build-constraint",
                 ROOT / "build-constraints.txt", "--out-dir", WORK / "built", ROOT])
    if built.returncode:
        raise RuntimeError(f"wheel build failed: {built.stdout}{built.stderr}")
    wheel = WORK / "built" / f"specfactory-{__version__}-py3-none-any.whl"
    (WORK / "releases").mkdir()
    for version in (NEWER, NEWEST):
        make_version(wheel, version, WORK / "releases")


class UpdateWorkflow(unittest.TestCase):
    count = 0

    def setUp(self):
        UpdateWorkflow.count += 1
        self.base = WORK / f"case{self.count}"
        self.source = self.base / "source"
        self.source.mkdir(parents=True)
        self.wheel = WORK / "built" / f"specfactory-{__version__}-py3-none-any.whl"
        shutil.copy(self.wheel, self.source)
        self.bin = self.base / "bin"
        self.env = environment(
            UV_TOOL_DIR=str(self.base / "tools"), UV_TOOL_BIN_DIR=str(self.bin),
            UV_CACHE_DIR=str(self.base / "cache"), UV_FIND_LINKS=str(self.source), UV_NO_INDEX="1",
            UV_PYTHON=sys.executable, UV_PYTHON_DOWNLOADS="never",
        )
        self.cli = self.bin / ("specfactory.exe" if os.name == "nt" else "specfactory")
        self.project = self.base / "project"
        self.project.mkdir()
        self.uv("tool", "install", "specfactory")

    def uv(self, *arguments):
        result = run(["uv", *arguments], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def release(self, version):
        shutil.copy(WORK / "releases" / f"specfactory-{version}-py3-none-any.whl", self.source)

    def seed(self):
        """A Claude project from an older version with one outdated, one missing and one edited file."""
        installer = bundle.load_script("install_factory")
        readiness = bundle.load_script("check_factory_readiness")
        self.assertEqual(run(["git", "init", "-q", self.project]).returncode, 0)
        files = installer._read_source_files("claude")
        files[CHANGED] = b"older\n"
        files.pop(ADDED)
        for path, data in files.items():
            (self.project / path).parent.mkdir(parents=True, exist_ok=True)
            (self.project / path).write_bytes(data)
        self.manifest = self.project / readiness.MANIFEST_PATH
        self.manifest.parent.mkdir(parents=True, exist_ok=True)
        self.manifest.write_bytes(installer._manifest_bytes(
            "specfactory-0.8.0", {path: readiness.fingerprint(data) for path, data in files.items()}))
        (self.project / EDITED).write_bytes(b"my engineer\n")

    def update(self, *arguments, command=None):
        return run([*(command or [self.cli]), "update", *arguments], cwd=self.project, env=self.env)

    def approve(self, **options):
        return self.update("--non-interactive", "--yes", **options)

    def installed(self):
        """The version that the installed command itself reports."""
        result = run([self.cli, "project-update", "--target", self.base], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["version"]

    def snapshot(self):
        return {path.relative_to(self.project).as_posix(): path.read_bytes()
                for path in self.project.rglob("*") if path.is_file() and ".git" not in path.parts}

    def test_the_running_command_and_project_are_updated_twice(self):
        self.seed()
        for version in (NEWER, NEWEST):
            with self.subTest(version=version):
                self.release(version)
                before = self.snapshot()
                preview = self.update("--dry-run")
                self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
                self.assertIn(f"+Changed in {version}.", preview.stdout)
                self.assertEqual(self.snapshot(), before)
                self.assertNotEqual(self.installed(), version)

                result = self.approve()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn(f"-> {version}", result.stdout)
                self.assertEqual(self.installed(), version)
                self.assertIn(f"Changed in {version}.", (self.project / CHANGED).read_text(encoding="utf-8"))
                self.assertTrue((self.project / ADDED).is_file())
                self.assertEqual((self.project / EDITED).read_bytes(), b"my engineer\n")
                self.assertEqual(json.loads(self.manifest.read_bytes())["package"], f"specfactory-{version}")

                again = self.approve()
                self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
                self.assertIn("Nothing to update.", again.stdout)

    def test_an_unavailable_source_changes_nothing(self):
        self.seed()
        self.release(NEWER)
        before = self.snapshot()
        self.env["UV_FIND_LINKS"] = str(self.base / "missing")
        result = self.approve()
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("could not check for a new version", result.stdout)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.installed(), __version__)

    def test_a_source_that_fails_after_the_preview_leaves_a_working_command(self):
        self.seed()
        before = self.snapshot()
        # The preview sees the new release, but the recorded settings of this installation exclude it.
        self.release(NEWER)
        receipt = self.base / "tools" / "specfactory" / "uv-receipt.toml"
        gone = receipt.read_text(encoding="utf-8").replace("/source\"", "/gone\"")
        self.assertIn("/gone\"", gone)
        receipt.write_text(gone, encoding="utf-8")
        result = self.approve()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"still {__version__}", result.stdout)
        self.assertEqual(self.installed(), __version__)
        self.assertEqual(self.snapshot(), before)

    def test_pinned_and_file_installations_get_the_one_time_command(self):
        self.seed()
        self.release(NEWER)
        before = self.snapshot()
        for source in (f"specfactory=={__version__}", str(self.wheel)):
            with self.subTest(source=source):
                self.uv("tool", "install", "--force", source)
                result = self.approve()
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn("uv tool install --force specfactory", result.stdout)
                self.assertEqual(self.snapshot(), before)
        self.uv("tool", "install", "--force", "specfactory")
        self.assertEqual(self.installed(), NEWER)
        self.assertEqual(self.approve().returncode, 0)

    def test_a_temporary_run_updates_only_the_project_when_it_is_the_newest(self):
        self.seed()
        self.release(NEWER)
        uvx = ["uv", "tool", "run"]
        before = self.snapshot()
        old = self.approve(command=[*uvx, "--from", self.wheel, "specfactory"])
        self.assertEqual(old.returncode, 2, old.stdout + old.stderr)
        self.assertIn("uv tool install --force specfactory", old.stdout)
        self.assertEqual(self.snapshot(), before)
        new = self.approve(command=[*uvx, "specfactory@latest"])
        self.assertEqual(new.returncode, 0, new.stdout + new.stderr)
        self.assertIn(f"Command: {NEWER} (newest)", new.stdout)
        self.assertIn(f"Changed in {NEWER}.", (self.project / CHANGED).read_text(encoding="utf-8"))
        self.assertEqual(self.installed(), __version__)

    def test_outside_a_project_only_the_command_is_updated(self):
        self.release(NEWER)
        result = self.approve()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.installed(), NEWER)
        self.assertEqual(self.snapshot(), {})


if __name__ == "__main__":
    unittest.main()
