"""Detect a project's Spec Kit state and set Spec Kit up when it is completely absent."""

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import subprocess

from . import bundle

SPECIFY_PACKAGE = "specify-cli==1.0.6"
ABSENT = "absent"
WORKING = "working"
PARTIAL = "partial"
UNCHECKED = "unchecked"  # looks complete, but Spec Kit could not be asked
SETUP_TIMEOUT_SECONDS = 300
CACHED_QUERY_TIMEOUT_SECONDS = 120

# Folders where Spec Kit's Claude and Copilot integrations keep files named after it.
_NAMED_LOCATIONS = (
    ".claude/agents", ".claude/commands", ".claude/skills",
    ".github/agents", ".github/hooks", ".github/prompts", ".github/skills",
)
# Everything Spec Kit setup may write, besides files at the project root.
_WRITTEN_LOCATIONS = (".specify", ".claude", ".github", ".vscode")
_CACHED_SPECIFY = "specify (from uv's cache)"


@dataclass(frozen=True)
class State:
    kind: str
    finding: str = ""
    active_integration: str | None = None
    paths: tuple[str, ...] = ()
    files_missing: bool = False


def find_paths(root):
    """Return project paths that carry Spec Kit's names, whether or not they work."""
    root = Path(root)
    found = [".specify"] if os.path.lexists(root / ".specify") else []
    for location in _NAMED_LOCATIONS:
        try:
            names = sorted(os.listdir(root / location))
        except (FileNotFoundError, NotADirectoryError):
            continue
        found.extend(f"{location}/{name}" for name in names if name.casefold().startswith("speckit"))
    return tuple(found)


def inspect(root, query, specify, uv):
    """Classify the project without changing it. An unreadable folder raises OSError."""
    paths = find_paths(root)
    if not paths:
        return State(ABSENT)
    readiness = bundle.load_script("check_factory_readiness")
    files_missing = any(not (Path(root) / name).is_file() for name in readiness.SPECKIT_FILES)
    if specify is None and not files_missing:
        # Without this check, a failed download would look like a broken Spec Kit setup.
        problem = "uv is not available"
        if uv is not None:
            specify, query = _CACHED_SPECIFY, _cached_query(query, uv)
            _, problem = readiness._query(query, [specify, "--version"], root)
            if problem and problem.startswith("timed out"):
                problem = f"timed out after {CACHED_QUERY_TIMEOUT_SECONDS} seconds"
        if problem:
            return State(UNCHECKED, f"running {SPECIFY_PACKAGE} with uv: {problem}", None, paths)
    result = readiness.check_speckit(Path(root), query, specify, require_pointer=False)
    kind = WORKING if result.status == "PASS" else PARTIAL
    return State(kind, result.finding, result.active_integration, paths, files_missing)


def snapshot(root):
    """Hash the files Spec Kit setup may touch, so its effects are known even where Git ignores them."""
    root = Path(root)
    is_link = bundle.load_script("check_factory_readiness")._is_link_or_junction
    found = {}

    def record(path):
        try:
            with path.open("rb") as handle:
                digest = hashlib.file_digest(handle, "sha256").hexdigest()
        except OSError:
            digest = "unreadable"
        found[path.relative_to(root).as_posix()] = digest

    for path in root.iterdir():
        if path.is_file() and path.name != ".git":
            record(path)
    for location in _WRITTEN_LOCATIONS:
        if is_link(root / location):  # absent, or a link that leads elsewhere
            continue
        for directory, directories, files in os.walk(root / location):
            here = Path(directory)
            # .claude/worktrees can hold whole checkouts, which Spec Kit does not touch.
            directories[:] = [name for name in directories
                              if name != "worktrees" and not is_link(here / name)]
            for name in files:
                record(here / name)
    return found


def _cached_query(query, uv):
    """Run Specify from uv's cache, so nothing is installed before the user agrees."""
    def run(arguments, cwd, timeout):
        arguments = list(arguments)
        if arguments[0] == _CACHED_SPECIFY:
            arguments = [uv, "tool", "run", "--from", SPECIFY_PACKAGE, "specify", *arguments[1:]]
            timeout = CACHED_QUERY_TIMEOUT_SECONDS
        return query(arguments, cwd, timeout)
    return run


def setup_command(specify, integration):
    return [
        specify, "init", "--here", "--integration", integration,
        "--script", "ps" if os.name == "nt" else "sh", "--ignore-agent-tools",
    ]


def run_setup(arguments, cwd, environment):
    """Run Specify, answering only its "directory is not empty" question."""
    return subprocess.run(
        list(arguments), cwd=cwd, env={**environment, "PYTHONUTF8": "1"}, input="y\n",
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        shell=False, check=False, timeout=SETUP_TIMEOUT_SECONDS,
    )
