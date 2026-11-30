"""Upgrade an existing Software Factory installation to the bundled version.

Only files listed in the install manifest and owned by Spec Factory are touched. Model preferences,
the workspace index and child repositories are never written. Consent is collected by the caller
(`specfactory upgrade`); this engine applies a plan only when run without --dry-run.
"""

import argparse
from contextlib import contextmanager
import datetime
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import uuid

_DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(_DIRECTORY))
try:
    install = importlib.import_module("install_factory")
finally:
    sys.path.pop(0)

readiness = install.readiness
fingerprint = install.fingerprint
MANAGED_FILES = install.MANAGED_FILES
MANIFEST_PATH = install.MANIFEST_PATH
PREFERENCES_PATH = install.PREFERENCES_PATH
WORKSPACE_MANIFEST_PATH = readiness.WORKSPACE_MANIFEST_PATH
RECORD_NAME = "upgrade-record.json"
_VERSION_PATTERN = re.compile(r"specfactory-(\d+)\.(\d+)\.(\d+)")
_FINGERPRINT_PATTERN = re.compile(r"sha256:[0-9a-f]{64}")
_RECOVERY_PATHS = (*MANAGED_FILES, "scripts/factory_workflow.py", ".github/hooks/factory-workflow.json")
_KNOWN_PATHS = (*_RECOVERY_PATHS, WORKSPACE_MANIFEST_PATH)


def _before_apply(relative):
    """Test seam: called immediately before each file is written."""


class _Refused(Exception):
    pass


class _DisplacedConflict(_Refused):
    def __init__(self, message, held):
        super().__init__(message)
        self.held = held


def _inspect(root, relative):
    """Return (state, reason, data): create (absent), conflict (blocked), or unchanged (regular file)."""
    box = {}

    def capture(data):
        box["data"] = data
        return True

    state, reason = install._classify(root, relative, capture)
    return state, reason, box.get("data")


def _identity(info):
    return [info.st_dev, info.st_ino, info.st_mtime_ns]


def _extended_path(path):
    if os.name == "nt" and not path.startswith("\\\\?\\"):
        return "\\\\?\\UNC\\" + path[2:] if path.startswith("\\\\") else "\\\\?\\" + path
    return path


def _publish_exclusive(source, path):
    if os.name == "nt":
        os.rename(source, path)
    else:
        os.link(source, path)


def _displace(path, directory, relative, matches, publish):
    """Keep the actual file moved away from the destination, not a prior copy."""
    name = relative.replace("/", "_")
    held = os.path.join(directory, "displaced", f"{name}.{uuid.uuid4().hex}")
    os.makedirs(os.path.dirname(held), exist_ok=True)
    os.rename(path, held)
    try:
        info = os.lstat(held)
        if not stat.S_ISREG(info.st_mode):
            raise OSError("the displaced path is not a regular file")
        with open(held, "rb") as handle:
            if not matches(handle.read(), info):
                raise OSError("the displaced file no longer matches the approved state")
        if publish is not None:
            _publish_exclusive(publish, path)
    except BaseException as error:
        try:
            _publish_exclusive(held, path)
        except OSError:
            raise _DisplacedConflict(
                f"recovery conflict: {relative} changed or could not be published; "
                f"the displaced file is preserved at {held}. The destination was not overwritten.", held,
            ) from error
        if not isinstance(error, Exception):
            raise
        raise _Refused(f"recovery conflict: {relative} changed or could not be published; the displaced file was restored at {path} ({error})") from error


def _replace_file(path, data, *, check=None, create=False, displace=None):
    """Stage bytes, then publish without discarding a managed destination."""
    path = _extended_path(path)
    parent = os.path.dirname(path)
    os.makedirs(parent, exist_ok=True)
    temp = os.path.join(parent, f".sf-upgrade-{uuid.uuid4().hex}")
    fd = os.open(temp, os.O_CREAT | os.O_EXCL | os.O_WRONLY | install._O_BINARY, 0o666)
    try:
        install._write_all(fd, data)
        identity = _identity(os.stat(temp))
        if check is not None:
            check()
        if create:
            _publish_exclusive(temp, path)
        elif displace is not None:
            _displace(path, *displace, temp)
        else:
            os.replace(temp, path)
        return identity
    finally:
        try:
            os.unlink(temp)
        except OSError:
            pass


@contextmanager
def _transaction_lock(base):
    try:
        os.makedirs(base, exist_ok=True)
        handle = open(os.path.join(base, ".lock"), "a+b")
    except OSError as error:
        raise _Refused(f"the upgrade lock could not be opened ({error})") from error
    with handle:
        try:
            if os.name == "nt":
                import msvcrt

                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise _Refused(f"the upgrade lock is unavailable; another upgrade or recovery may be active ({error})") from error
        yield


def _load_manifest(root):
    """Return (document, raw_bytes); raise _Refused for a missing or unsupported manifest."""
    state, reason, data = _inspect(root, MANIFEST_PATH)
    if state == "create":
        raise _Refused(
            f"{MANIFEST_PATH} was not found, so this is not a Software Factory installation. "
            "Use `specfactory init` to install."
        )
    if state == "conflict":
        raise _Refused(f"{MANIFEST_PATH} is not usable ({reason}).")
    try:
        document = json.loads(data.decode("utf-8"))
    except (UnicodeError, ValueError):
        raise _Refused(f"{MANIFEST_PATH} is not valid JSON.") from None
    files = document.get("files") if isinstance(document, dict) else None
    if (
        type(document.get("version") if isinstance(document, dict) else None) is not int
        or document["version"] != 1
        or not isinstance(files, dict)
        or any(path not in _KNOWN_PATHS for path in files)
        or any(not isinstance(value, str) or not _FINGERPRINT_PATTERN.fullmatch(value) for value in files.values())
        or not isinstance(document.get("source_revision"), str)
    ):
        raise _Refused(f"{MANIFEST_PATH} is not a version 1 manifest this tool recognizes; nothing was written.")
    return document, data


def _version(label):
    match = _VERSION_PATTERN.fullmatch(label)
    return tuple(int(part) for part in match.groups()) if match else None


def _label(text):
    return re.sub(r"[^A-Za-z0-9._-]", "_", text)[:40] or "unknown"


def _backup_base(root, runner):
    """Return (directory, error). Backups sit in the Git directory (never untracked working-tree files)
    or, in a Gitless workspace, under .factory."""
    if _inspect(root, WORKSPACE_MANIFEST_PATH)[0] != "create":
        base = os.path.join(root, ".factory", "upgrade-backups")
        checks = (os.path.join(root, ".factory"), base)
    else:
        completed, error = install._git_query(runner, root, "rev-parse", "--absolute-git-dir")
        if error:
            return None, f"the Git directory could not be found ({error})"
        base = os.path.join(os.path.realpath(completed.stdout.strip()), "software-factory-upgrade-backups")
        checks = (base,)
    if os.name == "nt" and not base.startswith("\\\\?\\"):
        base = _extended_path(base)
        checks = (*checks[:-1], base)
    for path in checks:
        problem = install._ancestor_problem(path)
        if problem not in (None, "absent"):
            return None, f"{path}: {problem}"
    return base, None


def _records(base):
    """Return backup directories, retaining unknown records for recovery inspection."""
    found = []
    try:
        names = sorted(os.listdir(base))
    except FileNotFoundError:
        return found
    for name in names:
        directory = os.path.join(base, name)
        if name == ".lock":
            continue
        path = os.path.join(directory, RECORD_NAME)
        if install._ancestor_problem(directory) is not None:
            found.append((directory, None))
            continue
        record = None
        try:
            if stat.S_ISREG(os.lstat(path).st_mode):
                with open(path, "rb") as handle:
                    record = json.loads(handle.read().decode("utf-8"))
        except (OSError, UnicodeError, ValueError):
            record = None
        if not isinstance(record, dict) or not isinstance(record.get("entries"), list):
            record = None
        found.append((directory, record))
    return found


def _valid_entry(entry):
    return (
        isinstance(entry, dict)
        and entry.get("path") in (*_RECOVERY_PATHS, MANIFEST_PATH)
        and entry.get("backup") in (None, "files/" + str(entry.get("path")))
    )


def _recovery_inventory(root, base, emit, *, finishing=None):
    interrupted, unresolved = [], []
    for directory, record in _records(base):
        if record is not None and finishing is not None and directory == finishing[0]:
            record = finishing[1]
        if record is None or record.get("status") not in ("applying", "complete", "rolled-back"):
            unresolved.append(os.path.join(directory, RECORD_NAME))
        elif record["status"] == "applying":
            interrupted.append((directory, record))
        if record is not None:
            unresolved.extend(entry["conflict"] for entry in record["entries"]
                              if isinstance(entry, dict) and isinstance(entry.get("conflict"), str) and entry["conflict"])
        if install._ancestor_problem(directory) is not None:
            unresolved.append(directory)
            continue
        expected = {entry["backup"] for entry in record["entries"]
                    if _valid_entry(entry) and entry["backup"] is not None} if record else set()
        backup_files = os.path.join(directory, "files")
        if os.path.lexists(backup_files):
            pending = [backup_files]
            while pending:
                parent = pending.pop()
                if install._ancestor_problem(parent) is not None:
                    unresolved.append(parent)
                    continue
                for name in sorted(os.listdir(parent)):
                    path = os.path.join(parent, name)
                    mode = os.lstat(path).st_mode
                    relative = os.path.relpath(path, directory).replace(os.sep, "/")
                    if stat.S_ISDIR(mode):
                        pending.append(path)
                    elif not stat.S_ISREG(mode) or relative not in expected:
                        unresolved.append(path)
        displaced = os.path.join(directory, "displaced")
        if os.path.lexists(displaced):
            if install._ancestor_problem(displaced) is not None:
                unresolved.append(displaced)
            else:
                for name in sorted(os.listdir(displaced)):
                    path = os.path.join(displaced, name)
                    if not _resolved_displacement(directory, record, name, path):
                        unresolved.append(path)
        unresolved.extend(os.path.join(directory, name) for name in sorted(os.listdir(directory))
                          if name not in (RECORD_NAME, "files", "displaced"))
    destinations = [os.path.join(root, *relative.split("/")) for relative in (*_RECOVERY_PATHS, MANIFEST_PATH)]
    legacy_temps = {install._temp_name(path) for path in destinations}
    for parent in sorted({os.path.dirname(path) for path in destinations}):
        if install._ancestor_problem(parent) is None:
            unresolved.extend(os.path.join(parent, name) for name in sorted(os.listdir(_extended_path(parent)))
                              if name.startswith(".sf-upgrade-") or os.path.join(parent, name) in legacy_temps)
    for path in dict.fromkeys(unresolved):
        emit(f"Recovery conflict: unresolved transaction material at {path}")
    if unresolved:
        emit("Compare the live installation with the preserved files before resolving manually.")
    return interrupted, bool(unresolved)


def _resolved_displacement(directory, record, name, path):
    if not record or record.get("status") not in ("applying", "complete", "rolled-back"):
        return False
    if not stat.S_ISREG(os.lstat(path).st_mode):
        return False
    for entry in record["entries"]:
        if not _valid_entry(entry) or not name.startswith(entry["path"].replace("/", "_") + "."):
            continue
        if entry.get("conflict"):
            return False
        with open(path, "rb") as handle:
            data = handle.read()
        written = entry.get("written")
        if (record["status"] != "applying" and isinstance(written, dict)
            and written.get("sha256") == hashlib.sha256(data).hexdigest()):
            return True
        if entry["backup"] is not None:
            backup = os.path.join(directory, *entry["backup"].split("/"))
            try:
                with open(backup, "rb") as handle:
                    return handle.read() == data
            except FileNotFoundError:
                return False
    return False


def _restore(root, directory, record):
    """Restore only writes that can still be attributed to this transaction."""
    if not all(_valid_entry(entry) for entry in record["entries"]):
        raise _Refused(f"{RECORD_NAME} contains an unexpected path; restore from {directory} by hand.")
    conflicts = []
    for entry in reversed(record["entries"]):
        relative = entry["path"]
        path = os.path.join(root, *relative.split("/"))
        if entry.get("conflict"):
            conflicts.append(f"recovery conflict: compare {relative} with its displaced file at {entry['conflict']} before restoring by hand")
            continue
        original = None
        if entry["backup"] is not None:
            with open(os.path.join(directory, *entry["backup"].split("/")), "rb") as handle:
                original = handle.read()
        state, _, current = _inspect(root, relative)
        if (state, current) == ("create" if original is None else "unchanged", original):
            continue

        def matches_owned(current, info):
            written = entry.get("written") if record.get("version") == 2 else None
            return (
                isinstance(written, dict) and info.st_ino and written.get("identity") == _identity(info)
                and written.get("sha256") == hashlib.sha256(current).hexdigest()
            )

        def check_owned():
            state, _, current = _inspect(root, relative)
            if state == "unchanged":
                try:
                    if matches_owned(current, os.lstat(_extended_path(path))):
                        return
                except OSError:
                    pass
            raise _Refused(f"recovery conflict: {relative} was preserved because ownership or contents changed or could not be verified")

        try:
            displacement = (directory, relative, matches_owned)
            if original is None:
                check_owned()
                _displace(_extended_path(path), *displacement, None)
            else:
                _replace_file(path, original, check=check_owned, displace=displacement)
        except _DisplacedConflict as error:
            entry["conflict"] = error.held
            conflicts.append(str(error))
        except _Refused as error:
            conflicts.append(str(error))
    if conflicts:
        raise _Refused("; ".join(conflicts))


def _set_status(directory, record, status):
    record["status"] = status
    _replace_file(os.path.join(directory, RECORD_NAME), (json.dumps(record, indent=2) + "\n").encode("utf-8"))


def _roll_back(root, directory, record, emit, applied=None, *, inventory=False):
    """Restore the pre-upgrade files, confirm they match the backup, and mark the record rolled back."""
    try:
        entries = record["entries"] if applied is None else [entry for entry in record["entries"] if entry["path"] in applied]
        _restore(root, directory, {**record, "entries": entries})
        for entry in entries:
            path = os.path.join(root, *entry["path"].split("/"))
            if entry["backup"] is None:
                restored = not os.path.lexists(path)
            else:
                with open(os.path.join(directory, *entry["backup"].split("/")), "rb") as handle:
                    expected = handle.read()
                restored = _inspect(root, entry["path"])[2] == expected
            if not restored:
                raise OSError(f"{entry['path']} does not match its backup after restoring")
        if inventory:
            _, unresolved = _recovery_inventory(
                root, os.path.dirname(directory), emit, finishing=(directory, {**record, "status": "rolled-back"}),
            )
            if unresolved:
                raise _Refused("unresolved recovery files were preserved")
        _set_status(directory, record, "rolled-back")
    except BaseException as error:
        if any(isinstance(entry, dict) and entry.get("conflict") for entry in record["entries"]):
            try:
                _set_status(directory, record, "applying")
            except OSError as journal_error:
                emit(f"error: the recovery conflict could not be recorded ({journal_error}).")
        emit(
            f"error: rollback did not complete ({type(error).__name__}: {error}). Run "
            f"`specfactory upgrade --recover`, or compare the current files with the backup at {directory} before restoring by hand."
        )
        return False
    emit(f"Rolled back: applied files were restored. Backup kept at {directory}.")
    return True


_FAIL_LINE = re.compile(r"^\[FAIL\] (install-manifest|specialist-profiles): (.*)$", re.MULTILINE)


def _upgrade_failures(report):
    """Return readiness FAIL lines about files this upgrade wrote.

    Only the manifest-integrity and profile checks qualify. Other failures (tools, Spec Kit, hooks,
    Git state) and a changed workspace index existed independently of this upgrade.
    """
    written = (*MANAGED_FILES, MANIFEST_PATH)
    found = []
    for check, finding in _FAIL_LINE.findall(report):
        if check == "specialist-profiles" or any(path in finding for path in written):
            found.append(f"{check}: {finding}")
    return found


def main(argv=None, runner=readiness.default_runner, environment=None, stdout=None, readiness_runner=None):
    stdout = stdout or sys.stdout
    environment = os.environ if environment is None else environment
    runner = install._scrubbed(runner)
    readiness_runner = readiness_runner or install._run_readiness

    def emit(text=""):
        print(text, file=stdout)

    parser = argparse.ArgumentParser(description="Inspect or recover an interrupted upgrade. Automatic upgrades are disabled since v0.1.6.")
    parser.add_argument("--target", required=True, help="project or workspace root of the installation")
    parser.add_argument("--dry-run", action="store_true", help="print the plan and change nothing")
    parser.add_argument(
        "--replace", action="append", default=[], metavar="PATH",
        help="legacy option; does not enable automatic upgrades",
    )
    parser.add_argument("--recover", action="store_true", help="restore the backup of an interrupted upgrade")
    try:
        arguments = parser.parse_args(argv)
    except SystemExit as error:
        return error.code if isinstance(error.code, int) else 2

    def refuse(text):
        emit(f"Refused: {text} Nothing was written.")
        return 2

    if not arguments.recover:
        return refuse(
            "Automatic upgrades are disabled since v0.1.6. Keep the existing installation and use "
            "`specfactory init` in a separate location, then migrate approved changes side by side (see the README)."
        )

    given = Path(arguments.target).expanduser()
    if not given.is_dir():
        return refuse(f"--target must be an existing directory: {given}.")
    target = os.path.realpath(os.path.abspath(given))
    try:
        if os.path.samefile(target, install.SOURCE_ROOT) or install._is_factory_source_checkout(target):
            return refuse("the target is the Software Factory source checkout.")
    except OSError:
        pass
    unknown = [path for path in arguments.replace if path not in MANAGED_FILES]
    if unknown:
        return refuse(f"--replace accepts only managed files, not: {', '.join(unknown)}.")
    if arguments.recover:
        base, problem = _backup_base(target, runner)
        if problem:
            return refuse(f"the backup location is unusable ({problem}).")
        def recover(preview):
            interrupted, unresolved = _recovery_inventory(target, base, emit)
            if unresolved:
                return 1
            if len(interrupted) > 1:
                for directory, _ in interrupted:
                    emit(f"Recovery conflict: multiple interrupted transactions; inspect {directory} manually.")
                return 1
            if not interrupted:
                emit("No interrupted upgrade was found; nothing to recover.")
                return 0
            directory, record = interrupted[0]
            if preview:
                emit(f"Would check and restore eligible files from {directory}.")
                emit("DRY RUN: nothing was changed.")
                return 0
            return 0 if _roll_back(target, directory, record, emit, inventory=True) else 1

        try:
            if arguments.dry_run:
                return recover(preview=True)
            if not os.path.lexists(base):
                return recover(preview=True)
            with _transaction_lock(base):
                return recover(preview=False)
        except (OSError, _Refused) as error:
            emit(f"error: recovery did not start ({error}).")
            return 1

def _legacy_upgrade(target, arguments, runner, emit, refuse, readiness_runner, environment):
    """Retain the unpublished transaction implementation for internal regression coverage only."""
    if os.name == "nt":
        for relative in (*_KNOWN_PATHS, MANIFEST_PATH):
            path = os.path.join(target, *relative.split("/"))
            if len(path.encode("utf-16-le", errors="surrogatepass")) // 2 >= 260:
                return refuse(f"the Windows destination path for {relative} exceeds the supported length; use a shorter target path.")

    try:
        manifest, manifest_bytes = _load_manifest(target)
    except _Refused as error:
        return refuse(str(error))
    recorded = manifest["files"]
    workspace_mode = WORKSPACE_MANIFEST_PATH in recorded
    if workspace_mode:
        problem = install._validate_workspace_manifest(target)
        state, _, _ = _inspect(target, WORKSPACE_MANIFEST_PATH)
        if problem or state != "unchanged":
            return refuse(f"{WORKSPACE_MANIFEST_PATH} is missing or unsupported ({problem or 'not found'}).")
    else:
        if _inspect(target, WORKSPACE_MANIFEST_PATH)[0] != "create":
            return refuse(f"{WORKSPACE_MANIFEST_PATH} exists but the manifest does not record a workspace installation.")
        completed, error = install._git_query(runner, target, "rev-parse", "--show-toplevel")
        try:
            same = bool(not error and os.path.samefile(completed.stdout.strip(), target))
        except OSError:
            same = False
        if not same:
            return refuse(f"{target} is not the root of a Git working tree.")

    base, problem = _backup_base(target, runner)
    if problem:
        return refuse(f"the backup location is unusable ({problem}).")
    interrupted = [item for item in _records(base) if item[1] and item[1].get("status") == "applying"]
    if interrupted:
        return refuse(
            f"an interrupted upgrade was found at {interrupted[-1][0]}; "
            "run `specfactory upgrade --recover` to restore it first."
        )

    try:
        sources = install._read_source_files()
    except (OSError, ValueError) as error:
        return refuse(f"a bundled source file is missing or unusable ({type(error).__name__}: {error}).")
    bundled = install._source_revision(runner)
    installed = manifest["source_revision"]
    if _version(installed) and _version(bundled) and _version(installed) > _version(bundled):
        return refuse(f"the installation ({installed}) is newer than this release ({bundled}); downgrades are not supported.")

    new_files = {relative: fingerprint(data) for relative, data in sources.items()}
    if workspace_mode:
        new_files[WORKSPACE_MANIFEST_PATH] = recorded[WORKSPACE_MANIFEST_PATH]
    new_manifest = install._manifest_bytes(bundled, new_files)

    approved = set(arguments.replace)
    entries = []  # (relative, action, note, planned_bytes, current_bytes)
    for relative in MANAGED_FILES:
        state, reason, current = _inspect(target, relative)
        wanted = new_files[relative]
        if state == "conflict":
            entries.append((relative, "conflict", reason, None, None))
        elif state == "create":
            note = "missing; will be restored" if relative in recorded else "new in this release"
            entries.append((relative, "add", note, sources[relative], None))
        elif fingerprint(current) == wanted:
            entries.append((relative, "unchanged", "", None, current))
        elif relative in recorded and fingerprint(current) == recorded[relative]:
            entries.append((relative, "replace", "", sources[relative], current))
        elif relative in approved:
            entries.append((relative, "replace", "locally modified; replacement approved, backup kept", sources[relative], current))
        else:
            why = "not recorded in the manifest" if relative not in recorded else "differs from its recorded fingerprint"
            entries.append((relative, "modified", f"locally modified ({why}); approve with --replace {relative} (a backup is kept)", None, current))
    if manifest_bytes == new_manifest:
        entries.append((MANIFEST_PATH, "unchanged", "", None, manifest_bytes))
    else:
        entries.append((MANIFEST_PATH, "replace", "updated last, after every file is applied", new_manifest, manifest_bytes))

    emit(f"Target: {target}")
    emit(f"Mode: {'Gitless workspace' if workspace_mode else 'single repository'}")
    emit(f"Installed: {installed}; bundled: {bundled}")
    for relative, action, note, _, _ in entries:
        emit(f"[{action}]".ljust(12) + relative + (f": {note}" if note else ""))
    preserved = [PREFERENCES_PATH] + ([WORKSPACE_MANIFEST_PATH] if workspace_mode else [])
    for relative in preserved:
        if _inspect(target, relative)[0] == "unchanged":
            emit("[preserved] ".ljust(12) + f"{relative}: never modified")
    counts = {
        name: sum(1 for entry in entries[:-1] if entry[1] == name)
        for name in ("replace", "add", "unchanged", "modified", "conflict")
    }
    emit(
        f"Plan: {counts['replace']} replace, {counts['add']} add, {counts['unchanged']} unchanged, "
        f"{counts['modified']} locally modified, {counts['conflict']} conflict"
    )

    if counts["modified"] or counts["conflict"]:
        emit("Nothing was written. Resolve each item, then re-run:")
        for relative, action, note, _, _ in entries:
            if action == "conflict":
                step = next((text for key, text in install.CONFLICT_STEPS.items() if note.startswith(key)), None)
                emit(f"    {relative}: {step or 'fix the blocking item, then re-run'}")
            elif action == "modified":
                emit(f"    {relative}: keep your edits elsewhere, or approve replacement with --replace {relative}")
        return 1
    changes = [entry for entry in entries if entry[1] in ("replace", "add")]
    if not changes:
        emit("already up to date: nothing to change.")
        return 0
    if arguments.dry_run:
        emit("DRY RUN: nothing was changed.")
        return 0

    try:
        with _transaction_lock(base):
            interrupted = [item for item in _records(base) if item[1] and item[1].get("status") == "applying"]
            if interrupted:
                return refuse(f"an interrupted upgrade was found at {interrupted[-1][0]}; run `specfactory upgrade --recover` first.")
            return _apply(target, base, changes, installed, bundled, emit, readiness_runner, environment)
    except _Refused as error:
        return refuse(str(error))


def _apply(target, base, changes, installed, bundled, emit, readiness_runner, environment):
    for relative, _, _, _, current in changes:
        state, _, now = _inspect(target, relative)
        if (state == "create") != (current is None) or (current is not None and now != current):
            emit(f"Refused: {relative} changed during planning; nothing was written. Re-run to plan again.")
            return 1

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = f"{stamp}-{_label(installed)}-to-{_label(bundled)}"
    directory = os.path.join(base, name)
    suffix = 1
    while os.path.exists(directory):
        suffix += 1
        directory = os.path.join(base, f"{name}-{suffix}")
    record = {
        "version": 2, "status": "applying", "from": installed, "to": bundled,
        "entries": [
            {"path": relative, "backup": f"files/{relative}" if current is not None else None}
            for relative, _, _, _, current in changes
        ],
    }
    try:
        for relative, _, _, _, current in changes:
            if current is not None:
                install._create_exclusive(os.path.join(directory, "files", *relative.split("/")), current)
        install._create_exclusive(
            os.path.join(directory, RECORD_NAME), (json.dumps(record, indent=2) + "\n").encode("utf-8")
        )
    except (OSError, install._Appeared, install._Blocked) as error:
        emit(f"error: the backup could not be written ({type(error).__name__}); nothing was changed.")
        return 1
    emit(f"Backup: {directory}")

    applied = set()
    try:
        for entry, (relative, action, _, data, current) in zip(record["entries"], changes):
            _before_apply(relative)
            path = os.path.join(target, *relative.split("/"))

            def check_current():
                state, _, now = _inspect(target, relative)
                if (state, now) != ("create" if current is None else "unchanged", current):
                    raise OSError(f"{relative} changed after the backup was made")

            try:
                identity = _replace_file(
                    path, data, check=check_current, create=action == "add",
                    displace=(directory, relative, lambda found, info: found == current),
                )
            except _DisplacedConflict as error:
                applied.add(relative)
                entry["conflict"] = error.held
                raise
            applied.add(relative)
            entry["written"] = {"identity": identity, "sha256": hashlib.sha256(data).hexdigest()}
            _set_status(directory, record, "applying")
            emit(f"[{'replaced' if action == 'replace' else 'added'}]".ljust(12) + relative)
        for relative, _, _, data, _ in changes:
            _, _, now = _inspect(target, relative)
            if now != data:
                raise OSError(f"{relative} did not verify after writing")
    except BaseException as error:
        emit(f"error: the upgrade failed ({type(error).__name__}: {error}); restoring the previous files.")
        _roll_back(target, directory, record, emit, applied)
        if isinstance(error, (KeyboardInterrupt, SystemExit)):
            raise
        return 1
    emit(f"Upgraded {len([c for c in changes if c[0] != MANIFEST_PATH])} file(s) from {installed} to {bundled}.")
    emit(f"Model preferences and overrides ({PREFERENCES_PATH}) were not modified.")

    # The record stays "applying" until verification passes, so an interrupted run can be recovered.
    emit("Installed readiness check:")
    try:
        result = readiness_runner(target, environment)
    except Exception as error:
        _set_status(directory, record, "complete")
        emit(
            f"error: the installed readiness check could not run ({type(error).__name__}). The written files "
            f"were verified byte-for-byte, but the upgrade was not checked by readiness; it was kept. Backup: {directory}"
        )
        return 3
    report = result.stdout or ""
    if report:
        emit(report.rstrip("\n"))
    if result.stderr:
        print(result.stderr.rstrip("\n"), file=sys.stderr)
    failures = _upgrade_failures(report)
    if failures:
        emit("Post-upgrade verification FAILED for files this upgrade wrote; restoring the previous files:")
        for line in failures:
            emit(f"    {line}")
        _roll_back(target, directory, record, emit)
        return 1
    _set_status(directory, record, "complete")
    if result.returncode != 0:
        if "Verdict:" not in report:
            emit(f"The readiness check produced no verdict, so the upgrade could not be verified; it was kept. Backup: {directory}")
        else:
            emit(
                "Readiness is NOT READY only for reasons unrelated to the files this upgrade wrote "
                f"(see above); the upgrade was kept. Backup: {directory}"
            )
        return 3
    emit(f"The backup at {directory} may be deleted once you are satisfied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
