"""Preview and explicitly apply a managed-file refresh."""

from dataclasses import dataclass
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import uuid

from . import bundle

BACKUPS = ".factory/refresh-backups"
JOURNAL = "unfinished-update.json"
LEAD_PROFILES = {
    "copilot": ".github/agents/factory-lead.agent.md",
    "claude": ".claude/agents/factory-lead.md",
}


@dataclass(frozen=True)
class Entry:
    path: str
    classification: str
    owned: bool
    observed: bytes | None
    proposed: bytes
    recorded: str | None = None
    reason: str | None = None
    diff: str = ""
    preference: str = ""


@dataclass(frozen=True)
class Inspection:
    entries: tuple[Entry, ...]
    manifest: bytes | None
    records: dict
    manifest_problem: str | None
    written: frozenset = frozenset()  # (path, fingerprint) pairs written by an update that never finished


@dataclass(frozen=True)
class UpdatePlan:
    """What `specfactory update` does with an inspection: edited and unknown files are never replaced."""

    add: tuple[Entry, ...]
    update: tuple[Entry, ...]
    keep: tuple[Entry, ...]
    finish: tuple[Entry, ...]  # already replaced by an interrupted update, but not yet recorded
    conflicts: tuple[Entry, ...]


def _lf(data):
    return data.replace(b"\r\n", b"\n")


def _offered(records):
    """Return the paths that belong to the installed providers, including files new in this package.

    A provider is installed when its Factory Lead profile is recorded. Requiring a complete asset group
    instead would hide the files that older releases did not ship.
    """
    readiness = bundle.load_script("check_factory_readiness")
    return {
        *readiness.COMMON_MANAGED_FILES,
        *(path for provider, lead in LEAD_PROFILES.items() if lead in records
          for path in readiness.PROVIDER_FILES[provider]),
    }


def plan_update(inspection):
    fingerprint = bundle.load_script("check_factory_readiness").fingerprint
    offered = _offered(inspection.records)
    groups = {"add": [], "update": [], "keep": [], "finish": [], "conflicts": []}
    for entry in inspection.entries:
        if not entry.owned and entry.path not in offered:
            continue  # the user's own file for a provider that is not installed
        if entry.classification == "new":
            groups["add"].append(entry)
        elif entry.classification == "outdated":
            # Git may check a file out with other line endings; that alone is not an update.
            if _lf(entry.observed) != _lf(entry.proposed):
                groups["update"].append(entry)
        elif entry.classification == "customized":
            if _lf(entry.observed) == _lf(entry.proposed):
                groups["finish"].append(entry)
            elif ((entry.path, fingerprint(entry.observed)) in inspection.written
                  and (not entry.preference or entry.preference.startswith("Preserve"))):
                groups["update"].append(entry)  # an unfinished update wrote this, not the user
            else:
                groups["keep"].append(entry)
        elif entry.classification == "unchanged":
            if entry.reason:
                groups["finish"].append(entry)
        else:
            groups["conflicts"].append(entry)
    return UpdatePlan(**{name: tuple(entries) for name, entries in groups.items()})


def plan_fingerprint(inspection, version):
    """Identify a plan, so that another process applies it only if nothing has changed since."""
    def digest(data):
        return None if data is None else hashlib.sha256(data).hexdigest()

    content = [version, digest(inspection.manifest)] + [
        [e.path, e.classification, digest(e.observed), digest(e.proposed), e.reason]
        for e in inspection.entries
    ]
    return hashlib.sha256(json.dumps(content).encode("utf-8")).hexdigest()


def full_diff(entry):
    """Return the complete difference for one file, ignoring line endings."""
    def lines(data):
        return _lf(data or b"").decode("utf-8", errors="backslashreplace").splitlines(keepends=True)

    return "".join(
        line if line.endswith("\n") else line + "\n" for line in difflib.unified_diff(
            lines(entry.observed), lines(entry.proposed),
            fromfile=entry.path + " (installed)" if entry.observed is not None else "(new file)",
            tofile=entry.path + " (proposed)",
        )
    )


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result


def _safe_path(path):
    return (
        isinstance(path, str) and path
        and "\\" not in path and ":" not in path and "\0" not in path
        and all(part not in ("", ".", "..") and part.casefold() != ".git"
                and not part.endswith((" ", ".")) for part in path.split("/"))
    )


def inspect_current(root, children=()):
    """Inspect installed assets, plus package files that are new for the installed providers."""
    installer = bundle.load_script("install_factory")
    return inspect(root, installer._read_source_files("both"), children, installed_only=True)


def _model_proposal(path, current, proposed):
    """Preserve a simple frontmatter model scalar; flag other model syntax."""
    if not path.startswith(".github/agents/") or not path.endswith(".agent.md"):
        return proposed, "", False
    try:
        old = current.decode("utf-8")
        new = proposed.decode("utf-8")
    except UnicodeError:
        return proposed, "Cannot verify model preferences in a non-UTF-8 profile.", True

    def frontmatter(text):
        lines = text.splitlines(keepends=True)
        if not lines or lines[0].strip() != "---":
            return None, None
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        return lines, end

    model_key = r"""(?:model|"model"|'model')"""

    def simple_mapping(lines, end):
        # Only a flat mapping can be inspected without a lossless YAML parser.
        return all(
            not line.strip() or line.lstrip().startswith("#") or
            re.match(r"^(?:[A-Za-z_][A-Za-z0-9_-]*|" + model_key + r")\s*:", line)
            for line in lines[1:end]
        )

    new_lines, new_end = frontmatter(new)
    if new_end is None:
        if new.lstrip("\ufeff \t\r\n").startswith("---") or re.search(r"(?i)\bmodel\b", new):
            return proposed, "Ambiguous packaged model setting; replacement requires selection.", True
        new_models = []
    elif not simple_mapping(new_lines, new_end):
        return proposed, "Ambiguous packaged frontmatter or model setting; replacement requires selection.", True
    else:
        new_models = [i for i in range(1, new_end)
                      if re.match(r"^" + model_key + r"\s*:", new_lines[i])]

    old_lines, old_end = frontmatter(old)
    if old_end is None:
        if old.lstrip("\ufeff \t\r\n").startswith("---") or re.search(r"(?i)\bmodel\b", old):
            return proposed, "Ambiguous model setting; replacement requires selection.", True
        model_lines = []
    elif not simple_mapping(old_lines, old_end):
        return proposed, "Ambiguous frontmatter or model setting; replacement requires selection.", True
    else:
        model_lines = [line for line in old_lines[1:old_end]
                       if re.match(r"^" + model_key + r"\s*:", line)]
    if not model_lines:
        if new_models:
            return proposed, "The packaged model may change inherited preferences; replacement requires selection.", True
        return proposed, "", False
    model_value = r"""(?:[A-Za-z0-9][A-Za-z0-9._:/() -]*[A-Za-z0-9._:/()-]|[A-Za-z0-9]|"[A-Za-z0-9._:/() -]+"|'[A-Za-z0-9._:/() -]+')"""
    old_match = re.fullmatch(model_key + r":\s*(" + model_value + r")\s*\r?\n?", model_lines[0])
    if (len(model_lines) != 1 or old_match is None or new_end is None
            or len(new_models) > 1):
        return proposed, "Ambiguous model setting; replacement requires selection.", True
    if new_models and not re.fullmatch(model_key + r":\s*" + model_value + r"\s*\r?\n?", new_lines[new_models[0]]):
        return proposed, "Ambiguous packaged model setting; replacement requires selection.", True
    value = old_match.group(1)
    newline = "\r\n" if new_lines[0].endswith("\r\n") else "\n"
    line = f"model: {value}{newline}"
    if new_models:
        new_lines[new_models[0]] = line
    else:
        new_lines.insert(new_end, line)
    return "".join(new_lines).encode("utf-8"), f"Preserve model: {value}", False


def _inside_child(root, path, children):
    path_key = path.casefold()
    if any(path_key == child.casefold() or path_key.startswith(child.casefold().rstrip("/") + "/")
           for child in children):
        return True
    parent = Path(root)
    for part in path.split("/")[:-1]:
        parent = parent / part
        if os.path.lexists(parent / ".git"):
            return True
    return False


def inspect(root, assets, children=(), *, installed_only=False):
    """Classify package destinations without creating directories or changing metadata."""
    installer = bundle.load_script("install_factory")
    readiness = bundle.load_script("check_factory_readiness")
    root = str(root)
    if (any(not _safe_path(path) for path in assets)
            or len({path.casefold() for path in assets}) != len(assets)):
        raise ValueError("unsafe managed path")

    def observe(path):
        found = []
        state, reason = installer._classify(root, path, lambda data: found.append(data) or True)
        return state, reason, found[0] if found else None

    def in_child(path):
        return _inside_child(root, path, children)

    if in_child(readiness.MANIFEST_PATH):
        state, reason, manifest = "conflict", "manifest is inside a child repository", None
    else:
        state, reason, manifest = observe(readiness.MANIFEST_PATH)
    records = {}
    problem = None
    if state != "unchanged":
        problem = reason or "manifest is missing"
    else:
        try:
            document = json.loads(manifest.decode("utf-8"), object_pairs_hook=_unique_pairs)
            files = document.get("files") if isinstance(document, dict) else None
            if (
                type(document.get("version")) is not int or document["version"] != 1
                or not isinstance(files, dict)
                or not isinstance(document.get("source_revision"), str)
                or not document["source_revision"].strip()
                or any(not _safe_path(k) or not isinstance(v, str)
                       or re.fullmatch(r"sha256:[0-9a-f]{64}", v) is None
                       for k, v in files.items())
                or len({key.casefold() for key in files}) != len(files)
            ):
                raise ValueError("invalid version 1 records")
            records = files
        except (UnicodeError, ValueError, AttributeError, KeyError) as error:
            problem = f"invalid manifest: {error}"

    offered = _offered(records)  # absent, unrecorded files are offered only for installed providers
    entries = []
    for path, proposed in assets.items():
        if in_child(path):
            entries.append(Entry(path, "blocked", False, None, proposed, reason="child repository"))
            continue
        state, reason, current = observe(path)
        recorded = records.get(path)
        owned = recorded is not None
        if installed_only and not problem and not owned and state == "create" and path not in offered:
            continue
        diff = ""
        if state == "conflict":
            classification = "blocked"
        elif state == "create":
            classification = "new"
        elif not owned:
            classification = "unknown"
            reason = "ownership not established; inspect and move the file before retrying"
        elif current == proposed:
            classification = "unchanged"
            if readiness.fingerprint(current) != recorded:
                reason = "content matches package but differs from the recorded baseline; inspect interrupted changes"
        else:
            proposed, preference, ambiguous = _model_proposal(path, current, proposed)
            if current == proposed:
                classification = "unchanged"
                if readiness.fingerprint(current) != recorded:
                    reason = "content matches proposal but differs from the recorded baseline; inspect interrupted changes"
            elif readiness.fingerprint(current) == recorded and not ambiguous:
                classification = "outdated"
            else:
                classification = "customized"
            if classification == "customized" or preference:
                diff = "".join(difflib.unified_diff(
                    current.decode("utf-8", errors="backslashreplace").splitlines(keepends=True),
                    proposed.decode("utf-8", errors="backslashreplace").splitlines(keepends=True),
                    fromfile=path + " (installed)", tofile=path + " (proposed)",
                ))
            entries.append(Entry(path, classification, owned, current, proposed, recorded, reason, diff, preference))
            continue
        entries.append(Entry(path, classification, owned, current, proposed, recorded, reason, diff))
    return Inspection(tuple(entries), manifest, records, problem, _unfinished(root))


def _unfinished(root):
    """Read what updates that never finished had set out to write."""
    written = set()
    for path in Path(root, BACKUPS).glob(f"*/{JOURNAL}"):
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
            written.update((name, value) for name, value in document.items() if isinstance(value, str))
        except (OSError, ValueError, AttributeError):
            continue
    return frozenset(written)


def interrupted_manifest(root):
    """Return the newest saved install record, for a project whose own record is missing."""
    name = bundle.load_script("check_factory_readiness").MANIFEST_PATH
    base = Path(root, BACKUPS)
    saved = [*base.glob(f"*/displaced/{name.replace('/', '_')}.*"), *base.glob(f"*/{name}")]
    try:
        return max(saved, key=lambda path: path.stat().st_mtime_ns, default=None)
    except OSError:
        return None


def _long(path):
    """Backup paths are much longer than project paths, and Windows limits ordinary ones to 260 characters."""
    return bundle.load_script("upgrade_factory")._extended_path(path)


def _mkdirs(root, relative, children):
    installer = bundle.load_script("install_factory")
    if not _safe_path(relative) or _inside_child(root, relative + "/item", children):
        raise OSError(f"{relative}: unsafe or child-repository directory")
    current = _long(str(root))
    for part in relative.split("/"):
        current = os.path.join(current, part)
        problem = installer._ancestor_problem(current)
        if problem == "absent":
            os.mkdir(current)
            problem = installer._ancestor_problem(current)
        if problem is not None:
            raise OSError(f"{current}: {problem}")


def _observe(root, relative, children):
    if _inside_child(root, relative, children):
        raise OSError(f"{relative}: inside a child repository")
    installer = bundle.load_script("install_factory")
    found = []
    state, reason = installer._classify(root, relative, lambda data: found.append(data) or True)
    if state == "conflict":
        raise OSError(f"{relative}: {reason}")
    return found[0] if found else None


def _read_backup(path):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        return stream.read()


def _backup(root, directory, relative, data):
    """Create an exclusive backup and compare its read-back bytes with the original."""
    installer = bundle.load_script("install_factory")
    path = _long(os.path.join(root, *directory.split("/"), *relative.split("/")))
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0) | installer._O_BINARY
    fd = os.open(path, flags, 0o600)
    installer._write_all(fd, data)
    if _read_backup(path) != data:
        raise OSError(f"{relative}: backup read-back verification failed")
    return path


def _replacement(root, directory, relative, observed, proposed, children):
    """Stage and publish without discarding a destination that changes after preview."""
    upgrade = bundle.load_script("upgrade_factory")
    parent = relative.rpartition("/")[0]
    if parent:
        _mkdirs(root, parent, children)
    path = os.path.join(root, *relative.split("/"))

    def check():
        if _observe(root, relative, children) != observed:
            raise OSError(f"{relative}: destination changed after preview")

    check()
    if observed is None:
        upgrade._replace_file(path, proposed, check=check, create=True)
    else:
        _mkdirs(root, directory + "/displaced", children)
        backup_dir = _long(os.path.join(root, *directory.split("/")))
        try:
            upgrade._replace_file(
                path, proposed, check=check,
                displace=(backup_dir, relative, lambda data, info: data == observed),
            )
        except upgrade._Refused as error:
            raise OSError(str(error)) from error
    if _observe(root, relative, children) != proposed:
        raise OSError(f"{relative}: installed content could not be verified")


def _manifest_payload(document):
    return (json.dumps(document, indent=2, sort_keys=True) + "\n").encode("utf-8")


def apply(root, preview, selected, children=(), *, emit=print, update=False):
    """Apply reviewed actions with verified backups and conservative metadata.

    `update` applies `plan_update` instead of `selected`, and leaves a state that a later update can
    always finish, even if this one is interrupted.
    """
    installer = bundle.load_script("install_factory")
    readiness = bundle.load_script("check_factory_readiness")
    assets = installer._read_source_files("both")
    current = inspect(root, assets, children, installed_only=True)
    if current != preview:
        old = {entry.path: entry for entry in preview.entries}
        now = {entry.path: entry for entry in current.entries}
        changed = sorted(path for path in old.keys() | now.keys() if old.get(path) != now.get(path))
        if current.manifest != preview.manifest or current.manifest_problem != preview.manifest_problem:
            changed.append(readiness.MANIFEST_PATH)
        emit("Incomplete: changed after preview: " + ", ".join(changed or [readiness.MANIFEST_PATH]) +
             "; nothing was replaced.")
        return 1
    if preview.manifest_problem:
        emit(f"Incomplete: {readiness.MANIFEST_PATH}: {preview.manifest_problem}. Restore a valid manifest first.")
        return 1
    actions = [e for e in preview.entries if e.classification in ("new", "outdated")
               or (e.classification == "customized" and e.path in selected)]
    conflicts = [e.path for e in preview.entries
                 if e.classification in ("blocked", "unknown") or
                 (e.classification == "unchanged" and e.reason)]
    finish = ()
    if update:
        plan = plan_update(preview)
        actions = [*plan.add, *plan.update]
        conflicts = [entry.path for entry in plan.conflicts]
        finish = plan.finish
    if not actions and not finish:
        if conflicts:
            emit("Incomplete: unresolved conflicts.")
            return 1
        emit("No files require replacement.")
        return 0

    directory = BACKUPS + "/" + uuid.uuid4().hex[:12]
    records = dict(preview.records)
    manifest = preview.manifest
    interrupted = False
    failed = []
    completed = []
    try:
        _mkdirs(root, directory + "/" + readiness.MANIFEST_PATH.rpartition("/")[0], children)
        if _observe(root, readiness.MANIFEST_PATH, children) != preview.manifest:
            raise OSError("manifest changed after preview")
        _backup(root, directory, readiness.MANIFEST_PATH, preview.manifest)
        _backup(root, directory, ".gitignore", b"*\n")  # keep backups out of the user's commits
        if update:
            _backup(root, directory, JOURNAL, json.dumps(
                {entry.path: readiness.fingerprint(entry.proposed) for entry in actions}).encode("utf-8"))
        if update and any(entry.observed is None for entry in actions):
            # Record new files before creating them. Otherwise an interruption would leave files that
            # the next update could not recognize as its own.
            records.update((entry.path, readiness.fingerprint(entry.proposed))
                           for entry in actions if entry.observed is None)
            document = json.loads(preview.manifest.decode("utf-8"), object_pairs_hook=_unique_pairs)
            document["files"] = records
            manifest = _manifest_payload(document)
            _replacement(root, directory, readiness.MANIFEST_PATH, preview.manifest, manifest, children)
    except OSError as error:
        emit(f"Failed: {readiness.MANIFEST_PATH}: verified backup unavailable: {error}")
        emit(f"Incomplete. Available backup material: {os.path.join(root, *directory.split('/'))}")
        return 1

    for entry in actions:
        try:
            if _observe(root, readiness.MANIFEST_PATH, children) != manifest:
                raise OSError("manifest changed after preview")
            if _observe(root, entry.path, children) != entry.observed:
                raise OSError("destination changed after preview")
            if entry.observed is not None:
                parent = entry.path.rpartition("/")[0]
                _mkdirs(root, directory + ("/" + parent if parent else ""), children)
                _backup(root, directory, entry.path, entry.observed)
            _replacement(root, directory, entry.path, entry.observed, entry.proposed, children)
            records[entry.path] = readiness.fingerprint(entry.proposed)
            completed.append(entry.path)
            emit(f"Installed: {entry.path}")
        except (OSError, ValueError) as error:
            failed.append(entry.path)
            if entry.path not in preview.records:
                records.pop(entry.path, None)
            emit(f"Failed: {entry.path}: {error}")
        except KeyboardInterrupt:
            if not update:
                raise
            interrupted = True
            emit(f"Interrupted at: {entry.path}")
            break

    for entry in finish:
        records[entry.path] = readiness.fingerprint(entry.proposed)
    if completed or finish or manifest != preview.manifest:
        document = json.loads(preview.manifest.decode("utf-8"), object_pairs_hook=_unique_pairs)
        document["files"] = records
        mixed = bool(failed or conflicts or interrupted) or bool(
            set(records) - set(assets) - {readiness.WORKSPACE_MANIFEST_PATH}
        ) or any(
            e.classification == "customized" and e.path not in completed
            for e in preview.entries
        ) or any(
            records.get(e.path) != readiness.fingerprint(e.proposed)
            for e in preview.entries
        )
        document["source_revision"] = "mixed" if mixed else installer._source_revision(readiness.default_runner)
        # "mixed" hides the version, which is still needed to avoid replacing newer files with older ones.
        document["package"] = installer._source_revision(readiness.default_runner)
        payload = _manifest_payload(document)
        try:
            _replacement(root, directory, readiness.MANIFEST_PATH, manifest, payload, children)
            emit(f"Updated metadata: {readiness.MANIFEST_PATH}")
            if update:
                for journal in Path(root, BACKUPS).glob(f"*/{JOURNAL}"):
                    journal.unlink()  # everything written is now recorded
        except (OSError, ValueError) as error:
            failed.append(readiness.MANIFEST_PATH)
            emit(f"Failed: {readiness.MANIFEST_PATH}: {error}; installed files may not match the manifest.")
    backup_path = os.path.join(root, *directory.split("/"))
    emit(f"Backup: {backup_path}")
    emit("To restore, copy a backed-up path to its original location after inspecting both versions; "
         "reconcile the manifest record with any restored older file.")
    if interrupted:
        emit("Interrupted before every file was updated.")
        return 1
    if failed or conflicts:
        emit("Incomplete: resolve the reported conflicts or failures and inspect backups before retrying.")
        return 1
    emit("Refresh completed.")
    return 0
