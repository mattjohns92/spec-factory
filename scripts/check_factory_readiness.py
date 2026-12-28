"""Read-only readiness check for interactive Spec Kit and specialist-team use."""

import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

PASS = "PASS"
FAIL = "FAIL"
NOT_VERIFIED = "NOT VERIFIED"
INFO = "INFO"

COMPATIBILITY = {
    "specify": {"supported": {"1.0.6"}, "incompatible": set()},
    "copilot": {"supported": {"1.0.114"}, "incompatible": set()},
}
COMMAND_TIMEOUT_SECONDS = 15
POLICY_VARIABLE = "FACTORY_POLICY_PATH"
ROOT_VARIABLE = "FACTORY_REPOSITORY_ROOT"
VERDICT_NOT_READY = "not ready"
VERDICT_LIMITED = "ready with limitations"
LIMITATIONS = "authentication, live dispatch, effective sandbox enforcement"
EXECUTABLE_SUFFIXES = ("", ".exe", ".cmd", ".bat", ".com", ".ps1")

SPECKIT_FILES = (
    ".specify/memory/constitution.md",
    ".specify/templates/spec-template.md",
    ".specify/templates/plan-template.md",
    ".specify/templates/tasks-template.md",
    ".specify/workflows/speckit/workflow.yml",
)

MANIFEST_PATH = ".github/software-factory/install-manifest.json"
PREFERENCES_PATH = ".factory/model-preferences.json"
WORKSPACE_MANIFEST_PATH = ".factory/workspace.json"
LEGACY_COPILOT_FILES = (
    ".github/agents/factory-lead.agent.md",
    ".github/agents/architect.agent.md",
    ".github/agents/engineer.agent.md",
    ".github/agents/qa-engineer.agent.md",
    ".github/agents/code-reviewer.agent.md",
    ".github/skills/factory-handoff/SKILL.md",
    ".github/skills/requirements-discovery/SKILL.md",
    ".github/skills/factory-retro/SKILL.md",
    "scripts/specialist_models.py",
    "scripts/validate_specialist_profiles.py",
    "scripts/check_factory_readiness.py",
)
COMMON_MANAGED_FILES = (
    "scripts/specialist_models.py",
    "scripts/validate_specialist_profiles.py",
    "scripts/check_factory_readiness.py",
    "scripts/factory_events.py",
)
COPILOT_FILES = (
    ".github/agents/factory-lead.agent.md",
    ".github/agents/architect.agent.md",
    ".github/agents/engineer.agent.md",
    ".github/agents/qa-engineer.agent.md",
    ".github/agents/code-reviewer.agent.md",
    ".github/agents/ux-designer.agent.md",
    ".github/agents/frontend-engineer.agent.md",
    ".github/agents/backend-engineer.agent.md",
    ".github/instructions/software-factory.instructions.md",
    ".github/skills/factory-handoff/SKILL.md",
    ".github/skills/requirements-discovery/SKILL.md",
    ".github/skills/factory-retro/SKILL.md",
    ".github/skills/factory-session-handoff/SKILL.md",
    ".github/skills/factory-ux-audit/SKILL.md",
    ".github/skills/factory-ux-design/SKILL.md",
    ".github/skills/factory-ux-guidelines/SKILL.md",
    ".github/skills/factory-ux-review/SKILL.md",
    ".github/skills/factory-api/SKILL.md",
    ".github/skills/factory-background-jobs/SKILL.md",
    ".github/skills/factory-browser-testing/SKILL.md",
    ".github/skills/factory-caching/SKILL.md",
    ".github/skills/factory-data/SKILL.md",
    ".github/skills/factory-orm/SKILL.md",
    ".github/skills/factory-postgres/SKILL.md",
    ".github/skills/factory-python/SKILL.md",
    ".github/skills/factory-react/SKILL.md",
    ".github/skills/factory-typescript/SKILL.md",
    ".github/skills/factory-web-ui/SKILL.md",
    ".github/hooks/factory-analytics.json",
)
CLAUDE_FILES = (
    ".claude/agents/factory-lead.md",
    ".claude/agents/architect.md",
    ".claude/agents/engineer.md",
    ".claude/agents/qa-engineer.md",
    ".claude/agents/code-reviewer.md",
    ".claude/agents/ux-designer.md",
    ".claude/agents/frontend-engineer.md",
    ".claude/agents/backend-engineer.md",
    ".claude/rules/software-factory.md",
    ".claude/skills/factory-handoff/SKILL.md",
    ".claude/skills/requirements-discovery/SKILL.md",
    ".claude/skills/factory-retro/SKILL.md",
    ".claude/skills/factory-session-handoff/SKILL.md",
    ".claude/skills/factory-ux-audit/SKILL.md",
    ".claude/skills/factory-ux-design/SKILL.md",
    ".claude/skills/factory-ux-guidelines/SKILL.md",
    ".claude/skills/factory-ux-review/SKILL.md",
    ".claude/skills/factory-api/SKILL.md",
    ".claude/skills/factory-background-jobs/SKILL.md",
    ".claude/skills/factory-browser-testing/SKILL.md",
    ".claude/skills/factory-caching/SKILL.md",
    ".claude/skills/factory-data/SKILL.md",
    ".claude/skills/factory-orm/SKILL.md",
    ".claude/skills/factory-postgres/SKILL.md",
    ".claude/skills/factory-python/SKILL.md",
    ".claude/skills/factory-react/SKILL.md",
    ".claude/skills/factory-typescript/SKILL.md",
    ".claude/skills/factory-web-ui/SKILL.md",
)
MANAGED_FILES = tuple(dict.fromkeys(
    (*COMMON_MANAGED_FILES, *COPILOT_FILES, *CLAUDE_FILES)
))
COPILOT_INSTRUCTIONS = ".github/instructions/software-factory.instructions.md"
PROVIDER_FILES = {"copilot": COPILOT_FILES, "claude": CLAUDE_FILES}
# Shipped after v0.3.0, so an older manifest is complete without them.
ADDED_AFTER_V0_3_0 = (
    ".github/skills/factory-session-handoff/SKILL.md",
    ".claude/skills/factory-session-handoff/SKILL.md",
    ".github/agents/ux-designer.agent.md",
    ".github/agents/frontend-engineer.agent.md",
    ".github/agents/backend-engineer.agent.md",
    ".claude/agents/ux-designer.md",
    ".claude/agents/frontend-engineer.md",
    ".claude/agents/backend-engineer.md",
    ".github/skills/factory-ux-audit/SKILL.md",
    ".github/skills/factory-ux-design/SKILL.md",
    ".github/skills/factory-ux-guidelines/SKILL.md",
    ".claude/skills/factory-ux-audit/SKILL.md",
    ".claude/skills/factory-ux-design/SKILL.md",
    ".claude/skills/factory-ux-guidelines/SKILL.md",
    ".github/skills/factory-ux-review/SKILL.md",
    ".github/skills/factory-api/SKILL.md",
    ".github/skills/factory-background-jobs/SKILL.md",
    ".github/skills/factory-browser-testing/SKILL.md",
    ".github/skills/factory-caching/SKILL.md",
    ".github/skills/factory-data/SKILL.md",
    ".github/skills/factory-orm/SKILL.md",
    ".github/skills/factory-postgres/SKILL.md",
    ".github/skills/factory-python/SKILL.md",
    ".github/skills/factory-react/SKILL.md",
    ".github/skills/factory-typescript/SKILL.md",
    ".github/skills/factory-web-ui/SKILL.md",
    ".claude/skills/factory-ux-review/SKILL.md",
    ".claude/skills/factory-api/SKILL.md",
    ".claude/skills/factory-background-jobs/SKILL.md",
    ".claude/skills/factory-browser-testing/SKILL.md",
    ".claude/skills/factory-caching/SKILL.md",
    ".claude/skills/factory-data/SKILL.md",
    ".claude/skills/factory-orm/SKILL.md",
    ".claude/skills/factory-postgres/SKILL.md",
    ".claude/skills/factory-python/SKILL.md",
    ".claude/skills/factory-react/SKILL.md",
    ".claude/skills/factory-typescript/SKILL.md",
    ".claude/skills/factory-web-ui/SKILL.md",
    "scripts/factory_events.py",
    ".github/hooks/factory-analytics.json",
)
_FINGERPRINT_PATTERN = re.compile(r"sha256:[0-9a-f]{64}")


def fingerprint(data):
    return "sha256:" + hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


class CheckResult:
    def __init__(self, id, status, finding, expected=None, next_step=None, active_integration=None):
        self.id = id
        self.status = status
        self.finding = finding
        self.expected = expected
        self.next_step = next_step
        self.active_integration = active_integration


def default_runner(arguments, cwd, timeout):
    arguments = list(arguments)
    environment = dict(os.environ)
    if arguments and arguments[0] == "git":
        environment["GIT_OPTIONAL_LOCKS"] = "0"
        arguments[1:1] = ["-c", "core.fsmonitor=false"]
    environment["PATH"] = os.pathsep.join(
        directory for directory in environment.get("PATH", "").split(os.pathsep)
        if directory and Path(directory).is_absolute()
    )
    if arguments and arguments[0] in ("git", "specify"):
        executable = make_path_lookup(environment)(arguments[0])
        if executable is None:
            raise FileNotFoundError(f"{arguments[0]} executable not found on PATH")
        arguments[0] = str(Path(executable).resolve())
    environment = {
        key: value for key, value in environment.items()
        if key.upper() not in {
            "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
            "GIT_OBJECT_DIRECTORY", "GIT_NAMESPACE",
        }
    }
    return subprocess.run(
        arguments,
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",  # Git prints paths as UTF-8 whatever the Windows code page
        errors="replace",
        shell=False,
        check=False,
        timeout=timeout,
    )


def make_path_lookup(environment, absolute_only=False):
    """Return which(name) searching PATH from the given mapping (never runs anything)."""

    def lookup(name):
        directories = [d for d in str(environment.get("PATH", "")).split(os.pathsep) if d]
        for directory in directories:
            if absolute_only and not Path(directory).is_absolute():
                continue
            for suffix in EXECUTABLE_SUFFIXES:
                candidate = Path(directory) / f"{name}{suffix}"
                try:
                    if candidate.is_file():
                        return str(candidate)
                except OSError:
                    continue
        return None

    return lookup


_EXACT_VERSION = re.compile(r"\d+\.\d+\.\d+")
_LOOSE_VERSION = re.compile(r"v?\d+\.\d+\S*")


def _version_token(text):
    """Return the first version-looking token (may be four-part or pre-release), or None."""
    for token in (text or "").split():
        if _LOOSE_VERSION.fullmatch(token):
            return token
    return None


def _parse_version(text):
    """Return the version only when the first version-looking token is exactly x.y.z."""
    token = _version_token(text)
    if token is not None and _EXACT_VERSION.fullmatch(token):
        return token
    return None


def _is_file(path):
    try:
        return path.is_file()
    except (OSError, ValueError):
        return False


def _is_dir(path):
    try:
        return path.is_dir()
    except (OSError, ValueError):
        return False


def _inside(root, path):
    """True when path resolves to a location inside root (resolved)."""
    try:
        path.resolve().relative_to(root.resolve())
    except (OSError, ValueError, RuntimeError):
        return False
    return True


def _classify(tool, version):
    table = COMPATIBILITY[tool]
    if version in table["incompatible"]:
        return FAIL
    if version in table["supported"]:
        return PASS
    return NOT_VERIFIED


def _query(runner, arguments, cwd):
    """Run a fixed local query; return (completed, error_text)."""
    try:
        completed = runner(arguments, cwd=cwd, timeout=COMMAND_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return None, f"timed out after {COMMAND_TIMEOUT_SECONDS} seconds"
    except OSError as error:
        return None, f"could not run: {type(error).__name__}"
    if completed.returncode != 0:
        return None, f"exited with status {completed.returncode}"
    return completed, None


def _query_status(runner, arguments, cwd):
    """Run a fixed local query; return (returncode, error_text) without treating nonzero as an error."""
    try:
        completed = runner(arguments, cwd=cwd, timeout=COMMAND_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return None, f"timed out after {COMMAND_TIMEOUT_SECONDS} seconds"
    except OSError as error:
        return None, f"could not run: {type(error).__name__}"
    return completed.returncode, None


def _is_link_or_junction(path):
    try:
        info = os.lstat(path)
    except OSError:
        return True
    reparse_flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & reparse_flag)


def discover_workspace_repositories(root, runner=default_runner):
    """Return nested independent working trees and their current state, or an error."""
    root = Path(os.path.realpath(os.path.abspath(root)))
    if os.path.normcase(str(root)) == os.path.normcase(str(root.anchor)):
        return [], "workspace root cannot be a filesystem root"
    completed, error = _query(runner, ["git", "-C", str(root), "rev-parse", "--show-toplevel"], str(root))
    if not error:
        return [], f"workspace root is inside Git repository {completed.stdout.strip()}"
    if error != "exited with status 128":
        return [], f"could not inspect workspace root for Git ({error})"
    for ancestor in (root, *root.parents):
        if os.path.lexists(ancestor / ".git"):
            return [], f"Git metadata exists at {ancestor}, but Git could not resolve the workspace root"

    repositories = []
    common_directories = set()
    for current, directories, files in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)
        directories[:] = sorted(
            name for name in directories
            if name != ".git" and not _is_link_or_junction(current_path / name)
        )
        marker = current_path / ".git"
        if not os.path.lexists(marker):
            continue
        if _is_link_or_junction(marker):
            return [], f"repository metadata is a link or junction: {marker}"
        try:
            mode = os.lstat(marker).st_mode
        except OSError as error:
            return [], f"could not inspect repository metadata at {marker} ({type(error).__name__})"
        if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
            return [], f"repository metadata is not a regular file or directory: {marker}"

        repository_root, error = _query(
            runner, ["git", "-C", str(current_path), "rev-parse", "--show-toplevel"], str(current_path)
        )
        if error:
            return [], f"invalid Git repository at {current_path} ({error})"
        try:
            if not os.path.samefile(repository_root.stdout.strip(), current_path):
                return [], f"Git repository boundary does not match its .git marker: {current_path}"
        except OSError:
            return [], f"could not verify Git repository boundary at {current_path}"

        bare, error = _query(
            runner, ["git", "-C", str(current_path), "rev-parse", "--is-bare-repository"], str(current_path)
        )
        if error or bare.stdout.strip() != "false":
            return [], f"repository is bare or could not be verified: {current_path}"
        common, error = _query(
            runner, ["git", "-C", str(current_path), "rev-parse", "--git-common-dir"], str(current_path)
        )
        if error:
            return [], f"could not identify Git metadata for {current_path} ({error})"
        common_path = Path(common.stdout.strip())
        if not common_path.is_absolute():
            common_path = current_path / common_path
        common_key = os.path.normcase(os.path.realpath(common_path))
        if common_key in common_directories:
            return [], f"repositories share Git history metadata: {current_path}"
        common_directories.add(common_key)

        status, error = _query(
            runner,
            ["git", "-C", str(current_path), "status", "--porcelain=v1", "--untracked-files=normal"],
            str(current_path),
        )
        if error:
            return [], f"could not inspect working tree at {current_path} ({error})"
        branch, error = _query(
            runner, ["git", "-C", str(current_path), "branch", "--show-current"], str(current_path)
        )
        if error:
            return [], f"could not inspect branch at {current_path} ({error})"
        head, head_error = _query(
            runner, ["git", "-C", str(current_path), "rev-parse", "--short", "HEAD"], str(current_path)
        )
        relative = os.path.relpath(current_path, root).replace(os.sep, "/")
        status_entries = len((status.stdout or "").splitlines())
        repositories.append(
            {
                "path": relative,
                "name": current_path.name,
                "branch": branch.stdout.strip() or "(detached)",
                "head": head.stdout.strip() if not head_error else None,
                "clean": status_entries == 0,
                "dirty_paths": status_entries,
            }
        )

    repositories.sort(key=lambda item: item["path"].casefold())
    if len(repositories) < 2:
        return [], f"found {len(repositories)} child Git repository; at least two are required"
    return repositories, None


def check_specify(root, runner, which):
    executable = which("specify")
    supported = ", ".join(sorted(COMPATIBILITY["specify"]["supported"]))
    expected = f"specify on PATH at a supported version ({supported})"
    if executable is None:
        return CheckResult(
            "tool-specify", FAIL, "specify executable not found on PATH", expected,
            "install the Specify CLI",
        ), None
    completed, error = _query(runner, [executable, "--version"], root)
    if error:
        return CheckResult(
            "tool-specify", FAIL, f"specify --version {error}", expected,
            "repair the Specify CLI installation",
        ), executable
    version = _parse_version(completed.stdout)
    loose = _version_token(completed.stdout)
    if version is None and loose is not None:
        return CheckResult(
            "tool-specify", NOT_VERIFIED,
            f"Specify CLI version '{loose}' is not an exact x.y.z version; "
            "compatibility not established",
            expected, "use a supported version or confirm compatibility manually",
        ), executable
    if version is None:
        return CheckResult(
            "tool-specify", FAIL, "specify --version output has no parseable version",
            expected, "repair the Specify CLI installation",
        ), executable
    status = _classify("specify", version)
    if status == PASS:
        return CheckResult("tool-specify", PASS, f"Specify CLI {version} (supported)"), executable
    if status == FAIL:
        return CheckResult(
            "tool-specify", FAIL, f"Specify CLI {version} is known incompatible", expected,
            "install a supported version",
        ), executable
    return CheckResult(
        "tool-specify", NOT_VERIFIED,
        f"Specify CLI {version} is not in the supported set; compatibility not established",
        expected, "use a supported version or confirm compatibility manually",
    ), executable


def check_copilot(which, installed=False):
    supported = ", ".join(sorted(COMPATIBILITY["copilot"]["supported"]))
    found = which("copilot") or which("copilot.ps1")
    if found is None:
        if installed:
            return CheckResult(
                "tool-copilot", INFO,
                "copilot executable not found; use VS Code Copilot Chat (Copilot CLI is optional)",
                "Copilot CLI only when using its terminal workflow",
                "use VS Code Copilot Chat; install the Copilot CLI only if you need it",
            )
        return CheckResult(
            "tool-copilot", FAIL, "copilot executable not found on PATH",
            f"copilot on PATH (documented supported version {supported})",
            "install the Copilot CLI",
        )
    return CheckResult(
        "tool-copilot", NOT_VERIFIED,
        "copilot executable found; version not checked (never executed)",
        f"a version documented as supported ({supported})",
        "confirm the Copilot CLI version manually; not treated as a failure",
    )


def _speckit_findings(root, runner, specify_executable, require_pointer=True, provider_mode=None):
    findings = []
    active_integration = None
    for relative in SPECKIT_FILES:
        if not _is_file(root / relative):
            findings.append(f"{relative}: missing")

    feature_path = root / ".specify" / "feature.json"
    if _is_file(feature_path):
        try:
            data = json.loads(feature_path.read_text(encoding="utf-8"))
            directory = data.get("feature_directory") if isinstance(data, dict) else None
        except (OSError, UnicodeError, ValueError):
            directory = None
        if not isinstance(directory, str) or not directory.strip():
            findings.append(".specify/feature.json: 'feature_directory' must be a non-empty string")
        else:
            feature_directory = root / directory.replace("\\", "/")
            if not _inside(root, feature_directory):
                findings.append(".specify/feature.json: feature_directory is outside the repository")
            elif not _is_dir(feature_directory):
                findings.append(".specify/feature.json: feature_directory does not exist")
    else:
        if require_pointer:
            findings.append(".specify/feature.json: missing")

    if specify_executable is None:
        findings.append("specify integration status: not queried (specify unavailable)")
        return findings, active_integration
    completed, error = _query(
        runner, [specify_executable, "integration", "status", "--json"], root
    )
    if error:
        findings.append(f"specify integration status --json {error}")
        return findings, active_integration
    try:
        status = json.loads(completed.stdout)
    except (ValueError, TypeError):
        status = None
    if not isinstance(status, dict):
        findings.append("specify integration status: output is not a valid JSON object")
        return findings, active_integration
    if status.get("status") != "ok":
        findings.append("specify integration status: status is not ok")
    installed = status.get("installed_integrations")
    active_integration = status.get("default_integration")
    if (
        active_integration not in ("copilot", "claude")
        or not isinstance(installed, list)
        or active_integration not in installed
    ):
        findings.append("specify integration status: active Copilot or Claude integration is not registered")
    elif provider_mode == "copilot" and active_integration != "copilot":
        findings.append(
            f"requested Copilot Factory assets do not match active Spec Kit integration "
            f"{active_integration}; use `specify integration switch copilot` and retry"
        )
    elif provider_mode == "claude" and active_integration != "claude":
        findings.append(
            f"requested Claude Factory assets do not match active Spec Kit integration "
            f"{active_integration}; use `specify integration switch claude` and retry"
        )
    for key in (
        "missing_managed_files",
        "modified_managed_files",
        "invalid_manifest_paths",
        "unchecked_manifests",
    ):
        value = status.get(key)
        if type(value) is not int or value != 0:
            findings.append(f"specify integration status: {key} is not the integer 0")
    if status.get("findings") != []:
        findings.append("specify integration status: reports managed-file findings")
    return findings, active_integration


def check_speckit(root, runner, specify_executable, require_pointer=True, provider_mode=None):
    findings, active_integration = _speckit_findings(
        root, runner, specify_executable, require_pointer, provider_mode
    )
    if findings:
        return CheckResult(
            "speckit-config", FAIL, "; ".join(findings),
            "Spec Kit memory, templates, feature pointer, workflow and one supported provider integration intact",
            "restore the listed items (for example with specify integration commands)",
            active_integration,
        )
    return CheckResult(
        "speckit-config", PASS,
        f"Spec Kit configuration is intact; active integration: {active_integration}",
        active_integration=active_integration,
    )


def _manifest_providers(files):
    paths = set(files)
    if not (set(COMMON_MANAGED_FILES) - set(ADDED_AFTER_V0_3_0)).issubset(paths):
        return (), "shared Factory support files are incomplete"
    providers = []
    legacy_copilot = set(LEGACY_COPILOT_FILES) - set(COMMON_MANAGED_FILES)
    for provider, group in PROVIDER_FILES.items():
        group_paths = set(group)
        # Everything after the legacy Copilot set was added later, so any part of it may be absent
        # while a refresh that could not finish (or kept an occupied path) is being resolved.
        required = legacy_copilot if provider == "copilot" else group_paths - set(ADDED_AFTER_V0_3_0)
        if required.issubset(paths):
            providers.append(provider)
        elif group_paths & paths:
            return (), f"{provider} Factory asset group is incomplete"
    if not providers:
        return (), "no complete Factory provider asset group is recorded"
    return tuple(providers), None


def _manifest_files(root):
    try:
        manifest = json.loads((root / MANIFEST_PATH).read_text(encoding="utf-8"),
                              object_pairs_hook=_unique_manifest_pairs)
    except (OSError, UnicodeError, ValueError):
        return None
    return manifest.get("files") if isinstance(manifest, dict) else None


def installed_factory_providers(root):
    files = _manifest_files(Path(root))
    if not isinstance(files, dict):
        return ()
    providers, problem = _manifest_providers(files)
    return () if problem else providers


def check_profiles(root, providers=None):
    providers = tuple(providers or installed_factory_providers(root) or ("copilot",))
    expected = "valid native profiles, shared instructions, and Factory skills for " + ", ".join(providers)
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        try:
            validator = importlib.import_module("validate_specialist_profiles")
        finally:
            sys.path.pop(0)
    except Exception as error:  # broken validator module
        return _validator_broken(expected, error)
    try:
        findings = list(validator.validate_profiles(root, providers=providers))
    except (AttributeError, TypeError) as error:
        return _validator_broken(expected, error)
    if findings:
        return CheckResult(
            "specialist-profiles", FAIL, "; ".join(findings), expected,
            "fix the listed profile or skill files",
        )
    return CheckResult(
        "specialist-profiles", PASS,
        "native profiles, shared instructions, and Factory skills are valid for "
        + ", ".join(providers),
    )


def _validator_broken(expected, error):
    return CheckResult(
        "specialist-profiles", FAIL,
        "scripts/validate_specialist_profiles.py is missing, broken, or lacks the expected "
        f"interface ({type(error).__name__}: {error}); profiles were not validated",
        expected, "restore or repair scripts/validate_specialist_profiles.py",
    )


def _managed_file_problem(root, relative, recorded):
    path = root / relative
    try:
        regular = _is_file(path) and not path.is_symlink() and _inside(root, path)
    except OSError:
        regular = False
    if not regular:
        return f"{relative}: missing or not a regular file"
    try:
        actual = fingerprint(path.read_bytes())
    except OSError:
        return f"{relative}: unreadable"
    if actual != recorded:
        return f"{relative}: differs from the installed fingerprint"
    return None


def _valid_manifest_path(path):
    return (
        isinstance(path, str) and bool(path)
        and "\\" not in path and ":" not in path and "\0" not in path
        and all(part not in ("", ".", "..") and part.casefold() != ".git"
                and not part.endswith((" ", ".")) for part in path.split("/"))
    )


def _unique_manifest_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate manifest key: {key}")
        result[key] = value
    return result


def check_install_manifest(root, runner):
    workspace_mode = os.path.lexists(root / WORKSPACE_MANIFEST_PATH)
    known_files = set(MANAGED_FILES)
    if workspace_mode:
        known_files.add(WORKSPACE_MANIFEST_PATH)
    expected = "an intact install manifest and unmodified managed files"
    if workspace_mode:
        expected += " with an intact workspace repository index"
    else:
        expected += ", and a locally ignored preferences file"
    try:
        manifest = json.loads((root / MANIFEST_PATH).read_text(encoding="utf-8"),
                              object_pairs_hook=_unique_manifest_pairs)
    except (OSError, UnicodeError, ValueError):
        manifest = None
    files = manifest.get("files") if isinstance(manifest, dict) else None
    version = manifest.get("version") if isinstance(manifest, dict) else None
    revision = manifest.get("source_revision") if isinstance(manifest, dict) else None
    if (
        type(version) is not int
        or version != 1
        or not isinstance(files, dict)
        or not isinstance(revision, str)
        or not revision.strip()
        or any(
            not _valid_manifest_path(path)
            or not isinstance(value, str) or not _FINGERPRINT_PATTERN.fullmatch(value)
            for path, value in files.items()
        )
        or len({path.casefold() for path in files}) != len(files)
        or not set(files).issubset(known_files)
    ):
        return CheckResult(
            "install-manifest", FAIL, f"{MANIFEST_PATH}: not a valid install manifest", expected,
            "restore the manifest or re-run the installer",
        )
    providers, provider_problem = _manifest_providers(files)
    if provider_problem:
        return CheckResult(
            "install-manifest", FAIL,
            f"{MANIFEST_PATH}: not a valid install manifest ({provider_problem})", expected,
            "restore a complete supported provider asset group, then re-run readiness",
        )

    problems = [
        problem
        for problem in (_managed_file_problem(root, relative, files[relative]) for relative in sorted(files))
        if problem
    ]
    # Findings that leave the installation unverified rather than broken, with their next steps.
    unverified = []
    # Older Copilot manifests are valid without this file, but Copilot still loads an unrecorded one.
    if ("copilot" in providers and COPILOT_INSTRUCTIONS not in files
            and os.path.lexists(root / COPILOT_INSTRUCTIONS)):
        unverified.append((
            f"{COPILOT_INSTRUCTIONS}: present but not recorded in the install manifest, "
            "so it may be stale or not from Spec Factory",
            f"inspect {COPILOT_INSTRUCTIONS}, move it elsewhere, then run specfactory refresh "
            "to install the packaged version",
        ))
    ignore_problem = None
    if not workspace_mode:
        code, error = _query_status(
            runner,
            ["git", "-C", str(root), "check-ignore", "-q", "--no-index", PREFERENCES_PATH],
            root,
        )
        if code == 1:
            ignore_problem = f"{PREFERENCES_PATH} is not ignored by Git"
        elif code != 0:
            detail = error or f"git check-ignore exited with status {code}"
            ignore_problem = f"{PREFERENCES_PATH}: ignore state could not be verified ({detail})"
    if ignore_problem:
        unverified.append((ignore_problem, "re-run the installer to add the local exclude"))

    if problems:
        steps = [
            "restore the file from the Software Factory source, or move your edit elsewhere, "
            "then re-run the installer"
        ]
        return CheckResult(
            "install-manifest", FAIL, "; ".join(problems + [finding for finding, _ in unverified]),
            expected, "; ".join(steps + [step for _, step in unverified]),
        )
    provider_names = " and ".join(provider.title() for provider in providers)
    if revision == "mixed":
        unverified.insert(0, (
            f"Factory providers installed: {provider_names}; fingerprints match, but source revisions are mixed",
            "inspect the mixed installation before assuming all files are current",
        ))
    if unverified:
        return CheckResult(
            "install-manifest", NOT_VERIFIED, "; ".join(finding for finding, _ in unverified), expected,
            "; ".join(step for _, step in unverified),
        )
    return CheckResult(
        "install-manifest", PASS,
        (
            f"Factory providers installed: {provider_names}; {len(files) - int(workspace_mode)} managed files and workspace repository index match the install manifest"
            if workspace_mode else
            f"Factory providers installed: {provider_names}; {len(files)} managed files match the install manifest; {PREFERENCES_PATH} is ignored"
        ),
    )


_SCRIPT_EXTENSIONS = r"(?:ps1|sh|py|cmd|bat)"
_QUOTED_SCRIPT = re.compile(r"""(["'])([^"'\r\n]+?\.""" + _SCRIPT_EXTENSIONS + r""")\1""", re.IGNORECASE)
_SCRIPT_PATTERN = re.compile(r"[\w./\\-]+\." + _SCRIPT_EXTENSIONS, re.IGNORECASE)
_HOOK_COMMAND_KEYS = ("powershell", "bash", "command", "windows", "linux", "osx")
# The Factory's own analytics hook only logs lifecycle events through the event recorder, always
# exits 0 and cannot deny a tool call, so it is validated but is not a permission hook to verify.
ANALYTICS_HOOK = ".github/hooks/factory-analytics.json"
ANALYTICS_HOOK_EVENTS = ("sessionStart", "sessionEnd", "subagentStart", "subagentStop")
# The exact entries shipped in ANALYTICS_HOOK (a test keeps them equal to the bundled asset). Only an
# entry equal to its shipped entry is exempt; any other entry in that file is declared and verified.
ANALYTICS_HOOK_ENTRIES = {
    event: {
        "type": "command",
        "bash": f"python scripts/factory_events.py hook copilot {event} || true",
        "powershell": f"try {{ python scripts/factory_events.py hook copilot {event} }} catch {{}}; exit 0",
        "cwd": ".",
        "timeoutSec": 10,
    }
    for event in ANALYTICS_HOOK_EVENTS
}


def _script_reference(command):
    quoted = _QUOTED_SCRIPT.search(command)
    if quoted:
        return quoted.group(2).strip()
    match = _SCRIPT_PATTERN.search(command)
    return match.group(0) if match else None


def _hook_defects(root):
    """Return (declared, defects, script_texts, notes); the Factory analytics hook is not "declared"."""
    hook_dir = root / ".github" / "hooks"
    try:
        files = sorted(hook_dir.glob("*.json")) if hook_dir.is_dir() else []
    except OSError:
        files = []
    defects, texts, notes = [], [], []
    declared = False
    for hook_file in files:
        relative = f".github/hooks/{hook_file.name}"
        try:
            data = json.loads(hook_file.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError):
            defects.append(f"{relative}: malformed JSON")
            continue
        hooks = data.get("hooks") if isinstance(data, dict) else None
        if not isinstance(hooks, dict):
            defects.append(f"{relative}: missing 'hooks' structure")
            continue
        for event, entries in hooks.items():
            if not isinstance(entries, list):
                defects.append(f"{relative}: hooks.{event} must be a list")
                continue
            for entry in entries:
                if not isinstance(entry, dict):
                    defects.append(f"{relative}: hooks.{event} entry must be an object")
                    declared = True
                    continue
                analytics = relative == ANALYTICS_HOOK and entry == ANALYTICS_HOOK_ENTRIES.get(event)
                declared = declared or not analytics
                cwd = entry.get("cwd") if isinstance(entry.get("cwd"), str) else "."
                cwd_path = root / cwd.replace("\\", "/")
                cwd_inside = _inside(root, cwd_path)
                if not cwd_inside:
                    defects.append(f"{relative}: hooks.{event} cwd '{cwd}' is outside the repository")
                for key in _HOOK_COMMAND_KEYS:
                    command = entry.get(key)
                    if not isinstance(command, str):
                        continue
                    reference = _script_reference(command)
                    if reference is None:
                        notes.append(
                            f"{relative}: hooks.{event}.{key} names no recognizable script; "
                            "its behavior was not inspected"
                        )
                        continue
                    script_relative = reference.replace("\\", "/")
                    if not cwd_inside:
                        continue
                    if Path(script_relative).is_absolute() or re.match(r"^[A-Za-z]:", script_relative):
                        defects.append(
                            f"{relative}: hooks.{event}.{key} script {script_relative} "
                            "is outside the repository"
                        )
                        continue
                    script = cwd_path / script_relative
                    if not _inside(root, script):
                        defects.append(
                            f"{relative}: hooks.{event}.{key} script {script_relative} "
                            "is outside the repository"
                        )
                        continue
                    if not _is_file(script):
                        defects.append(f"{relative}: referenced script {script_relative} is missing")
                        continue
                    try:
                        texts.append(script.read_text(encoding="utf-8", errors="replace"))
                    except OSError:
                        defects.append(f"{relative}: referenced script {script_relative} unreadable")
    return declared, defects, texts, notes


def check_hooks(root, environment):
    declared, defects, texts, notes = _hook_defects(root)
    if defects:
        return CheckResult(
            "interactive-hooks", FAIL, "; ".join(defects + notes),
            "well-formed hook declarations referencing existing scripts inside the repository",
            "fix the hook declaration or restore the script",
        )
    if not declared:
        finding = "no repository hooks declared"
        if _is_file(root / ANALYTICS_HOOK):
            finding += f" other than the log-only Factory analytics hook ({ANALYTICS_HOOK})"
        return CheckResult("interactive-hooks", PASS, finding)
    settings = root / ".github" / "copilot" / "settings.local.json"
    if _is_file(settings):
        try:
            data = json.loads(settings.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError):
            data = None
        if not isinstance(data, dict):
            notes.append(
                "settings.local.json unreadable or not a JSON object; "
                "treated as hooks not disabled"
            )
        elif data.get("disableAllHooks") is True:
            return CheckResult(
                "interactive-hooks", NOT_VERIFIED,
                "; ".join(
                    ["hooks declared but locally disabled; whether Copilot honors this cannot "
                     "be established without a live session"] + notes
                ),
                "hooks either enforced or intentionally disabled, confirmed in a live session",
                "confirm hook behavior in a live Copilot session",
            )
    requires = any(POLICY_VARIABLE in t or ROOT_VARIABLE in t for t in texts)
    policy_value = environment.get(POLICY_VARIABLE)
    policy_ok = False
    if isinstance(policy_value, str) and policy_value:
        try:
            policy_ok = Path(policy_value).is_file()
        except OSError:
            policy_ok = False
    if requires and not policy_ok:
        return CheckResult(
            "interactive-hooks", FAIL,
            "; ".join(["hook is presumed active and requires a policy path that is not "
            "available in the current shell/launching environment (it would deny every tool "
            "request); this does not assume other Copilot environments are configured "
            "identically"] + notes),
            f"{POLICY_VARIABLE} set to an existing file in the environment that launches Copilot, "
            "or hooks locally disabled",
            f"set {POLICY_VARIABLE} and {ROOT_VARIABLE} when launching, or disable hooks locally",
        )
    return CheckResult(
        "interactive-hooks", NOT_VERIFIED,
        "; ".join(
            ["hook preconditions are met in this environment; effective permission decisions "
             "cannot be established without a live session"] + notes
        ),
        "hook enforcement confirmed in a live session",
        "confirm hook behavior in a live Copilot session",
    )


def check_policy(root):
    if (root / ".factory" / "policy.json").is_file():
        return CheckResult("runner-policy", INFO, ".factory/policy.json present")
    return CheckResult(
        "runner-policy", INFO,
        ".factory/policy.json absent (not required for interactive use)",
    )


def check_git(root, runner=default_runner):
    workspace_manifest = root / WORKSPACE_MANIFEST_PATH
    if workspace_manifest.exists():
        try:
            document = json.loads(workspace_manifest.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError):
            return CheckResult(
                "git-state", FAIL, f"{WORKSPACE_MANIFEST_PATH} is unreadable or invalid JSON",
                "a version 1 workspace manifest with relative repository paths",
                "repair or remove the workspace manifest, then re-run readiness",
            )
        paths = document.get("repositories") if isinstance(document, dict) else None
        if (
            not isinstance(document, dict)
            or type(document.get("version")) is not int
            or document["version"] != 1
            or not isinstance(paths, list)
            or any(
                not isinstance(path, str)
                or not path
                or "\\" in path
                or Path(path).is_absolute()
                or any(part in ("", ".", "..") for part in path.split("/"))
                for path in paths
            )
        ):
            return CheckResult(
                "git-state", FAIL, f"{WORKSPACE_MANIFEST_PATH} has an unsupported structure",
                "a version 1 workspace manifest with relative repository paths",
                "repair or remove the workspace manifest, then re-run readiness",
            )
        repositories, error = discover_workspace_repositories(root, runner)
        if error:
            return CheckResult(
                "git-state", FAIL, error,
                "at least two independent child Git repositories under a Gitless workspace root",
                "restore the workspace layout or update the workspace manifest",
            )
        actual_paths = [repository["path"] for repository in repositories]
        inventory_changed = paths != actual_paths
        states = "; ".join(
            "{} ({}, {})".format(
                item["path"], item["branch"],
                "clean" if item["clean"] else f"dirty: {item['dirty_paths']} path(s)",
            )
            for item in repositories
        )
        drift = "; child repository inventory has changed since installation" if inventory_changed else ""
        return CheckResult(
            "git-state", INFO, f"Gitless workspace{drift}; current child repository state: {states}"
        )
    if (root / ".git").exists():
        return CheckResult("git-state", INFO, "Git repository detected; working tree not inspected")
    return CheckResult("git-state", INFO, "not a Git repository root")


BROWSER_SERVER = "playwright"
BROWSER_PROVIDERS = {
    # provider: (label, UX Designer profile, MCP file, top-level servers key)
    "copilot": ("Copilot", ".github/agents/ux-designer.agent.md", ".vscode/mcp.json", "servers"),
    "claude": ("Claude Code", ".claude/agents/ux-designer.md", ".mcp.json", "mcpServers"),
}
CLAUDE_SETTINGS = (".claude/settings.json", ".claude/settings.local.json")
BROWSER_SCOPE_NOTE = "user-level and home-directory configuration not inspected"
_JSONC_TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/|,(?=\s*[}\]])', re.DOTALL)


def _strip_jsonc(text):
    """Remove comments and trailing commas outside strings (JSONC as used by VS Code)."""
    def replace(match):
        token = match.group(0)
        return token if token.startswith('"') else ("" if token == "," else " ")

    previous = None
    while previous != text:  # a removed comment can expose another trailing comma
        previous, text = text, _JSONC_TOKEN.sub(replace, text)
    return text


def _read_project_json(root, relative, jsonc=False):
    """Return (state, data): state is 'absent', 'malformed' or 'ok'. Reads only inside root."""
    path = root / relative
    if not os.path.lexists(path):
        return "absent", None
    if not _is_file(path) or not _inside(root, path):
        return "malformed", None
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return "malformed", None
    try:
        return "ok", json.loads(text)
    except ValueError:
        if not jsonc:
            return "malformed", None
    try:
        return "ok", json.loads(_strip_jsonc(text))
    except (ValueError, RecursionError):
        return "malformed", None


def _claude_server_approval(root):
    """Return (disabled, approved, notes) from project Claude settings only (never user-level)."""
    disabled = approved = False
    notes = []
    for relative in CLAUDE_SETTINGS:
        state, data = _read_project_json(root, relative)
        if state == "absent":
            continue
        if state != "ok" or not isinstance(data, dict):
            notes.append(f"{relative} unreadable or not a JSON object; its server lists were not applied")
            continue
        disabled_list = data.get("disabledMcpjsonServers")
        enabled_list = data.get("enabledMcpjsonServers")
        if isinstance(disabled_list, list) and BROWSER_SERVER in disabled_list:
            disabled = True
        if data.get("enableAllProjectMcpServers") is True or (
            isinstance(enabled_list, list) and BROWSER_SERVER in enabled_list
        ):
            approved = True
    return disabled, approved, notes


def _browser_result(label, mcp_file, servers_key, status, detail, notes=()):
    finding = "; ".join([f"{label}: {detail}", *notes, BROWSER_SCOPE_NOTE])
    if status == INFO:
        return CheckResult("browser-tools", INFO, finding)
    return CheckResult(
        "browser-tools", NOT_VERIFIED, finding,
        f"optional: a project-level MCP server named '{BROWSER_SERVER}' under '{servers_key}' "
        f"in {mcp_file} (configuration is the owner's choice)",
        f"to opt in, configure Playwright MCP as described in README \"Browser Tools\"; "
        "without it, rendered UX reviews are reported as limited",
    )


def _check_browser_provider(root, provider):
    label, _, mcp_file, servers_key = BROWSER_PROVIDERS[provider]
    state, data = _read_project_json(root, mcp_file, jsonc=provider == "copilot")
    if state == "absent":
        return _browser_result(label, mcp_file, servers_key, NOT_VERIFIED, f"{mcp_file} not found")
    servers = data.get(servers_key) if state == "ok" and isinstance(data, dict) else None
    if not isinstance(servers, dict):
        return _browser_result(
            label, mcp_file, servers_key, NOT_VERIFIED,
            f"{mcp_file} could not be parsed or has no '{servers_key}' object",
        )
    entry = servers.get(BROWSER_SERVER)
    if not isinstance(entry, dict) or not entry:
        detail = f"no server named '{BROWSER_SERVER}' in {mcp_file}"
        if entry is None and any(
            isinstance(name, str) and BROWSER_SERVER in name.casefold() for name in servers
        ):
            detail += f"; a similarly named server is present, but the exact name '{BROWSER_SERVER}' is expected"
        elif entry is not None:
            detail = f"server '{BROWSER_SERVER}' in {mcp_file} is not a usable server definition"
        return _browser_result(label, mcp_file, servers_key, NOT_VERIFIED, detail)
    notes = []
    if provider == "claude":
        disabled, approved, notes = _claude_server_approval(root)
        if disabled:
            return _browser_result(
                label, mcp_file, servers_key, NOT_VERIFIED,
                f"server '{BROWSER_SERVER}' in {mcp_file} is disabled by project Claude settings "
                "(disabledMcpjsonServers)", notes,
            )
        if not approved:
            notes.insert(0, "approval not recorded in project Claude settings; Claude Code may ask to approve it")
    return _browser_result(
        label, mcp_file, servers_key, INFO,
        f"server '{BROWSER_SERVER}' configured in {mcp_file}; live availability unverified", notes,
    )


def check_browser_tools(root):
    """Read-only: report project-level browser tool configuration per provider with a UX Designer.

    Never fails, starts nothing, writes nothing, never prints server commands, arguments or env
    values, and never reads user-level or home-directory configuration.
    """
    root = Path(root)
    providers = installed_factory_providers(root) if _is_file(root / MANIFEST_PATH) else tuple(BROWSER_PROVIDERS)
    results = []
    for provider in providers:
        if provider not in BROWSER_PROVIDERS or not _is_file(root / BROWSER_PROVIDERS[provider][1]):
            continue
        try:
            results.append(_check_browser_provider(root, provider))
        except Exception as error:  # noqa: BLE001 - this optional check must never fail readiness
            label, _, mcp_file, servers_key = BROWSER_PROVIDERS[provider]
            results.append(_browser_result(
                label, mcp_file, servers_key, NOT_VERIFIED,
                f"browser tool configuration could not be inspected ({type(error).__name__})",
            ))
    return results


def check_unverifiable():
    return CheckResult(
        "unverifiable", NOT_VERIFIED, LIMITATIONS,
        "confirmation in a live session",
        "verify authentication, dispatch and sandbox enforcement manually",
    )


def _guarded(check_id, function, *arguments):
    try:
        return function(*arguments)
    except Exception as error:  # noqa: BLE001 - a broken check must not hide the report
        return CheckResult(
            check_id, FAIL, f"check raised unexpected {type(error).__name__}",
            "the check completes without error", "investigate the readiness check or environment",
        )


def run_checks(root, runner=default_runner, environment=None, which=None):
    root = Path(root)
    environment = os.environ if environment is None else environment
    installed = _is_file(root / MANIFEST_PATH)
    which = which or make_path_lookup(environment, absolute_only=installed)
    try:
        specify_result, specify_executable = check_specify(root, runner, which)
    except Exception as error:  # noqa: BLE001
        specify_result = CheckResult(
            "tool-specify", FAIL, f"check raised unexpected {type(error).__name__}",
            "the check completes without error", "investigate the readiness check or environment",
        )
        specify_executable = None
    results = [
        specify_result,
        _guarded("tool-copilot", check_copilot, which, installed),
        _guarded(
            "speckit-config", check_speckit, root, runner, specify_executable, not installed
        ),
        _guarded("specialist-profiles", check_profiles, root),
    ]
    if installed:
        results.append(_guarded("install-manifest", check_install_manifest, root, runner))
    results += [
        _guarded("interactive-hooks", check_hooks, root, environment),
        _guarded("runner-policy", check_policy, root),
        _guarded("git-state", check_git, root, runner),
    ]
    try:
        results += check_browser_tools(root)
    except Exception as error:  # noqa: BLE001 - optional, informational; never a FAIL
        results.append(CheckResult(
            "browser-tools", NOT_VERIFIED,
            f"browser tool configuration could not be inspected ({type(error).__name__}); "
            + BROWSER_SCOPE_NOTE,
            "optional project-level browser tool configuration (the owner's choice)",
            "see README \"Browser Tools\" to opt in",
        ))
    results.append(_guarded("unverifiable", check_unverifiable))
    return results


def verdict_for(results):
    if any(result.status == FAIL for result in results):
        return VERDICT_NOT_READY
    return VERDICT_LIMITED


def render(results):
    lines = []
    for result in results:
        lines.append(f"[{result.status}] {result.id}: {result.finding}")
        if result.status in (FAIL, NOT_VERIFIED):
            lines.append(f"    expected: {result.expected}")
            lines.append(f"    next step: {result.next_step}")
    verdict = verdict_for(results)
    lines.append(f"Verdict: {verdict}")
    if verdict == VERDICT_LIMITED:
        lines.append(f"Limitations: {LIMITATIONS}")
    return "\n".join(lines)


def main(argv=None, runner=default_runner, environment=None, which=None, stdout=None):
    stdout = stdout or sys.stdout
    parser = argparse.ArgumentParser(description="Check factory readiness (read-only).")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="checkout to inspect (defaults to the repository containing this script)",
    )
    try:
        arguments = parser.parse_args(argv)
    except SystemExit as error:
        return error.code if isinstance(error.code, int) else 2
    root = arguments.root.expanduser()
    if not root.is_dir():
        print(f"error: --root must be an existing directory: {root}", file=sys.stderr)
        return 2
    results = run_checks(root, runner, environment, which)
    print(render(results), file=stdout)
    return 1 if verdict_for(results) == VERDICT_NOT_READY else 0


if __name__ == "__main__":
    raise SystemExit(main())
