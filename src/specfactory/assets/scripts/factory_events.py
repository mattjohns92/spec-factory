"""Record Factory story execution events, run checks transparently, and write execution reports.

Standard library only. Observational: recording never blocks delivery. ``record``, ``report`` and
``summary`` always exit 0 and print at most one warning on failure; ``run`` returns the command's own exit
status; ``hook`` records provider session and subagent lifecycle events, prints nothing and always
exits 0. No transcripts, prompts, command output, file contents, or environment values are stored.
"""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import statistics
import subprocess
import sys
import threading
import time
import uuid

ROOT = Path(__file__).resolve().parent.parent
ANALYTICS_DIR = ".factory/analytics"  # local state; a generated .gitignore keeps it untracked
ACTIVE_STORY = ANALYTICS_DIR + "/active-story.json"
UNASSIGNED = ANALYTICS_DIR + "/unassigned.jsonl"
EVENTS_NAME = "execution-events.jsonl"
REPORT_NAME = "execution-report.md"
FEATURE_POINTER = ".specify/feature.json"

RECORD_TYPES = (
    "story-start", "dispatch", "return", "cycle", "checkpoint", "owner-resume", "session-resume",
    "story-end",
)
PURPOSES = ("initial", "integration", "verification", "remediation")
CLASSES = (
    "focused-unit", "component", "integration", "e2e", "full-suite", "typecheck", "lint", "build",
    "other", "unknown",
)
EXPENSIVE_CLASSES = ("component", "integration", "e2e", "full-suite", "build")
EXPENSIVE_SECONDS = 60
REASONS = (
    "missing-implementation", "incorrect-implementation", "unmet-criterion", "regression",
    "inadequate-tests", "scope-violation", "requirements-gap", "invalid-qa-finding",
    "review-finding-dismissed", "tooling-failure", "missing-evidence", "delegation-failure",
    "unknown",
)
BASES = ("observed", "suspected")
NO_FINDER = "not recorded"
INTERRUPTIONS = ("usage-limit", "session-end", "unknown")  # why a dispatch-to-return interval was interrupted
LONG_INTERVAL_SECONDS = 4 * 3600  # an unmarked interval longer than this may include waiting; flagged, not altered
TEST_CLASSES = ("focused-unit", "component", "integration", "e2e", "full-suite")
PROVIDERS = ("claude", "copilot", "unknown")
ROLE_ALIASES = {
    "factorylead": "factory-lead", "lead": "factory-lead",
    "architect": "architect", "factoryarchitect": "architect",
    "engineer": "engineer", "factoryengineer": "engineer", "dev": "engineer", "developer": "engineer",
    "frontendengineer": "frontend-engineer", "frontend": "frontend-engineer",
    "backendengineer": "backend-engineer", "backend": "backend-engineer",
    "qaengineer": "qa-engineer", "qa": "qa-engineer", "factoryqa": "qa-engineer",
    "qualityassurance": "qa-engineer",
    "codereviewer": "code-reviewer", "codereview": "code-reviewer", "reviewer": "code-reviewer",
    "review": "code-reviewer", "cr": "code-reviewer",
    "uxdesigner": "ux-designer", "ux": "ux-designer", "uxdesign": "ux-designer", "designer": "ux-designer",
}
ENGINEERING_ROLES = ("engineer", "frontend-engineer", "backend-engineer")
DOC_SUFFIXES = (".md", ".markdown", ".rst", ".adoc")
ANALYTICS_EXCLUDES = (EVENTS_NAME, REPORT_NAME)
COMMAND_LIMIT = 200
TEXT_LIMIT = 200
CAPTURE_LIMIT = 8 * 1024 * 1024
HASH_FILE_LIMIT = 5 * 1024 * 1024
UNTRACKED_HASH_LIMIT = 2000
STORY_PATTERN = re.compile(r"(?:specs/)?([A-Za-z0-9][A-Za-z0-9._-]*)/(?:stories/)?(us-\d{3})/?", re.I)
SECRET_NAME = re.compile(
    r"(?i)(token|secret|passw(or)?d|pwd|api[-_]?key|access[-_]?key|auth|credential|private[-_]?key|cookie)")
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
URL_CREDENTIALS = re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^/\s@]+@")
BEARER = re.compile(r"(?i)\b(bearer|basic|token)\s+\S+")
# "Name: value" headers whose name looks secret; "::" (test selectors) and "://" (URLs) are not headers.
SECRET_HEADER = re.compile(
    r"(?i)(^|[\s\"'=])([A-Za-z0-9_-]*(?:token|secret|passw(?:or)?d|pwd|api[-_]?key|access[-_]?key|auth|"
    r"credential|private[-_]?key|cookie)[A-Za-z0-9_-]*)\s*:(?!:|//)\s*\S.*$")
# Inline code is recognised only for the program that runs it, so `tox -e`, `dotnet test -c`,
# `git -C`, `pip install -e`, and `pytest -c` are left alone.
SHELLS = ("bash", "sh", "zsh", "dash", "ksh", "fish")
INTERPRETERS = ("python", "python3", "py", "node", "deno", "ruby", "perl", "php") + SHELLS
NODE_CODE_OPTIONS = ("--eval", "-p", "--print")
EVAL_INTERPRETERS = ("node", "deno", "ruby", "perl")  # `-e` is code only for these; for shells it is errexit
POWERSHELLS = ("powershell", "pwsh")
# PowerShell accepts `-` or `/` and any unambiguous prefix; `-co` is accepted even though it also
# prefixes -ConfigurationName, so that over-hides rather than stores code.
POWERSHELL_COMMAND_OPTIONS = ("c", "cwa")  # the rest of the line is the command
POWERSHELL_ENCODED_OPTIONS = ("e", "ec", "enc")
# pass-through wrappers that hand over to the next program; value is the required subcommand
WRAPPERS = {"env": None, "npx": None, "uv": "run", "poetry": "run", "pipenv": "run", "hatch": "run",
            "pdm": "run", "conda": "run"}
WRAPPER_VALUE_OPTIONS = {  # wrapper options whose value is the next argument, before or after `run`
    "env": ("-u", "--unset", "-C", "--chdir"),
    "conda": ("-n", "--name", "-p", "--prefix", "--cwd"),
    "uv": ("--extra", "--group", "--with", "--from", "--index", "--python", "-p", "--project", "--directory",
           "--env-file", "--package"),
    "npx": ("-p", "--package"),
    "poetry": ("-C", "--directory", "-P", "--project"),
    "pipenv": ("-C", "--directory"),
    "hatch": ("-e", "--env"),
    "pdm": ("-C", "--directory", "-p", "--project"),
}
ENV_SPLIT_OPTIONS = ("-S", "--split-string")  # the value is a command line to split and run
NPX_CODE_OPTIONS = ("-c", "--call")  # the value is a shell command
CMD_COMMAND_OPTIONS = ("/c", "/k")  # the rest of the line is the command
USER_OPTIONS = ("-u", "--user")
HOME_PREFIX = re.compile(
    r"(?<![\w./\\-])(?:[A-Za-z]:[\\/](?:Users|Documents and Settings)[\\/]|/home/|/Users/)[^\\/\s\"';:=]+",
    re.I)
LOCK_OFFSET = 2 ** 31 - 2  # a byte far beyond any events file, locked to serialise appends
LOCK_ATTEMPTS = 200
LOCK_DELAY = 0.025
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
TEST_RESULTS = re.compile(  # an outcome that reports test results, e.g. "1248 unit" or "suites pass"
    r"(?i)\b\d+(?:/\d+)?\s+(?:unit|integration|browser|e2e|tests?|passed)\b|\b(?:suites?|tests?|checks?)\s+pass")
FAILED_OUTCOME = re.compile(
    r"(?i)(?<!\b0 )(?<!\bno )\b(failed|incomplete|blocked|error|timed out|not completed|did not complete)\b")


class RecordingError(Exception):
    pass


def warn(message):
    try:
        print(f"factory_events: warning: {message}", file=sys.stderr, flush=True)
    except Exception:
        pass


def now():
    return datetime.now(timezone.utc)


def stamp(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def parse_stamp(value):
    if not isinstance(value, str):
        return None
    try:
        moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        return None
    return moment.astimezone(timezone.utc)


def clip(text, limit=TEXT_LIMIT):
    if text is None:
        return None
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


# --- story key and active story -------------------------------------------------------------


def _feature_pointer(root):
    try:
        data = json.loads((root / FEATURE_POINTER).read_text(encoding="utf-8"))
        value = data.get("feature_directory") if isinstance(data, dict) else None
    except (OSError, UnicodeError, ValueError):
        return None
    if isinstance(value, str) and value.strip():
        return Path(value.strip()).name
    return None


def resolve_story(root, value):
    """Return (story key, story directory relative to root) or raise RecordingError."""
    text = str(value or "").strip().replace("\\", "/")
    if re.fullmatch(r"(?i)us-\d{3}", text):
        feature = _feature_pointer(root)
        if not feature:
            raise RecordingError(f"cannot resolve story {text!r}: no feature in {FEATURE_POINTER}; "
                                 "pass <feature>/us-NNN")
        text = f"{feature}/{text}"
    match = STORY_PATTERN.fullmatch(text)
    if not match:
        raise RecordingError(f"invalid story {value!r}; expected <feature>/us-NNN or "
                             "specs/<feature>/stories/us-NNN")
    feature, story = match.group(1), match.group(2).lower()
    if not (root / "specs" / feature).is_dir():
        raise RecordingError(f"feature directory specs/{feature} does not exist")
    return f"{feature}/{story}", f"specs/{feature}/stories/{story}"


def read_active(root):
    try:
        data = json.loads((root / ACTIVE_STORY).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def analytics_dir(root):
    """Create the local analytics folder with a self-ignoring .gitignore and return it."""
    path = root / ANALYTICS_DIR
    path.mkdir(parents=True, exist_ok=True)
    ignore = path / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")
    return path


def write_active(root, data):
    path = analytics_dir(root) / Path(ACTIVE_STORY).name
    temporary = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        for attempt in range(20):
            try:
                os.replace(temporary, path)
                break
            except PermissionError:  # Windows: another process is replacing or reading it
                if attempt == 19:
                    raise
                time.sleep(LOCK_DELAY)
    finally:
        try:
            temporary.unlink()
        except OSError:
            pass


def clear_active(root):
    try:
        (root / ACTIVE_STORY).unlink()
    except FileNotFoundError:
        pass


def event_path(root, story_dir):
    if story_dir:
        return root / story_dir / EVENTS_NAME
    return analytics_dir(root) / Path(UNASSIGNED).name


def _lock(descriptor, acquire):
    """Take or release a short advisory lock that serialises appends from concurrent processes."""
    if os.name == "nt":
        import msvcrt
        os.lseek(descriptor, LOCK_OFFSET, os.SEEK_SET)
        msvcrt.locking(descriptor, msvcrt.LK_NBLCK if acquire else msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(descriptor, (fcntl.LOCK_EX | fcntl.LOCK_NB) if acquire else fcntl.LOCK_UN)


def append_event(root, event, story_dir):
    """Append one event line with a single binary write under a bounded advisory lock."""
    path = event_path(root, story_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(event, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0)
    descriptor = os.open(path, flags, 0o644)
    try:
        for attempt in range(LOCK_ATTEMPTS):
            try:
                _lock(descriptor, True)
                break
            except OSError:
                if attempt == LOCK_ATTEMPTS - 1:
                    raise RecordingError(f"{path.name} stayed locked by another process; event not appended")
                time.sleep(LOCK_DELAY)
        try:
            os.lseek(descriptor, 0, os.SEEK_END)
            written = 0
            while written < len(data):
                written += os.write(descriptor, data[written:])
        finally:
            _lock(descriptor, False)
    finally:
        os.close(descriptor)
    return path


def normalize_role(role):
    """Map role aliases (case- and separator-insensitive) to canonical names; keep unknown roles."""
    if not isinstance(role, str) or not role.strip():
        return None
    key = re.sub(r"[\s_\-.]+", "", role.strip().lower())
    return ROLE_ALIASES.get(key, clip(role.strip(), 40))


def base_event(active, event_type, story_key, provider=None, session=None, role=None):
    return {
        "id": uuid.uuid4().hex,
        "ts": stamp(now()),
        "session": session or active.get("session") or "unknown",
        "provider": provider or active.get("provider") or "unknown",
        "story": story_key,
        "type": event_type,
        "role": normalize_role(role),
    }


def _inside_root(root, relative):
    try:
        if Path(relative).is_absolute() or re.match(r"^[A-Za-z]:", relative):
            return False
        (root / relative).resolve().relative_to(root.resolve())
    except (OSError, RuntimeError, ValueError):
        return False
    return True


def current_story(root, active, explicit=None, quiet=False):
    """Return (story key, story dir) for an event; (None, None) means unassigned. A recorded story
    directory outside the repository is not trusted: the event is unassigned, with a warning."""
    if explicit:
        return resolve_story(root, explicit)
    key, story_dir = active.get("story"), active.get("dir")
    if isinstance(key, str) and isinstance(story_dir, str):
        if not _inside_root(root, story_dir):
            if not quiet:
                warn(f"ignoring the active story in {ACTIVE_STORY}: its directory is outside the repository")
            return None, None
        if (root / story_dir).parent.parent.is_dir():
            return key, story_dir
    return None, None


# --- record ---------------------------------------------------------------------------------


def record(root, args):
    active = read_active(root)
    provider = args.provider
    if provider is not None and provider not in PROVIDERS:
        warn(f"unknown provider {provider!r}; recorded as unknown")
        provider = "unknown"
    if args.type in ("story-start", "session-resume"):
        if args.type == "story-start":
            if not args.story:
                raise RecordingError("story-start needs --story <feature>/us-NNN")
            key, story_dir = resolve_story(root, args.story)
        else:
            key, story_dir = current_story(root, active, args.story)
            if key is None:
                raise RecordingError("session-resume needs an active story or --story")
        session = args.session or uuid.uuid4().hex[:12]
        provider = provider or active.get("provider") or "unknown"
        (root / story_dir).mkdir(parents=True, exist_ok=True)
        active = {"story": key, "dir": story_dir, "session": session, "provider": provider,
                  "updated": stamp(now())}
        write_active(root, active)
    else:
        key, story_dir = current_story(root, active, args.story)
        if args.type == "story-end" and key is None:
            raise RecordingError("story-end needs an active story or --story")
    event = base_event(active, args.type, key, provider, args.session, args.role)
    if args.purpose:
        purpose = args.purpose
        if purpose not in PURPOSES:
            warn(f"unknown purpose {purpose!r}; recorded as unknown")
            purpose = "unknown"
        event["purpose"] = purpose
    if args.summary:
        event["summary"] = clip(redact_text(args.summary))
    if args.outcome:
        event["outcome"] = clip(redact_text(args.outcome))
    if args.type == "cycle" or args.reason:
        reason = args.reason or "unknown"
        if reason not in REASONS:
            warn(f"reason {reason!r} is not in the classification list; recorded as unknown")
            reason = "unknown"
        event["reason"] = reason
    if args.basis:
        basis = args.basis
        if basis not in BASES:
            warn(f"unknown basis {basis!r}; recorded as unknown")
            basis = "unknown"
        event["basis"] = basis
    if args.found_by is not None:
        if args.type != "cycle":
            warn("--found-by applies only to a cycle; ignored")
        elif normalize_role(args.found_by):
            event["found_by"] = normalize_role(args.found_by)
    if args.interrupted is not None:
        if args.type != "return":
            warn("--interrupted applies only to a return; ignored")
        else:
            interrupted = args.interrupted
            if interrupted not in INTERRUPTIONS:
                warn(f"unknown interruption {interrupted!r}; recorded as unknown")
                interrupted = "unknown"
            event["interrupted"] = interrupted
    append_event(root, event, story_dir)
    if key is None:
        warn(f"no active story; event recorded as unassigned in {UNASSIGNED}")
    elif args.type == "story-start":
        print(f"factory_events: active story {key}")
    elif args.type == "story-end":
        if read_active(root).get("story") == key:
            clear_active(root)
        print(f"factory_events: story {key} ended; later events are unassigned until the next story-start")


# --- redaction ------------------------------------------------------------------------------


def _opaque(token):
    if len(token) < 24 or not re.fullmatch(r"[A-Za-z0-9+/=_\-.]+", token):
        return False
    if re.fullmatch(r"[0-9a-fA-F]{24,}", token):
        return True
    if token.startswith("eyJ") or re.match(r"(gh[pousr]|sk|xox[abp]|AKIA)[-_]?", token):
        return True
    kinds = sum(bool(re.search(pattern, token)) for pattern in ("[a-z]", "[A-Z]", "[0-9]"))
    digits = sum(character.isdigit() for character in token)
    return kinds == 3 and digits >= 4


def redact_text(text):
    text = URL_CREDENTIALS.sub(r"\1[redacted]@", str(text))
    text = BEARER.sub(lambda match: match.group(1) + " [redacted]", text)
    return "".join("[redacted]" if _opaque(part) else part for part in re.split(r"(\s+)", text))


def _shorten_path(token):
    """Replace the home directory, or any user-profile prefix, anywhere in a token with ~."""
    home = str(Path.home())
    if home and len(home) > 3:
        token = re.sub(re.escape(home), lambda match: "~", token, flags=re.I)
    return HOME_PREFIX.sub("~", token)


def _redact_fragment(token):
    """Redact credentials inside one command argument, which may itself contain spaces."""
    token = _shorten_path(token)
    token = URL_CREDENTIALS.sub(r"\1[redacted]@", token)
    token = SECRET_HEADER.sub(lambda match: f"{match.group(1)}{match.group(2)}: [redacted]", token)
    token = BEARER.sub(lambda match: match.group(1) + " [redacted]", token)
    if _opaque(token):
        return "[redacted]"
    if "=" in token:
        name, _, value = token.partition("=")
        if _opaque(value):
            return f"{name}=[redacted]"
    if re.search(r"\s", token):
        token = redact_text(token)
    return token


def _hide_credential(token):
    """Hide the password of a user:password value; leave drive paths and URLs to other rules."""
    if re.match(r"[A-Za-z]:[\\/]", token) or "://" in token:
        return token
    user, separator, _ = token.partition(":")
    return f"{user}:[redacted]" if separator else token


def _program(token):
    name = re.split(r"[\\/]", token)[-1].lower()
    name = name[:-4] if name.endswith(".exe") else name
    return "python" if re.fullmatch(r"python\d+(\.\d+)*", name) else name


def _inline_code(program, name):
    """Return None, "next" (the next argument is code), or "rest" (the rest of the line is code)."""
    lowered = name.lower()
    if program == "cmd":
        return "rest" if lowered in CMD_COMMAND_OPTIONS else None
    if program in POWERSHELLS:
        body = lowered[1:] if lowered[:1] in ("-", "/") else ""
        if body in POWERSHELL_COMMAND_OPTIONS or (len(body) >= 2 and "commandwithargs".startswith(body)):
            return "rest"
        if body in POWERSHELL_ENCODED_OPTIONS or (len(body) >= 2 and "encodedcommand".startswith(body)):
            return "next"
        return None
    if program == "npx":
        return "next" if name in NPX_CODE_OPTIONS else None
    if program not in INTERPRETERS:
        return None
    if name == "-c" or (name == "-e" and program in EVAL_INTERPRETERS):
        return "next"
    if program == "node" and name in NODE_CODE_OPTIONS:
        return "next"
    if (program == "php" and name == "-r") or (program == "perl" and name == "-E"):
        return "next"
    if program in SHELLS and re.fullmatch(r"-[A-Za-z]+c", name):  # combined flags such as -lc
        return "next"
    if program in ("python", "py") and re.fullmatch(r"-[A-VYZa-z][A-Za-z]*c", name):  # such as -Bc
        return "next"
    return None


def _split_command_line(text):
    try:
        return shlex.split(text)
    except ValueError:
        return text.split()


def _env_split(token, following):
    """Return (option, value, consumed) when `token` is env's -S/--split-string, else None."""
    name, separator, value = token.partition("=")
    if name == "--split-string":
        if separator:
            return name, value, 1
        return (name, following, 2) if following is not None else None
    if token == "-S":
        return (token, following, 2) if following is not None else None
    if token.startswith("-S"):
        return "-S", token[2:], 1
    return None


def _handover(argv):
    """Return (index, argv): the program that runs after pass-through wrappers such as `env` or
    `uv run`, and the arguments with any `env -S` command line split into words."""
    argv = [str(token) for token in argv]
    start = 0
    while start < len(argv):
        program = _program(argv[start])
        if program not in WRAPPERS:
            return start, argv
        index = start + 1
        subcommand = WRAPPERS[program]
        values = WRAPPER_VALUE_OPTIONS.get(program, ())
        if subcommand:  # options such as `uv --quiet run` or `hatch -e env run` may come first
            while index < len(argv) and argv[index].startswith("-"):
                index += 2 if argv[index] in values else 1
            if index >= len(argv) or argv[index].lower() != subcommand:
                return start, argv
            index += 1
        while index < len(argv):
            token = argv[index]
            split = None
            if program == "env":
                split = _env_split(token, argv[index + 1] if index + 1 < len(argv) else None)
            if program == "env" and ASSIGNMENT.match(token):
                index += 1
            elif split:
                option, value, consumed = split
                argv[index:index + consumed] = [option] + _split_command_line(value)
                index += 1
            elif program == "npx" and token.partition("=")[0] in NPX_CODE_OPTIONS:
                return start, argv  # npx runs the value as a shell command
            elif token.startswith("-"):
                index += 2 if token in values else 1
            else:
                break
        if index >= len(argv):
            return start, argv
        start = index
    return start, argv


def redact_command(argv):
    """Return a bounded, single-line command with secrets, inline code, and home paths removed."""
    words = []
    hide_next = None
    start, argv = _handover(argv)
    program = _program(argv[start]) if argv else ""
    module_seen = False  # after `python -m module`, options belong to the module
    for index, raw in enumerate(argv):
        token = str(raw)
        if hide_next == "secret":
            words.append("[redacted]")
            hide_next = None
            continue
        if hide_next == "code":
            words.append("[inline code]")
            hide_next = None
            continue
        if hide_next == "user":
            hide_next = None
            if not token.startswith("-"):
                token = _hide_credential(token)
        if "\n" in token or "\r" in token:
            words.append("[inline code]")
            continue
        if ASSIGNMENT.match(token) and not token.startswith("-"):
            continue
        if index == 0:
            token = Path(token).name or token
        if index > start and token[:1] in ("-", "/") and not module_seen:
            name, separator, value = token.partition("=")
            inline = _inline_code(program, name)
            if inline:
                words.append(f"{name}=[inline code]" if separator else name)
                if inline == "rest":  # nothing after it is stored
                    if not separator and index < len(argv) - 1:
                        words.append("[inline code]")
                    break
                hide_next = None if separator else "code"
                continue
            module_seen = program in ("python", "py") and name == "-m"
        if token.startswith("-") and index > 0:
            name, separator, value = token.partition("=")
            if name in USER_OPTIONS:
                if separator:
                    token = f"{name}={_hide_credential(value)}"
                else:
                    hide_next = "user"
            elif SECRET_NAME.search(name):
                if separator:
                    words.append(f"{name}=[redacted]")
                else:
                    words.append(name)
                    hide_next = "secret"
                continue
        token = _redact_fragment(token)
        token = " ".join(token.split()) if re.search(r"\s", token) else token
        words.append(f'"{token}"' if " " in token else token)
    command = " ".join(words)
    return command if len(command) <= COMMAND_LIMIT else command[: COMMAND_LIMIT - 3] + "..."


# --- tree fingerprint -----------------------------------------------------------------------


def _git(root, *arguments):
    environment = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    completed = subprocess.run(
        ["git", "-c", "core.quotepath=off", "-C", str(root), *arguments],
        stdin=subprocess.DEVNULL, capture_output=True, env=environment, timeout=60,
    )
    if completed.returncode != 0:
        raise RecordingError("git query failed")
    return completed.stdout


def _excluded(path):
    path = path.strip().strip('"').replace("\\", "/")
    return path.startswith(".factory/") or path.rsplit("/", 1)[-1] in ANALYTICS_EXCLUDES


def _is_doc(path):
    return path.strip().strip('"').lower().endswith(DOC_SUFFIXES)


def tree_fingerprints(root):
    """Return (tree, code_tree): hashes of the working tree and of its non-documentation part."""
    try:
        if _git(root, "rev-parse", "--is-inside-work-tree").strip() != b"true":
            return "unknown", "unknown"
        try:
            head = _git(root, "rev-parse", "HEAD").strip()
        except RecordingError:
            head = b"no-head"
        excludes = [":(exclude,glob)**/" + name for name in ANALYTICS_EXCLUDES] + [":(exclude).factory"]
        docs = [f":(exclude,glob)**/*{suffix}" for suffix in DOC_SUFFIXES]
        status = _git(root, "status", "--porcelain", "-uall").decode("utf-8", "replace").splitlines()
        status = [line for line in status if not _excluded(line[3:].split(" -> ")[-1])]
        untracked = [line[3:].strip().strip('"') for line in status if line.startswith("?? ")]
        full = hashlib.sha256(head)
        code = hashlib.sha256(head)
        for line in status:
            full.update(line.encode() + b"\n")
            if not _is_doc(line[3:].split(" -> ")[-1]):
                code.update(line.encode() + b"\n")
        refs = (["HEAD"],) if head != b"no-head" else (["--cached"], [])
        for ref in refs:
            full.update(_git(root, "diff", "--binary", *ref, "--", ".", *excludes))
            code.update(_git(root, "diff", "--binary", *ref, "--", ".", *excludes, *docs))
        for index, relative in enumerate(sorted(untracked)):
            digest = _file_digest(root / relative, by_content=index < UNTRACKED_HASH_LIMIT)
            full.update(relative.encode() + digest)
            if not _is_doc(relative):
                code.update(relative.encode() + digest)
        return full.hexdigest()[:16], code.hexdigest()[:16]
    except (OSError, subprocess.SubprocessError, RecordingError, ValueError):
        return "unknown", "unknown"


def _file_digest(path, by_content=True):
    try:
        info = path.stat()
        if not by_content or info.st_size > HASH_FILE_LIMIT:
            return f"{info.st_size}:{info.st_mtime_ns}".encode()
        return hashlib.sha256(path.read_bytes()).digest()
    except OSError:
        return b"unreadable"


# --- test count parsers ---------------------------------------------------------------------


def _ints(pattern, text, flags=0):
    return [tuple(int(group or 0) for group in match.groups()) for match in re.finditer(pattern, text, flags)]


def parse_counts(text):
    """Recognise common test-runner summaries. Returns a dict or None when unrecognised."""
    text = ANSI.sub("", text)
    # dotnet test (classic and newer summary formats)
    rows = _ints(r"(?:Passed|Failed)!\s+-\s+Failed:\s*(\d+),\s*Passed:\s*(\d+),\s*Skipped:\s*(\d+),\s*Total:\s*(\d+)", text)
    if rows:
        failed, passed, skipped, total = (sum(row[i] for row in rows) for i in range(4))
        return {"runner": "dotnet", "total": total, "passed": passed, "failed": failed, "skipped": skipped}
    rows = _ints(r"Test summary:\s*total:\s*(\d+),\s*failed:\s*(\d+),\s*succeeded:\s*(\d+),\s*skipped:\s*(\d+)", text, re.I)
    if rows:
        total, failed, passed, skipped = rows[-1]
        return {"runner": "dotnet", "total": total, "passed": passed, "failed": failed, "skipped": skipped}
    # Jest
    match = None
    for match in re.finditer(r"^Tests:\s+(.*?(\d+) total)\s*$", text, re.M):
        pass
    if match:
        parts = dict((name, int(number)) for number, name in re.findall(r"(\d+) (failed|skipped|passed|todo|total)", match.group(1)))
        return {"runner": "jest", "total": parts.get("total", 0), "passed": parts.get("passed", 0),
                "failed": parts.get("failed", 0), "skipped": parts.get("skipped", 0) + parts.get("todo", 0)}
    # Vitest
    match = None
    for match in re.finditer(r"^\s*Tests\s+((?:\d+ \w+(?: \| )?)+)\s*\((\d+)\)\s*$", text, re.M):
        pass
    if match:
        parts = dict((name, int(number)) for number, name in re.findall(r"(\d+) (\w+)", match.group(1)))
        return {"runner": "vitest", "total": int(match.group(2)), "passed": parts.get("passed", 0),
                "failed": parts.get("failed", 0), "skipped": parts.get("skipped", 0) + parts.get("todo", 0)}
    # pytest
    match = None
    for match in re.finditer(r"^=*\s*((?:\d+ (?:passed|failed|skipped|errors?|xfailed|xpassed|deselected|warnings?)(?:, )?)+) in [\d.]+s", text, re.M):
        pass
    if match:
        parts = {}
        for number, name in re.findall(r"(\d+) (\w+)", match.group(1)):
            name = "error" if name.startswith("error") else name
            parts[name] = parts.get(name, 0) + int(number)
        passed = parts.get("passed", 0) + parts.get("xpassed", 0)
        failed = parts.get("failed", 0) + parts.get("error", 0)
        skipped = parts.get("skipped", 0) + parts.get("xfailed", 0)
        return {"runner": "pytest", "total": passed + failed + skipped, "passed": passed,
                "failed": failed, "skipped": skipped}
    # unittest
    ran = re.findall(r"^Ran (\d+) tests? in [\d.]+s", text, re.M)
    if ran:
        total = int(ran[-1])
        verdicts = re.findall(r"^(OK|FAILED)(?: \(([^)]*)\))?\s*$", text, re.M)
        if not verdicts:
            return None
        details = dict((name, int(number)) for name, number in re.findall(r"(\w+)=(\d+)", verdicts[-1][1]))
        failed = details.get("failures", 0) + details.get("errors", 0) + details.get("unexpected_successes", 0)
        skipped = details.get("skipped", 0) + details.get("expected_failures", 0)
        return {"runner": "unittest", "total": total, "passed": max(total - failed - skipped, 0),
                "failed": failed, "skipped": skipped}
    # go test (verbose)
    results = re.findall(r"^\s*--- (PASS|FAIL|SKIP): ", text, re.M)
    if results:
        passed, failed, skipped = (results.count(kind) for kind in ("PASS", "FAIL", "SKIP"))
        return {"runner": "go", "total": len(results), "passed": passed, "failed": failed, "skipped": skipped}
    return None


# --- run ------------------------------------------------------------------------------------


class _Pump(threading.Thread):
    """Copy a child stream to our own stream as it arrives, keeping a bounded transient copy."""

    def __init__(self, source, target):
        super().__init__(daemon=True)
        self.source, self.target = source, target
        self.chunks, self.size, self.truncated = [], 0, False

    def run(self):
        while True:
            try:
                data = self.source.read1(65536)
            except (OSError, ValueError):
                break
            if not data:
                break
            try:
                self.target.write(data)
                self.target.flush()
            except (OSError, ValueError):
                pass
            self.chunks.append(data)
            self.size += len(data)
            while self.size > CAPTURE_LIMIT and len(self.chunks) > 1:
                self.size -= len(self.chunks.pop(0))
                self.truncated = True

    def text(self):
        return b"".join(self.chunks).decode("utf-8", "replace")


def _stream(name):
    stream = getattr(sys, name)
    return getattr(stream, "buffer", stream)


def _exit_status(returncode):
    if returncode is None:
        return 130
    if returncode < 0:  # POSIX: killed by signal
        return 128 + (-returncode)
    return returncode


def split_run_arguments(argv):
    if "--" not in argv:
        return argv, []
    index = argv.index("--")
    return argv[:index], argv[index + 1:]


def run(root, options, command):
    try:
        tree, code_tree = tree_fingerprints(root)
    except Exception:  # fingerprinting must never prevent the check
        tree, code_tree = "unknown", "unknown"
    started_at = now()  # immediately before the child starts, after fingerprinting
    started = time.monotonic()
    outcome, returncode, pumps = "completed", None, []
    try:
        executable = shutil.which(command[0]) or command[0]
        process = subprocess.Popen([executable, *command[1:]], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError:
        print(f"factory_events: command not found: {command[0]}", file=sys.stderr, flush=True)
        outcome, returncode = "not-started", 127
        process = None
    except OSError as error:
        print(f"factory_events: command could not start: {error.strerror or error}", file=sys.stderr, flush=True)
        outcome, returncode = "not-started", 126
        process = None
    except Exception as error:  # e.g. ValueError for an embedded null character
        print(f"factory_events: command could not start ({type(error).__name__}: {error})",
              file=sys.stderr, flush=True)
        outcome, returncode = "not-started", 126
        process = None
    if process is not None:
        pumps = [_Pump(process.stdout, _stream("stdout")), _Pump(process.stderr, _stream("stderr"))]
        for pump in pumps:
            pump.start()
        try:
            returncode = process.wait()
        except KeyboardInterrupt:
            outcome = "interrupted"
            try:
                returncode = process.wait(timeout=10)
            except (KeyboardInterrupt, subprocess.TimeoutExpired):
                process.kill()
                returncode = process.wait()
        for pump in pumps:
            pump.join(timeout=5)
    duration_ms = int((time.monotonic() - started) * 1000)
    status = _exit_status(returncode)
    try:
        _record_run(root, options, command, started_at, duration_ms, status, outcome,
                    tree, code_tree, pumps)
    except (Exception, KeyboardInterrupt) as error:  # recording must not change the exit status
        warn(f"check run not recorded ({type(error).__name__}: {error})")
    return status


def _record_run(root, options, command, started_at, duration_ms, status, outcome,
                tree, code_tree, pumps):
    counts = None
    if pumps:
        counts = parse_counts("\n".join(pump.text() for pump in pumps))
        # A truncated capture can undercount runners that report per test rather than a summary.
        if counts and counts.get("runner") == "go" and any(pump.truncated for pump in pumps):
            counts = None
        for pump in pumps:
            pump.chunks = []  # output is never stored
    active = read_active(root)
    key, story_dir = current_story(root, active)
    check_class = options.check_class if options.check_class in CLASSES else "unknown"
    event = base_event(active, "check", key, role=options.role)
    event.update({
        "ts": stamp(started_at),
        "class": check_class,
        "command": redact_command(command),
        "duration_ms": duration_ms,
        "exit": status,
        "outcome": outcome,
        "counts": counts,
        "tree": tree,
        "code_tree": code_tree,
    })
    # Optional free text saying why the run was made (Feature 027): metadata only, never validated
    # against a list, and stored only when given. Distinct from the cycle reason of `record --reason`.
    reason = getattr(options, "reason", None)
    reason = clip(redact_text(reason)) if isinstance(reason, str) else None
    if reason:
        event["reason"] = reason
    # Lead events may be appended while the check runs; "end" bounds them for clock-anomaly detection.
    event["end"] = stamp(now())
    append_event(root, event, story_dir)
    if key is None:
        warn(f"no active story; check run recorded as unassigned in {UNASSIGNED}")


# --- provider hooks (US-002) ----------------------------------------------------------------

# Only lifecycle events are used: tool events give no success exit code, Copilot gives no tool
# duration, and running a hook on every tool call adds noticeable overhead.
HOOK_EVENTS = {
    "sessionstart": "hook-session-start", "sessionend": "hook-session-end",
    "subagentstart": "hook-agent-start", "subagentstop": "hook-agent-stop",
}
HOOK_PROVIDERS = ("claude", "copilot")
HOOK_ROLE_FIELDS = ("agent_type", "agentType", "agentName", "agent_name", "agentDisplayName")
KNOWN_ROLES = frozenset(ROLE_ALIASES.values())
KNOWN_TYPES = frozenset(RECORD_TYPES + ("check",) + tuple(HOOK_EVENTS.values()))


def _hook_value(payload, *names):
    for name in names:
        value = payload.get(name)
        if isinstance(value, str) and value.strip():
            return clip(value.strip(), 100)
    return None


def _hook_provider(payload, hinted):
    """Detect the provider from the payload shape: Copilot always sends a `timestamp` (also in the
    payloads in Claude format that it sends to .claude/settings*.json hooks) and uses camelCase ids."""
    if "timestamp" in payload or any(name in payload for name in ("sessionId", "agentId", "hookEventName")):
        return "copilot"
    if "session_id" in payload or "hook_event_name" in payload:
        return "claude"
    return hinted if hinted in HOOK_PROVIDERS else "unknown"


def _hook_time(payload, provider):
    """Copilot's event timestamp (epoch ms or ISO 8601); otherwise, and for Claude, our own clock."""
    if provider == "copilot":
        value = payload.get("timestamp")
        if isinstance(value, str) and re.fullmatch(r"\s*\d{9,16}(\.\d+)?\s*", value):
            value = float(value)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            try:
                return datetime.fromtimestamp(value / 1000 if value > 1e11 else value, timezone.utc)
            except (OverflowError, OSError, ValueError):
                return now()
        moment = parse_stamp(value)
        if moment is not None:
            return moment
    return now()


def _hook_role(payload):
    roles = [normalize_role(payload.get(name)) for name in HOOK_ROLE_FIELDS]
    roles = [role for role in roles if role]
    for role in roles:
        if role in KNOWN_ROLES:
            return role
    return roles[0] if roles else None


def hook(root, hinted, event_name, raw):
    """Record one session or subagent lifecycle event from a provider hook payload. Only ids, the
    role, the event type, and the time are stored; prompts, responses and transcript paths are not."""
    payload = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(payload, dict):
        return
    name = event_name or payload.get("hook_event_name") or payload.get("hookEventName")
    kind = HOOK_EVENTS.get(re.sub(r"[^a-z]", "", str(name or "").lower()))
    if kind is None:
        return
    provider = _hook_provider(payload, hinted)
    session = _hook_value(payload, "session_id", "sessionId")
    agent = _hook_value(payload, "agent_id", "agentId")
    if kind.startswith("hook-agent") and agent is None:
        return  # a subagent event that cannot be paired or de-duplicated is not recorded
    if session is not None:
        # The same event reaches us from up to three hook sources on Copilot; one id collapses them.
        identity = f"hook|{session}|{agent or ''}|{kind}"
        if kind == "hook-session-start":
            # startup, resume, compact or clear: a resumed session keeps its id but is a new start
            identity += f"|{_hook_value(payload, 'source') or ''}"
        event_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:32]
    else:
        event_id = uuid.uuid4().hex
    active = read_active(root)
    key, story_dir = current_story(root, active, quiet=True)
    event = {
        "id": event_id,
        "ts": stamp(_hook_time(payload, provider)),
        "session": session or "unknown",
        "provider": provider,
        "story": key,
        "type": kind,
        "role": _hook_role(payload),
        "source": "hook",
    }
    if agent is not None:
        event["agent"] = agent
    append_event(root, event, story_dir)


def hook_main(root, arguments):
    """Entry point for provider hooks: never writes to stdout, never raises, and always exits 0."""
    try:
        hinted = arguments[0].lower() if arguments else None
        event_name = arguments[1] if len(arguments) > 1 else None
        stream = sys.stdin
        if stream is None or stream.isatty():
            return 0
        raw = getattr(stream, "buffer", stream).read()
        if isinstance(raw, str):
            raw = raw.encode("utf-8")
        if raw.strip():
            hook(root, hinted, event_name, raw)
    except BaseException:  # recording must never affect the provider session
        pass
    return 0


# --- check scope (Feature 026) --------------------------------------------------------------

# Test runners, with the subcommand that runs tests (empty: the program itself runs them). A runner
# that needs its subcommand and lacks it is not classified.
SCOPE_RUNNERS = {
    "vitest": ("run", "watch", "dev"), "jest": (), "mocha": (), "ava": (), "jasmine": (), "karma": ("start", "run"),
    "playwright": ("test",), "cypress": ("run",), "pytest": (), "py.test": (), "nose2": (), "rspec": (),
    "phpunit": (), "go": ("test",), "cargo": ("test",), "dotnet": ("test",), "deno": ("test",), "bun": ("test",),
}
SCOPE_REQUIRED_SUBCOMMAND = ("karma", "playwright", "cypress", "go", "cargo", "dotnet", "deno", "bun")
SCOPE_TOOLS = ("tsc", "vue-tsc", "eslint", "ruff", "mypy", "pyright", "flake8", "pylint", "black", "prettier",
               "biome", "stylelint", "isort")
SCOPE_PACKAGE_MANAGERS = ("npm", "pnpm", "yarn", "bun")
SCOPE_PACKAGE_COMMANDS = ("install", "i", "ci", "add", "remove", "uninstall", "update", "upgrade", "init", "create",
                          "publish", "pack", "link", "why", "outdated", "audit", "config", "cache", "dedupe")
# Options that narrow a run to some tests (their value, if any, is the selection).
SCOPE_FILTERS = ("-t", "--testNamePattern", "--test-name-pattern", "-g", "--grep", "--grep-invert", "-k", "--filter",
                 "--testPathPattern", "--testPathPatterns", "--spec", "--tests", "--related", "--findRelatedTests",
                 "--onlyChanged", "--changed", "--lf", "--last-failed", "--only-failures", "--only")
SCOPE_FILTER_FLAGS = ("--onlyChanged", "--changed", "--lf", "--last-failed", "--only-failures", "--only")
SCOPE_CONFIGS = ("--config", "-c")  # a configuration outside the project root may define another suite
# Options whose separate value is not a test target.
SCOPE_VALUES = ("--config", "-c", "--reporter", "-r", "--outputFile", "--output-file", "--maxWorkers", "--max-workers",
                "--hookTimeout", "--testTimeout", "--timeout", "--root", "--dir", "--pool", "--environment", "--env",
                "--workers", "-j", "--retries", "--shard", "--rootdir", "-p", "--project", "--settings", "--logger",
                "-l", "--verbosity", "--results-directory", "--configuration", "--framework", "--tb", "--maxfail",
                "--durations", "-n", "--junitxml", "--browser", "--mode", "--seed", "-W", "--cov", "--format",
                "--max-warnings", "--ext", "--cache-location", "--tsconfig")
# Options known to take no value, so a following word is a target.
SCOPE_FLAGS = ("-v", "-vv", "-q", "-x", "-s", "-b", "-f", "--verbose", "--quiet", "--ci", "--run", "--bail", "--silent",
               "--coverage", "--watch", "--no-watch", "--passWithNoTests", "--no-file-parallelism", "--noEmit",
               "--failfast", "--headed", "--debug", "--no-cache", "--runInBand", "-i", "--detectOpenHandles",
               "--forceExit", "--color", "--no-color", "--ui", "--fix", "-race", "-short", "--release", "--no-build")
SUITE_ROOT = re.compile(
    r"(?i)^(?:\.|\./|\./\.\.\.|\.\.\.|(?:\./)?(?:tests?|specs?|__tests__|e2e)"
    r"(?:/(?:unit|integration|e2e|component|functional|acceptance|system|api|browser))?/?|[^/]+\.sln)$")
TEST_SCRIPT = re.compile(r"(?i)test|spec|e2e|vitest|jest|playwright|cypress")
TOOL_SCRIPT = re.compile(r"(?i)lint|type|tsc|build|format|prettier|compile")


def _tool_name(token):
    name = re.split(r"[\\/]", str(token))[-1].lower()
    for suffix in (".exe", ".cmd", ".bat", ".ps1", ".js", ".mjs", ".cjs", ".py"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
            break
    return "python" if re.fullmatch(r"python\d+(\.\d+)*", name) else name


def _scope_of_arguments(args, truncated, filters=(), values=(), test_filters=True):
    """Scope from a runner's arguments: targeted when a target or filter is given, whole-suite when
    none is, unknown when a word may be an option's value, a configuration file outside the project
    root is named, or the stored command was shortened."""
    targeted = ambiguous = False
    index = 0
    while index < len(args):
        token = args[index]
        if token == "--":
            index += 1
            continue
        if token.startswith("-") and len(token) > 1:
            name, separator, _ = token.partition("=")
            follows = index + 1 < len(args) and not args[index + 1].startswith("-")
            if (test_filters and name in SCOPE_FILTERS) or name in filters:
                targeted = True
                index += 2 if (follows and not separator and name not in SCOPE_FILTER_FLAGS) else 1
            elif name in SCOPE_VALUES or name in values:
                value = token.partition("=")[2] if separator else (args[index + 1] if index + 1 < len(args) else "")
                if name in SCOPE_CONFIGS and "/" in value:
                    ambiguous = True
                index += 1 if separator else 2
            else:
                if follows and not separator and name not in SCOPE_FLAGS:
                    ambiguous = True  # the next word may be this option's value
                    index += 1
                index += 1
            continue
        if not SUITE_ROOT.match(token.rstrip("/") or token):
            targeted = True
        index += 1
    if targeted:
        return "targeted"
    return "unknown" if ambiguous or truncated else "whole-suite"


def _scope_details(command):
    """Return (scope, is_test): scope is whole-suite, targeted or unknown; is_test is True for a test
    runner or test script, False for another tool (lint, typecheck, build), None when unsure."""
    if not isinstance(command, str) or not command.strip():
        return "unknown", None
    if "[inline code]" in command or "[redacted]" in command:
        return "unknown", None
    truncated = len(command) >= COMMAND_LIMIT and command.endswith("...")
    start, tokens = _handover(_split_command_line(command.replace("\\", "/")))
    if start >= len(tokens):
        return "unknown", None
    return _scope_for(_tool_name(tokens[start]), tokens[start + 1:], truncated, depth=0)


def _scope_for(program, args, truncated, depth):
    if depth > 3:
        return "unknown", None
    if program in ("node", "python", "py", "deno") and not (program == "deno" and args[:1] == ["test"]):
        index = 0
        while index < len(args) and args[index].startswith("-") and args[index] != "-m":
            index += 1
        if index >= len(args):
            return "unknown", None
        if args[index] == "-m" and program != "node":
            if index + 1 >= len(args):
                return "unknown", None
            module, rest = args[index + 1].lower(), args[index + 2:]
            if module == "unittest":
                return _unittest_scope(rest, truncated), True
            return _scope_for(module, rest, truncated, depth + 1)
        script, rest = _tool_name(args[index]), args[index + 1:]
        if script in SCOPE_RUNNERS or script in SCOPE_TOOLS:
            return _scope_for(script, rest, truncated, depth + 1)
        if TEST_SCRIPT.search(script):
            return _scope_of_arguments(rest, truncated), True
        return "unknown", None
    if program in SCOPE_PACKAGE_MANAGERS and not (program == "bun" and args[:1] == ["test"]):
        rest = list(args)
        while rest and rest[0].startswith("-"):
            rest.pop(0)
        if not rest:
            return "unknown", None
        command = rest[0].lower()
        if command in ("exec", "dlx", "x"):
            return (_scope_for(_tool_name(rest[1]), rest[2:], truncated, depth + 1) if len(rest) > 1
                    else ("unknown", None))
        if command in ("test", "t", "tst"):
            script, extra = "test", rest[1:]
        elif command in ("run", "run-script", "rum", "urn"):
            if len(rest) < 2:
                return "unknown", None
            script, extra = rest[1], rest[2:]
        elif program != "npm" and command not in SCOPE_PACKAGE_COMMANDS:
            script, extra = rest[0], rest[1:]
        else:
            return "unknown", None
        if script.lower() in SCOPE_RUNNERS or script.lower() in SCOPE_TOOLS:
            return _scope_for(script.lower(), extra, truncated, depth + 1)
        kind = True if TEST_SCRIPT.search(script) else (False if TOOL_SCRIPT.search(script) else None)
        return _scope_of_arguments(extra, truncated), kind
    if program in ("make", "just"):
        targets = [token for token in args if not token.startswith("-")]
        if len(targets) == 1 and len(targets) == len(args):
            kind = True if TEST_SCRIPT.search(targets[0]) else (False if TOOL_SCRIPT.search(targets[0]) else None)
            return "whole-suite", kind
        return "unknown", None
    if program in SCOPE_RUNNERS:
        subcommands, rest = SCOPE_RUNNERS[program], list(args)
        if subcommands and rest and rest[0].lower() in subcommands:
            rest = rest[1:]
        elif program in SCOPE_REQUIRED_SUBCOMMAND:
            return "unknown", None
        filters = ("-run", "-bench") if program == "go" else (("-m",) if program in ("pytest", "py.test") else ())
        values = ("-count", "-timeout", "-p", "-tags", "-coverprofile") if program == "go" else ()
        return _scope_of_arguments(rest, truncated, filters, values), True
    if program in SCOPE_TOOLS:
        return _scope_of_arguments(args, truncated, test_filters=False), False
    return "unknown", None


def _unittest_scope(args, truncated):
    """`python -m unittest`: whole-suite without names, or `discover` from a top-level test folder."""
    if args[:1] == ["discover"]:
        rest, start, index = args[1:], None, 0
        while index < len(rest):
            token = rest[index]
            name, separator, value = token.partition("=")
            if name in ("-s", "--start-directory", "-p", "--pattern", "-k"):
                value = value if separator else (rest[index + 1] if index + 1 < len(rest) else "")
                if name in ("-p", "--pattern") and value not in ("test*.py", ""):
                    return "targeted"
                if name == "-k":
                    return "targeted"
                if name in ("-s", "--start-directory"):
                    start = value
                index += 1 if separator else 2
            elif name in ("-t", "--top-level-directory"):
                index += 1 if separator else 2
            elif token.startswith("-"):
                index += 1
            else:
                start = start or token
                index += 1
        if start is not None and not SUITE_ROOT.match(start.rstrip("/") or start):
            return "targeted"
        return "unknown" if truncated else "whole-suite"
    return _scope_of_arguments(args, truncated, filters=("-k",))


def check_scope(command):
    """Derive the scope of a recorded check command: whole-suite when a suite script or runner runs
    without targets, targeted when it is given targets or filters, unknown when unsure. Heuristic."""
    return _scope_details(command)[0]


def _is_test_run(event):
    """True when the check ran tests: by the command where recognised, otherwise by declared class."""
    kind = _scope_details(event.get("command"))[1]
    return kind if kind is not None else event.get("class") in TEST_CLASSES


def _is_e2e_run(event):
    """Heuristic: a test run declared e2e or whose command names e2e, Playwright or Cypress."""
    return bool(_is_test_run(event)) and (
        event.get("class") == "e2e" or bool(re.search(r"(?i)e2e|playwright|cypress", str(event.get("command") or ""))))


def _scope_disagrees(event, scope):
    """A declared class that claims a scope (focused or full suite) and a derived scope that contradicts it."""
    declared = event.get("class")
    return (declared == "focused-unit" and scope == "whole-suite") or (declared == "full-suite" and scope == "targeted")


# --- report ---------------------------------------------------------------------------------


def load_events(path):
    events, seen, duplicates, invalid = [], set(), 0, 0
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except ValueError:
                invalid += 1
                continue
            if not isinstance(event, dict) or not isinstance(event.get("id"), str):
                invalid += 1
                continue
            if event["id"] in seen:
                duplicates += 1
                continue
            moment = parse_stamp(event.get("ts"))
            if moment is None:
                invalid += 1
                continue
            seen.add(event["id"])
            event["role"] = normalize_role(event.get("role"))
            if not isinstance(event.get("purpose"), str):
                event.pop("purpose", None)
            event["_at"] = moment
            event["_order"] = len(events)
            events.append(event)
    return events, duplicates, invalid


def duration(seconds):
    if seconds is None:
        return "unknown"
    if seconds < 10:
        return f"{seconds:.1f}s"
    seconds = int(round(seconds))
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    if hours:
        return f"{hours}h {minutes:02d}m"
    if minutes:
        return f"{minutes}m {seconds:02d}s"
    return f"{seconds}s"


def _union(intervals):
    total, end_reached = 0.0, None
    for start, end in sorted(intervals):
        if end_reached is None or start > end_reached:
            total += end - start
            end_reached = end
        elif end > end_reached:
            total += end - end_reached
            end_reached = end
    return total


def _overlap_at_least_two(intervals):
    points = sorted([(start, 1) for start, _ in intervals] + [(end, -1) for _, end in intervals],
                    key=lambda item: (item[0], item[1]))
    active, last, total = 0, None, 0.0
    for moment, change in points:
        if active >= 2 and last is not None:
            total += moment - last
        active += change
        last = moment
    return total


def _cell(value):
    return str(value if value is not None else "unknown").replace("|", "\\|").replace("\n", " ")


def build_report(events, duplicates, invalid, story_label, generated, project=None, measures=None):
    """Return the report text. When ``measures`` is a dict, the per-story measures used by ``summary``
    are added to it from the same computations; a value that was not recorded is None, never zero."""
    lines = []
    out = lines.append
    # Event types this version does not recognise (from a newer or foreign recorder) are ignored and
    # counted as a limitation; unknown fields of recognised events are ignored.
    unrecognised = {}
    for event in events:
        if event.get("type") not in KNOWN_TYPES:
            name = clip(event.get("type"), 40) if isinstance(event.get("type"), str) else "missing"
            unrecognised[name] = unrecognised.get(name, 0) + 1
    events = [event for event in events if event.get("type") in KNOWN_TYPES]
    if not events:
        raise RecordingError("no valid events")
    ordered = sorted(events, key=lambda event: (event["_at"], event["_order"]))
    t0 = ordered[0]["_at"]

    def seconds(moment):
        return (moment - t0).total_seconds()

    limitations = []

    def finished(event):
        """When the event was appended. A check is appended after it ends, with its start as "ts";
        events recorded while it ran precede it in the file, so it is judged by its append time."""
        if event.get("type") != "check":
            return event["_at"]
        appended = parse_stamp(event.get("end"))
        if appended is not None and appended >= event["_at"]:
            return appended
        if isinstance(event.get("duration_ms"), (int, float)):
            return event["_at"] + timedelta(milliseconds=max(event["duration_ms"], 0))
        return event["_at"]

    def from_hook(event):
        return event.get("source") == "hook"

    # Hook events carry the provider's own session id and event time (Copilot stamps the event, and
    # the hook appends it later), so sessions, gaps and clock anomalies are judged on recorder events.
    anomalous = set()
    last_by_session = {}
    for event in events:  # append order
        if from_hook(event):
            continue
        previous = last_by_session.get(event.get("session"))
        if previous is not None and finished(event) < previous:
            anomalous.add(event["id"])
            continue
        last_by_session[event.get("session")] = finished(event)

    # session gaps: in append order, last event of one session to the first event of the next.
    # Backwards timestamps neither start a session nor create a gap. A session that starts before the
    # previous one ended is not counted, and the gap after it is unknown rather than guessed.
    gaps, sessions, unknown_gaps = [], [], 0
    uncounted, gap_unknown = None, False
    for event in events:
        if event["id"] in anomalous or from_hook(event):
            continue
        session = event.get("session") or "unknown"
        if session == uncounted:
            if event["_at"] < sessions[-1][2]:
                anomalous.add(event["id"])
            continue
        if sessions and sessions[-1][0] == session:
            sessions[-1][2] = max(sessions[-1][2], finished(event))  # last activity, not a check's start
            uncounted, gap_unknown = None, False  # the counted session continued after it
            continue
        if sessions and event["_at"] < sessions[-1][2]:
            anomalous.add(event["id"])  # starts before the previous session ended
            uncounted, gap_unknown = session, True
            continue
        if sessions:
            if gap_unknown:
                unknown_gaps += 1
            else:
                gaps.append((seconds(sessions[-1][2]), seconds(event["_at"])))
        uncounted, gap_unknown = None, False
        sessions.append([session, event["_at"], finished(event)])
    session_gap = sum(end - start for start, end in gaps)
    anomalies = len(anomalous)
    if anomalies:
        limitations.append(f"{anomalies} event(s) are timestamped earlier than an event recorded before "
                           "them (clock change or ordering problem); they start no session and no session "
                           "gap, and affected intervals are incomplete and not corrected.")

    # specialist intervals: pair dispatch -> return per role, first in first out
    open_dispatches, intervals, incomplete_returns = {}, [], []
    roles = {}

    def role_info(role):
        return roles.setdefault(role, {"dispatches": 0, "returns": 0, "hook_runs": 0, "purposes": {},
                                       "outcomes": []})

    for event in ordered:
        role = event.get("role") or "unknown"
        if event.get("type") == "dispatch":
            info = role_info(role)
            info["dispatches"] += 1
            purpose = event.get("purpose") or "unstated"
            info["purposes"][purpose] = info["purposes"].get(purpose, 0) + 1
            open_dispatches.setdefault(role, []).append(event)
        elif event.get("type") == "return":
            info = role_info(role)
            info["returns"] += 1
            if event.get("outcome"):
                info["outcomes"].append(event["outcome"])
            queue = open_dispatches.get(role)
            if queue:
                start = queue.pop(0)
                span = (event["_at"] - start["_at"]).total_seconds()
                if span < 0:
                    incomplete_returns.append(event)
                    continue
                intervals.append((seconds(start["_at"]), seconds(event["_at"]), role, start, event))
            else:
                incomplete_returns.append(event)
    unmatched = [event for queue in open_dispatches.values() for event in queue]
    if unmatched:
        limitations.append(f"{len(unmatched)} dispatch(es) have no recorded return; their duration is "
                           "unknown and not estimated (" + ", ".join(
                               f"{event.get('role') or 'unknown'} at {event['ts']}" for event in unmatched) + ").")
    if incomplete_returns:
        limitations.append(f"{len(incomplete_returns)} return(s) have no matching earlier dispatch; their "
                           "duration is unknown.")

    # hook-measured specialist runs: subagent start -> stop paired by the provider agent id
    hook_starts, hook_stops = {}, {}
    for event in ordered:
        if from_hook(event) and event.get("agent"):
            if event.get("type") == "hook-agent-start":
                hook_starts.setdefault(event["agent"], event)
            elif event.get("type") == "hook-agent-stop":
                hook_stops.setdefault(event["agent"], event)
    hook_runs, hook_incomplete = [], []
    for agent, start in hook_starts.items():
        stop = hook_stops.get(agent)
        if stop is None or stop["_at"] < start["_at"]:
            hook_incomplete.append(start)
            continue
        hook_runs.append((seconds(start["_at"]), seconds(stop["_at"]),
                          start.get("role") or stop.get("role") or "unknown", start))
    hook_incomplete += [stop for agent, stop in hook_stops.items() if agent not in hook_starts]
    if hook_incomplete:
        limitations.append(f"{len(hook_incomplete)} hook agent event(s) have no matching start or stop; "
                           "those runs are incomplete and their duration is unknown.")

    # The same invocation measured by a hook and by Lead (same role, intervals overlapping for a
    # positive time; merely touching is not enough) uses the hook timing once; the Lead-recorded
    # timing is shown alongside and never added.
    used, items = set(), []
    for start, end, role, dispatch, returned in intervals:
        best = None
        for index, (hook_start, hook_end, hook_role, _) in enumerate(hook_runs):
            overlap = min(end, hook_end) - max(start, hook_start)
            if index in used or hook_role != role or overlap <= 0:
                continue
            if best is None or overlap > best[0]:
                best = (overlap, index)
        if best is None:
            items.append((start, end, role, "recorder", dispatch, returned, None))
        else:
            used.add(best[1])
            hook_start, hook_end = hook_runs[best[1]][:2]
            items.append((hook_start, hook_end, role, "hook", dispatch, returned, end - start))
    for index, (hook_start, hook_end, role, _) in enumerate(hook_runs):
        if index not in used:
            items.append((hook_start, hook_end, role, "hook", None, None, None))
    items.sort(key=lambda item: item[0])
    for item in items:
        if item[3] == "hook":
            role_info(item[2])["hook_runs"] += 1
    for event in hook_incomplete:
        role_info(event.get("role") or "unknown")
    # Only Factory roles are specialists; other subagents (Explore, Plan, general-purpose, custom
    # agents) are listed separately in B and are not counted in specialist time or improvements.
    other_items = [item for item in items if item[2] not in KNOWN_ROLES]
    items = [item for item in items if item[2] in KNOWN_ROLES]
    factory_hook_runs = sum(1 for item in items if item[3] == "hook")
    factory_hook_lead = sum(1 for item in items if item[3] == "hook" and item[4] is not None)

    def interruption(item):
        """The recorded interruption of a dispatch-to-return interval; a hook-measured run is measured."""
        if item[3] != "recorder" or item[5] is None or not item[5].get("interrupted"):
            return None
        value = item[5]["interrupted"]
        return value if isinstance(value, str) and value in INTERRUPTIONS else "unknown"

    def long_unmarked(item):
        return item[3] == "recorder" and interruption(item) is None and item[1] - item[0] > LONG_INTERVAL_SECONDS

    # Interrupted intervals are elapsed time with an interruption, not active time: they are shown
    # separately and kept out of specialist time and concurrency (their active portion is unknown).
    interrupted_items = [item for item in items if interruption(item)]
    active_items = [item for item in items if not interruption(item)]
    long_items = [item for item in items if long_unmarked(item)]
    span_source = " + ".join(sorted({item[3] for item in active_items})) or "recorder"

    spans = [(start, end) for start, end, *_ in active_items]
    interrupted_spans = [(start, end) for start, end, *_ in interrupted_items]
    wall = (ordered[-1]["_at"] - t0).total_seconds()
    cumulative = sum(end - start for start, end in spans)
    union = _union(spans)
    concurrent = _overlap_at_least_two(spans)

    # owner waiting: checkpoint -> next owner-resume
    waits, pending_checkpoint = [], None
    for event in ordered:
        if event.get("type") == "checkpoint":
            pending_checkpoint = pending_checkpoint or event
        elif event.get("type") == "owner-resume" and pending_checkpoint is not None:
            waits.append((seconds(pending_checkpoint["_at"]), seconds(event["_at"])))
            pending_checkpoint = None
    owner_wait = sum(end - start for start, end in waits) if waits else None

    checks = [event for event in ordered if event.get("type") == "check"]
    check_spans = []
    for event in checks:
        if isinstance(event.get("duration_ms"), (int, float)) and event["duration_ms"] >= 0:
            start = seconds(event["_at"])
            check_spans.append((start, start + event["duration_ms"] / 1000))
    # Interrupted intervals are recorded elapsed time, so they count as covered, not as unmeasured.
    measured = _union(spans + interrupted_spans + waits + gaps + check_spans)
    unmeasured = max(wall - measured, 0.0)
    check_overlap = _overlap_at_least_two(check_spans)

    providers = sorted({event.get("provider") or "unknown" for event in events})
    hook_events = sum(1 for event in events if from_hook(event))
    sources_present = [name for name, present in (("recorder", len(events) > hook_events), ("hook", hook_events))
                       if present]
    if pending_checkpoint is not None:
        limitations.append("The last checkpoint has no recorded owner resume; waiting after it is unknown.")
    cycles = [event for event in ordered if event.get("type") == "cycle"]
    relation_notes, purpose_conflicts = _cycles_and_dispatches(ordered)
    if purpose_conflicts:
        limitations.append(f"{len(purpose_conflicts)} dispatch purpose(s) may not match the sequence of events "
                           "(see C); they are reported as recorded and counts are unchanged.")

    # automated checks: relation to the previous equivalent run and candidates to investigate. Runs
    # are equivalent when their command is the same, whatever class was declared for them.
    check_rows, flags, flagged, previous = [], [], set(), {}
    scopes = {event["id"]: check_scope(event.get("command")) for event in checks}
    whole_suite_tests = [event for event in checks if scopes[event["id"]] == "whole-suite" and _is_test_run(event)]
    whole_suite_ids = {event["id"] for event in whole_suite_tests}

    def run_seconds(event):
        value = event.get("duration_ms")
        return value / 1000 if isinstance(value, (int, float)) and value >= 0 else None

    def run_group(event):
        """Focused, broad or other (Feature 027). Broad is a derived whole-suite test run that is also
        expensive by declared class or duration. The whole-suite clause of `expensive` below is
        deliberately not applied here, because it would make every whole-suite run broad."""
        if scopes[event["id"]] == "targeted":
            return "focused"
        if event["id"] in whole_suite_ids and (event.get("class") in EXPENSIVE_CLASSES
                                               or (run_seconds(event) or 0) >= EXPENSIVE_SECONDS):
            return "broad"
        return "other"

    groups = {event["id"]: run_group(event) for event in checks}
    full_e2e = [event for event in whole_suite_tests if _is_e2e_run(event)]
    for event in checks:
        key = event.get("command")
        before = previous.get(key)
        tree = event.get("tree") or "unknown"
        if before is None:
            relation = "first run"
        elif tree == "unknown" or (before.get("tree") or "unknown") == "unknown":
            relation = "unknown"
        elif tree == before.get("tree"):
            relation = "unchanged"
        elif (event.get("code_tree") not in (None, "unknown")
              and event.get("code_tree") == before.get("code_tree")):
            relation = "documentation-only change"
        else:
            relation = "changed"
        seconds_taken = event["duration_ms"] / 1000 if isinstance(event.get("duration_ms"), (int, float)) else None
        expensive = (event.get("class") in EXPENSIVE_CLASSES or event["id"] in whole_suite_ids
                     or (seconds_taken or 0) >= EXPENSIVE_SECONDS)
        if relation == "unchanged" and expensive:
            flagged.add(event["id"])
            flags.append(f"Equivalent {event.get('class')} check `{event.get('command')}` re-ran at {event['ts']} on an "
                         f"unchanged tree (fingerprint {tree}, same as the run at {before['ts']}); "
                         f"{duration(seconds_taken)}.")
        if relation == "documentation-only change":
            flagged.add(event["id"])
            flags.append(f"`{event.get('command')}` re-ran at {event['ts']} after only documentation changed since "
                         f"the run at {before['ts']}; {duration(seconds_taken)}.")
        if (before is not None and event.get("exit") not in (0, None) and event.get("exit") == before.get("exit")
                and event.get("counts") == before.get("counts")):
            flagged.add(event["id"])
            if isinstance(event.get("counts"), dict):
                flags.append(f"`{event.get('command')}` failed identically at {before['ts']} and {event['ts']} "
                             f"(exit {event.get('exit')}, same counts, tree {relation}).")
            else:
                flags.append(f"`{event.get('command')}` failed again with the same exit status; counts unknown "
                             f"(exit {event.get('exit')} at {before['ts']} and {event['ts']}, tree {relation}).")
        check_rows.append((event, relation, seconds_taken))
        previous[key] = event
    for start, end, role, dispatch, returned in intervals:  # Lead passes
        suites = [event for event in whole_suite_tests
                  if start <= seconds(event["_at"]) <= end and event.get("role") in (None, role)]
        if len(suites) >= 2:
            flagged.update(event["id"] for event in suites[1:])
            flags.append(f"{len(suites)} full-suite runs within one {role} pass starting {dispatch['ts']} "
                         "(derived whole-suite test runs, whatever the declared class; at "
                         f"{', '.join('`' + str(event.get('command')) + '` ' + event['ts'] for event in suites)}).")
    disagreements = [event for event in checks if _scope_disagrees(event, scopes[event["id"]])]
    disagreement_ids = {event["id"] for event in disagreements}
    declared_by_command = {}
    for event in checks:
        declared = declared_by_command.setdefault(event.get("command"), {})
        declared[event.get("class") or "unknown"] = declared.get(event.get("class") or "unknown", 0) + 1
    mixed_classes = {command: declared for command, declared in declared_by_command.items() if len(declared) > 1}
    if disagreements or mixed_classes:
        limitations.append(f"{len(disagreements)} check run(s) have a declared class that disagrees with the derived "
                           f"scope, and {len(mixed_classes)} command(s) were recorded under more than one declared "
                           "class (see D). Declared classes are shown unchanged; the derived scope is heuristic "
                           "and is unknown where it is unsure.")
    unknown_scopes = sum(1 for event in checks if scopes[event["id"]] == "unknown")
    if unknown_scopes:
        limitations.append(f"The derived scope is unknown for {unknown_scopes} check run(s) (command not recognised, "
                           "inline code, an option whose value may be a target, or a shortened command).")
    if checks:
        limitations.append("Focused, broad and full-application E2E figures are derived (see D): the scope comes from "
                           "the command text, E2E runs are detected by the declared class or the command wording, and "
                           "a fast run declared full-suite still counts as broad. Check runs made outside "
                           "`factory_events.py run` are not visible. A broad-run reason is free text and is not "
                           "verified.")
        unknown_counts = sum(1 for event in checks if not isinstance(event.get("counts"), dict))
        if unknown_counts:
            limitations.append(f"Test counts are unknown for {unknown_counts} check run(s) whose runner output "
                               "was not recognised; their duration and exit status are recorded.")
        unknown_tree = sum(1 for event in checks if (event.get("tree") or "unknown") == "unknown")
        if unknown_tree:
            limitations.append(f"The working-tree fingerprint is unknown for {unknown_tree} check run(s) "
                               "(for example outside Git), so repetition on an unchanged tree cannot be assessed for them.")

    def share(value):
        return f"{min(value / wall, 1.0):.0%} of wall clock" if wall > 0 else "wall clock is zero"

    def measured_or_unknown(value, present, source="recorder"):
        return (duration(value), source) if present else ("unknown", "unknown")

    feature, _, story = story_label.partition("/")
    lifecycle = [event for event in ordered if event.get("type") in ("checkpoint", "owner-resume")]
    ended = [event for event in ordered if event.get("type") == "story-end"]
    if ended:
        status = f"story ended at {ended[-1]['ts']}"
    elif not lifecycle:
        status = "in progress (no checkpoint recorded)"
    elif lifecycle[-1]["type"] == "checkpoint":
        status = f"at checkpoint since {lifecycle[-1]['ts']} (no owner resume recorded)"
    else:
        status = f"owner resumed at {lifecycle[-1]['ts']} after a checkpoint"
    dispatch_total = sum(info["dispatches"] for info in roles.values())
    check_time = sum(end - start for start, end in check_spans)
    # Engineer or QA returns with no recorded check runs: check telemetry is missing, not zero.
    checker_returns = [event for event in ordered if event.get("type") == "return"
                       and event.get("role") in (*ENGINEERING_ROLES, "qa-engineer")]
    telemetry_missing = bool(checker_returns) and not checks
    if telemetry_missing:
        reporting = sum(1 for event in checker_returns if TEST_RESULTS.search(str(event.get("outcome") or "")))
        limitations.append(f"Check telemetry missing: {len(checker_returns)} Engineer or QA return(s) were recorded "
                           "but no check runs"
                           + (f" ({reporting} of them report test results in their outcome)" if reporting else "")
                           + "; check time, counts and repetition are unknown, not zero.")

    out(f"# Execution Report: {story_label}")
    out("")
    out(f"Generated {generated} from {len(events)} recorded event(s) in `{EVENTS_NAME}`"
        + (f" ({duplicates} duplicate id(s) counted once)" if duplicates else "") + ". "
        "Sources: `recorder` = timestamps written by `factory_events.py` (Lead `record` events and "
        "`run` check runs); `hook` = native provider hooks; `unknown` = not measured. No value is estimated.")
    out("")
    out("## A. Story summary")
    out("")
    out("Each duration is labelled by kind: measured active (hook start to stop), dispatch-to-return elapsed "
        "(Lead-recorded; may include waiting), waiting or interruption, cumulative checks (sum of runs, "
        "overlaps counted twice), concurrent, or unknown.")
    out("")
    out("| Item | Value | Source | Kind |")
    out("| --- | --- | --- | --- |")
    out(f"| Project | {_cell(project)} | repository | - |")
    out(f"| Feature | {_cell(feature)} | recorder | - |")
    out(f"| Story | {_cell(story)} | recorder | - |")
    out(f"| Provider(s) | {', '.join(providers)} | recorder | - |")
    out(f"| Status | {status} | recorder | - |")
    out(f"| Sessions | {len(sessions)} | recorder | - |")
    edges = [("hook" if from_hook(event) else "recorder") for event in (ordered[0], ordered[-1])]
    out(f"| First event | {ordered[0]['ts']} | {edges[0]} | - |")
    out(f"| Last event | {ordered[-1]['ts']} | {edges[1]} | - |")
    out(f"| Wall clock, first to last event | {duration(wall)} | {' + '.join(sorted(set(edges)))} | "
        "elapsed (reference) |")
    basis = ("dispatch to return" if not factory_hook_runs
             else "hook start to stop where measured, otherwise dispatch to return")
    active_sources = {item[3] for item in active_items}
    span_kind = ("unknown" if not spans else "measured active" if active_sources == {"hook"}
                 else "dispatch-to-return elapsed" if active_sources == {"recorder"}
                 else "measured active (hook) and dispatch-to-return elapsed")
    excluded = (f"; excludes {len(interrupted_items)} interrupted interval(s)" if interrupted_items else "")
    out(f"| Cumulative specialist time ({basis}{excluded}) | %s | %s | {span_kind} |"
        % measured_or_unknown(cumulative, spans, span_source))
    excludes = f" ({excluded[2:]})" if excluded else ""
    out(f"| Time with any specialist active{excludes} | %s | %s | {span_kind} |"
        % measured_or_unknown(union, spans, span_source))
    out(f"| Time with two or more specialists active{excludes} | %s | %s | concurrent (specialists) |"
        % measured_or_unknown(concurrent, spans, span_source))
    if interrupted_items:
        reasons_text = ", ".join(f"{name} {count}" for name, count in sorted(
            {name: sum(1 for item in interrupted_items if interruption(item) == name)
             for name in {interruption(item) for item in interrupted_items}}.items()))
        out(f"| Interrupted specialist intervals (not counted as active time; active portion unknown) | "
            f"{duration(sum(end - start for start, end in interrupted_spans))} elapsed in "
            f"{len(interrupted_items)} interval(s) ({_cell(reasons_text)}) | recorder | "
            "dispatch-to-return elapsed with interruption |")
    out("| Recorded owner waiting (checkpoint to owner resume) | %s | %s | waiting or interruption |"
        % measured_or_unknown(owner_wait, waits))
    if unknown_gaps:
        gap_text = (f"{duration(session_gap)} recorded; {unknown_gaps} gap(s) unknown (clock anomaly)" if gaps
                    else f"unknown ({unknown_gaps} gap(s) after a clock anomaly)")
    else:
        gap_text = duration(session_gap) if gaps else ("0s" if len(sessions) == 1 else "unknown")
    out(f"| Session gaps | {gap_text} | recorder | waiting or interruption |")
    if anomalies:
        out(f"| Intervals affected by clock anomalies | incomplete: {anomalies} event(s) timestamped earlier than "
            "an event recorded before them are excluded from sessions and gaps (see G) | recorder | unknown |")
    if telemetry_missing:
        out("| Automated check time (sum of runs) | unknown: check telemetry missing (Engineer or QA returns "
            "were recorded but no check runs; not zero) | unknown | unknown |")
    else:
        out("| Automated check time (sum of runs) | %s | %s | cumulative checks |"
            % measured_or_unknown(check_time, check_spans))
    out("| Time with two or more check runs overlapping | %s | %s | concurrent (check runs) |"
        % measured_or_unknown(check_overlap, check_spans))
    out(f"| Unmeasured (Lead coordination and unrecorded work; not waste) | {duration(unmeasured)} | "
        "derived from recorder | unknown |")
    out(f"| Measurement coverage | {duration(min(measured, wall))} of wall clock in recorded intervals "
        f"({share(measured)}); {len(intervals)} of {dispatch_total} dispatch(es) paired with a return; "
        f"{len(checks)} check run(s); {hook_events} hook event(s)"
        + (f" ({factory_hook_runs} hook-measured specialist run(s), {factory_hook_lead} also recorded by Lead"
           + (f"; {len(other_items)} other subagent run(s) not counted" if other_items else "") + ")"
           if hook_events else "")
        + f"; sources present: {', '.join(sources_present)} | recorder | - |")
    out("")

    out("## B. Agent activity")
    out("")
    factory_roles = sorted(role for role in roles if role in KNOWN_ROLES)
    other_roles = sorted(role for role in roles if role not in KNOWN_ROLES)
    if factory_roles:
        out("| Role | Dispatches | Returns | Measured time | Purposes | Outcomes | Hook runs | Source |")
        out("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for role in factory_roles:
            info = roles[role]
            purposes = ", ".join(f"{name} {count}" for name, count in sorted(info["purposes"].items())) or "-"
            outcomes = "; ".join(clip(outcome, 60) for outcome in info["outcomes"]) or "-"
            mine = [item for item in items if item[2] == role]
            active_mine = [item for item in mine if not interruption(item)]
            measured_role = (duration(sum(end - start for start, end, *_ in active_mine)) if active_mine
                             else "unknown")
            if len(active_mine) < len(mine):
                measured_role += (f" + {len(mine) - len(active_mine)} interrupted interval(s), active portion "
                                  "unknown")
            sources = sorted({item[3] for item in mine}) or (["recorder"] if info["dispatches"] or info["returns"]
                                                              else ["hook"])
            out(f"| {_cell(role)} | {info['dispatches']} | {info['returns']} | {measured_role} | "
                f"{_cell(purposes)} | {_cell(outcomes)} | {info['hook_runs']} | {' + '.join(sources)} |")
        out("")
        out("Work items:")
        out("")
        for start, end, role, source, dispatch, returned, lead_seconds in items:
            if dispatch is None:
                out(f"- {stamp(t0 + timedelta(seconds=start))} {role} (hook, {duration(end - start)}): "
                    "no Lead dispatch recorded for this run")
                continue
            text = dispatch.get("summary") or "no summary recorded"
            result = returned.get("outcome") or "no outcome recorded"
            item = (start, end, role, source, dispatch, returned, lead_seconds)
            if interruption(item):
                timing = (f"{duration(end - start)} elapsed with interruption: {interruption(item)}; not active "
                          "time, active portion unknown")
            elif source == "recorder":
                timing = duration(end - start)
            else:
                timing = f"{duration(end - start)} hook; Lead-recorded {duration(lead_seconds)}"
            flag = (f" [possibly includes waiting: no interruption marker on an interval over "
                    f"{duration(LONG_INTERVAL_SECONDS)}; value unchanged]" if long_unmarked(item) else "")
            out(f"- {dispatch['ts']} {role} ({dispatch.get('purpose') or 'unstated'}, {timing}): "
                f"{clip(text, 100)} -> {clip(result, 60)}{flag}")
        for event in unmatched:
            if (event.get("role") or "unknown") in KNOWN_ROLES:
                out(f"- {event['ts']} {event.get('role')} ({event.get('purpose') or 'unstated'}, duration "
                    f"unknown): {clip(event.get('summary') or 'no summary recorded', 100)} -> no return recorded")
        for event in hook_incomplete:
            if (event.get("role") or "unknown") in KNOWN_ROLES:
                what = "start without a stop" if event.get("type") == "hook-agent-start" else "stop without a start"
                out(f"- {event['ts']} {event.get('role')} (hook, incomplete): agent {what}; duration unknown")
    else:
        out("No specialist dispatches were recorded.")
    if other_roles:
        out("")
        out("Other subagents (not counted): not Factory roles, so they are excluded from specialist time, "
            "concurrency and potential improvements.")
        out("")
        for role in other_roles:
            info = roles[role]
            mine = [item for item in other_items if item[2] == role]
            measured_role = duration(sum(end - start for start, end, *_ in mine)) if mine else "unknown"
            incomplete = sum(1 for event in hook_incomplete if (event.get("role") or "unknown") == role)
            unreturned = sum(1 for event in unmatched if (event.get("role") or "unknown") == role)
            out(f"- {_cell(role)}: {info['hook_runs']} hook run(s), {info['dispatches']} Lead dispatch(es), "
                f"measured {measured_role}"
                + (f", {incomplete} incomplete hook event(s)" if incomplete else "")
                + (f", {unreturned} dispatch(es) without return" if unreturned else "") + ".")
    out("")

    out("## C. Engineering and verification cycles")
    out("")
    passes = {name: roles.get(name, {}).get("dispatches", 0) for name in ("qa-engineer", "code-reviewer")}
    passes["engineer"] = sum(roles.get(name, {}).get("dispatches", 0) for name in ENGINEERING_ROLES)
    remediation = sum(1 for event in ordered if event.get("type") == "dispatch" and event.get("purpose") == "remediation")
    out(f"Engineering passes: {passes['engineer']}; QA passes: {passes['qa-engineer']}; Code Review passes: "
        f"{passes['code-reviewer']}; remediation dispatches: {remediation}; remediation cycles: {len(cycles)} (source: recorder).")
    out("")
    engineering = [item for item in active_items if item[2] in ENGINEERING_ROLES]
    engineering_seconds = sum(end - start for start, end, *_ in engineering)

    def engineering_time(role=None, purpose=None):
        mine = [item for item in engineering if role in (None, item[2])
                and purpose in (None, _engineering_purpose(item[4]))]
        return duration(sum(end - start for start, end, *_ in mine)) if mine else None

    present_engineers = [role for role in ENGINEERING_ROLES if role in roles
                         or any(event.get("role") == role for event in checks)]
    known_checks = {role: [run_seconds(event) for event in checks
                           if event.get("role") == role and run_seconds(event) is not None]
                    for role in ENGINEERING_ROLES}
    engineering_check_time = sum(sum(known) for known in known_checks.values()) if any(known_checks.values()) else None
    engineering_counts = {name: 0 for name in ENGINEERING_PURPOSES}
    if present_engineers:
        out("| Engineering role | Dispatches | Implementation | Integration | Remediation | Other | Time | Check time |")
        out("| --- | --- | --- | --- | --- | --- | --- | --- |")
        for role in present_engineers:
            counts = {name: 0 for name in ENGINEERING_PURPOSES}
            for event in ordered:
                if event.get("type") == "dispatch" and event.get("role") == role:
                    counts[_engineering_purpose(event)] += 1
                    engineering_counts[_engineering_purpose(event)] += 1
            known = known_checks[role]
            out(f"| {role} | {sum(counts.values())} | " + " | ".join(str(count) for count in counts.values())
                + f" | {engineering_time(role) or 'unknown'} | {duration(sum(known)) if known else 'unknown'} |")
        out(f"| All Engineering | {sum(engineering_counts.values())} | "
            + " | ".join(str(count) for count in engineering_counts.values())
            + f" | {engineering_time() or 'unknown'} | {duration(engineering_check_time)}"
            + (" (recorded runs only)" if engineering_check_time is not None
               and not all(known_checks[role] for role in present_engineers) else "") + " |")
        out("")
    if engineering:
        spans_by_engineer = [(start, end) for start, end, *_ in engineering]
        out(f"Engineering time: cumulative {duration(engineering_seconds)}; with any Engineer active "
            f"{duration(_union(spans_by_engineer))}; with two or more Engineers active "
            f"{duration(_overlap_at_least_two(spans_by_engineer))}. By purpose: " + "; ".join(
                f"{name} {engineering_time(purpose=name) or ('unknown' if engineering_counts[name] else 'none recorded')}"
                for name in ENGINEERING_PURPOSES)
            + f". Same intervals and sources as B{excludes}.")
        out("")
    if relation_notes:
        out(f"Cycles versus remediation dispatches ({len(cycles)} cycle(s), {remediation} remediation dispatch(es)); "
            "where they do not correspond one to one:")
        out("")
        for note in relation_notes:
            out(f"- {note}")
        out("")
    elif cycles:
        out("Each remediation cycle was followed by one remediation dispatch.")
        out("")
    if purpose_conflicts:
        out("Purpose conflicts (the recorded purpose may not match the sequence of events; counts in B use the "
            "recorded purpose):")
        out("")
        for conflict in purpose_conflicts:
            out(f"- {conflict}")
        out("")
    if cycles:
        reasons = {}
        for event in cycles:
            reasons[event.get("reason") or "unknown"] = reasons.get(event.get("reason") or "unknown", 0) + 1
        out("| Reason | Cycles |")
        out("| --- | --- |")
        for reason, count in sorted(reasons.items(), key=lambda item: (-item[1], item[0])):
            out(f"| {reason} | {count} |")
        out("")
        out("Cycles by the role that found the problem: " + "; ".join(
            f"{_cell(role)} {count}" for role, count in _cycle_finders(cycles)) + ".")
        out("")
        for label, basis in (("Confirmed observations", "observed"), ("Basis not recorded or unknown", None)):
            chosen = [event for event in cycles if event.get("basis") == basis
                      or (basis is None and event.get("basis") not in BASES)]
            if chosen:
                out(f"{label}:")
                out("")
                for event in chosen:
                    out(f"- {_cycle_line(event)}")
                out("")
        if any(event.get("basis") == "suspected" for event in cycles):
            out("Suspected causes are listed under F.")
            out("")
    else:
        out("No remediation cycles were recorded.")
        out("")

    out("## D. Automated testing")
    out("")
    if checks:
        by_class = {}
        for event in checks:
            entry = by_class.setdefault(event.get("class") or "unknown", [0, 0.0, 0])
            entry[0] += 1
            if isinstance(event.get("duration_ms"), (int, float)):
                entry[1] += event["duration_ms"] / 1000
            if event.get("exit") != 0:
                entry[2] += 1
        commands = {}
        for event in checks:
            commands[event.get("command")] = commands.get(event.get("command"), 0) + 1
        skipped = sum(1 for event in checks if isinstance(event.get("counts"), dict) and event["counts"].get("skipped"))
        failing = sum(1 for event in checks if event.get("exit") != 0)
        out(f"Total runs: {len(checks)}; measured time: {duration(check_time) if check_spans else 'unknown'}; "
            f"declared full-suite runs: {by_class.get('full-suite', [0])[0]}; repeated commands: "
            f"{sum(1 for count in commands.values() if count > 1)}; failed runs (non-zero or unknown exit): {failing}; "
            f"runs with skipped tests: {skipped}; potentially redundant runs: {len(flagged)} (see F) (source: recorder). "
            f"Whole-suite test runs (derived): {len(whole_suite_tests)}; E2E runs: "
            f"{sum(1 for event in checks if _is_e2e_run(event))}; declared class and derived scope disagree: "
            f"{len(disagreements)}; derived scope unknown: {unknown_scopes}.")
        out("")
        out("The derived scope is whole-suite when a suite script or runner runs without targets, targeted when it is "
            "given targets or filters, and unknown when unsure (heuristic). Runs of the same command are "
            "equivalent whatever class was declared.")
        out("")

        def timed(selected):
            known = [run_seconds(event) for event in selected if run_seconds(event) is not None]
            if selected and not known:
                return "time unknown"
            missing = len(selected) - len(known)
            return duration(sum(known)) + (f", {missing} without a recorded duration" if missing else "")

        def tally(selected):
            return f"{len(selected)} ({timed(selected)})"

        def grouped_runs(name, selected=checks):
            return [event for event in selected if groups[event["id"]] == name]

        def result_text(event):
            text = "exit unknown" if event.get("exit") is None else f"exit {event.get('exit')}"
            return text if event.get("outcome") in (None, "completed") else f"{text}, {event.get('outcome')}"

        out(f"Focused runs: {tally(grouped_runs('focused'))}; broad runs: {tally(grouped_runs('broad'))}; other "
            f"runs: {tally(grouped_runs('other'))}; full-application E2E runs: {len(full_e2e)} (source: recorder; "
            f"the three groups add up to the {len(checks)} total run(s)).")
        out("")
        out("A focused run has the derived scope targeted. A broad run is a derived whole-suite test run that is also "
            f"expensive: its declared class is {', '.join(EXPENSIVE_CLASSES[:-1])} or {EXPENSIVE_CLASSES[-1]}, or it "
            f"took at least {EXPENSIVE_SECONDS} seconds (a run without a recorded duration is judged by its class "
            "alone). A full-application E2E run is an E2E run with the derived scope whole-suite. Every other run, "
            "including one whose scope is unknown, is counted as other. Limits: the scope is derived from the command "
            "text; E2E runs are detected by the declared class or the command wording; a fast run declared full-suite "
            "is still counted as broad; check runs made outside `factory_events.py run` are not visible; and a reason "
            "is free text given when the check was run and is not verified.")
        out("")
        out("| Role | Runs | Time | Focused | Broad | Other | Source |")
        out("| --- | --- | --- | --- | --- | --- | --- |")
        present = {event.get("role") or "unknown" for event in checks}
        for role in ["engineer", "qa-engineer"] + sorted(present - {"engineer", "qa-engineer"}):
            mine = [event for event in checks if (event.get("role") or "unknown") == role]
            if not mine:
                out(f"| {role} | 0 | none recorded | 0 | 0 | 0 | recorder |")
                continue
            out(f"| {_cell(role)} | {len(mine)} | {timed(mine)} | {len(grouped_runs('focused', mine))} | "
                f"{len(grouped_runs('broad', mine))} | {len(grouped_runs('other', mine))} | recorder |")
        out("")
        out("| Class | Runs | Time | Non-zero or unknown exit | Source |")
        out("| --- | --- | --- | --- | --- |")
        for name in sorted(by_class):
            runs, total, nonzero = by_class[name]
            out(f"| {name} | {runs} | {duration(total)} | {nonzero} | recorder |")
        out("")
        out("| Start | Role | Class (declared) | Scope (derived) | Command | Time | Exit | Counts (pass/fail/skip) | "
            "Tree vs previous equivalent run |")
        out("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for event, relation, seconds_taken in check_rows:
            counts = event.get("counts")
            count_text = (f"{counts.get('passed')}/{counts.get('failed')}/{counts.get('skipped')} ({counts.get('runner')})"
                          if isinstance(counts, dict) else "unknown")
            exit_text = event.get("exit") if event.get("outcome") in (None, "completed") else f"{event.get('exit')} ({event.get('outcome')})"
            scope = scopes[event["id"]] + (" (disagrees with declared)" if event["id"] in disagreement_ids else "")
            out(f"| {event['ts']} | {_cell(event.get('role'))} | {_cell(event.get('class'))} | {scope} | "
                f"`{_cell(event.get('command'))}` | "
                f"{duration(seconds_taken)} | {_cell(exit_text)} | {count_text} | {relation} |")
        if disagreements or mixed_classes:
            out("")
            out("Declared class and derived scope (the declared class is kept as recorded):")
            out("")
            for command, declared in sorted(mixed_classes.items(), key=lambda item: str(item[0])):
                out(f"- `{_cell(command)}` was recorded under more than one declared class ("
                    + ", ".join(f"{name} {count}" for name, count in sorted(declared.items()))
                    + f"); derived scope: {check_scope(command)}.")
            grouped = {}
            for event in disagreements:
                grouped.setdefault((event.get("command"), event.get("class")), []).append(event)
            for (command, declared), group in sorted(grouped.items(), key=lambda item: (str(item[0][0]), str(item[0][1]))):
                out(f"- `{_cell(command)}` declared {declared} in {len(group)} run(s) but its derived scope is "
                    f"{scopes[group[0]['id']]} (at {', '.join(event['ts'] for event in group)}).")
        out("")
        broad_runs = grouped_runs("broad")
        if broad_runs:
            out(f"Broad runs ({len(broad_runs)}), each with the reason recorded when it was run. A missing reason "
                "blocks nothing and is not a finding by itself:")
            out("")
            out("| Start | Role | Command (declared class) | Time | Outcome | Reason |")
            out("| --- | --- | --- | --- | --- | --- |")
            for event in broad_runs:
                reason = event.get("reason")
                reason = clip(reason) if isinstance(reason, str) and reason.strip() else "no reason recorded"
                verdict = ("unknown" if event.get("exit") is None
                           else f"{'passed' if event.get('exit') == 0 else 'failed'} ({result_text(event)})")
                out(f"| {event['ts']} | {_cell(event.get('role'))} | `{_cell(event.get('command'))}` "
                    f"({_cell(event.get('class'))}) | {duration(run_seconds(event))} | {_cell(verdict)} | "
                    f"{_cell(reason)} |")
        else:
            out("Broad runs: none recorded.")
        out("")
        failed_checks = [(index, event) for index, event in enumerate(checks) if event.get("exit") != 0]
        if failed_checks:
            out(f"Failed checks and what followed ({len(failed_checks)} run(s) with a non-zero or unknown exit; each "
                "with the check runs recorded after it, up to the next run of the same command):")
            out("")

            def described(event):
                return (f"`{event.get('command')}` ({groups[event['id']]}, {duration(run_seconds(event))}, "
                        f"{result_text(event)})")

            for index, event in failed_checks:
                later = checks[index + 1:]
                again = next((item for item in later if item.get("command") == event.get("command")), None)
                between = later if again is None else later[:later.index(again)]
                if between:
                    followed = (f"followed by {len(between)} run(s) "
                                + ("before the same command ran again" if again is not None
                                   else "to the end of the record")
                                + ": " + "; ".join(described(item) for item in between[:5])
                                + (f"; and {len(between) - 5} more" if len(between) > 5 else ""))
                else:
                    followed = "no other check run was recorded " + (
                        "before the same command ran again" if again is not None else "after it")
                rerun = (f"The same command next ran at {again['ts']} ({result_text(again)})." if again is not None
                         else "The same command did not run again.")
                out(f"- {event['ts']} {event.get('role') or 'unknown'} {described(event)}: {followed}. {rerun}")
        else:
            out("Failed checks and what followed: no failed check runs were recorded.")
    elif telemetry_missing:
        out(f"Check telemetry missing: {len(checker_returns)} Engineer or QA return(s) were recorded, but no check "
            "runs were recorded through `factory_events.py run`. Check time, counts and repetition are unknown, "
            "not zero.")
    else:
        out("No check runs were recorded through `factory_events.py run`. Check time and counts are unknown.")
    out("")

    out("## E. Delivery friction")
    out("")
    failed_returns = [event for event in ordered if event.get("type") == "return"
                      and FAILED_OUTCOME.search(str(event.get("outcome") or ""))]
    failed_cycles = [event for event in cycles if event.get("reason") == "delegation-failure"]
    handoffs = {}
    for event in ordered:
        if event.get("type") == "dispatch" and event.get("summary"):
            handoffs.setdefault((event.get("role"), event["summary"].strip().lower()), []).append(event)
    repeated = [group for group in handoffs.values() if len(group) > 1]
    resumes = [event for event in ordered if event.get("type") == "owner-resume"]
    session_resumes = [event for event in ordered if event.get("type") == "session-resume"
                       and event["id"] not in anomalous]  # a clock anomaly is not an interruption
    interrupted = [event for event in checks if event.get("outcome") == "interrupted"]
    interrupted_returns = [event for event in ordered if event.get("type") == "return" and event.get("interrupted")]
    tooling = [event for event in cycles if event.get("reason") == "tooling-failure"]
    not_started = [event for event in checks if event.get("outcome") == "not-started"]

    def at(items):
        return ", ".join(f"{event.get('role') or event.get('type')} at {event['ts']}" for event in items[:5]) + (
            f" and {len(items) - 5} more" if len(items) > 5 else "") if items else "-"

    out("| Item | Count | Evidence |")
    out("| --- | --- | --- |")
    out(f"| Returns whose recorded outcome mentions failure (inferred from outcome text), and "
        f"delegation-failure cycles | "
        f"{len(failed_returns) + len(failed_cycles)} | {_cell(at(failed_returns + failed_cycles))} |")
    out(f"| Repeated handoffs (same role and work summary dispatched again) | "
        f"{sum(len(group) - 1 for group in repeated)} | {_cell(at([event for group in repeated for event in group[1:]]))} |")
    out(f"| Owner interventions (checkpoint, owner resume) | {len(lifecycle)} | "
        f"{len(lifecycle) - len(resumes)} checkpoint(s), {len(resumes)} resume(s); recorded waiting "
        f"{duration(owner_wait) if waits else 'unknown'} |")
    out(f"| Interruptions (session resumes, interrupted checks, returns marked interrupted, dispatches without "
        f"return) | {len(session_resumes) + len(interrupted) + len(interrupted_returns) + len(unmatched)} | "
        f"{_cell(at(session_resumes + interrupted + interrupted_returns + unmatched))} |")
    out(f"| Environment or tooling problems (tooling-failure cycles, checks that could not start) | "
        f"{len(tooling) + len(not_started)} | {_cell(at(tooling + not_started))} |")
    out("")
    out("Source: recorder. Only recorded events are counted.")
    out("")

    out("## F. Potential improvements")
    out("")
    bottlenecks = []
    if active_items:  # interrupted intervals are not work time; they are listed in A and B
        longest = max(active_items, key=lambda item: item[1] - item[0])
        start, end, role, source, dispatch, _, _ = longest
        where = (f"dispatched at {dispatch['ts']}" if dispatch is not None
                 else f"started at {stamp(t0 + timedelta(seconds=start))}")
        bottlenecks.append(f"Longest recorded work item: {role} {where}, {duration(end - start)}"
                           f"{', hook-measured' if source == 'hook' else ''} ({share(end - start)})"
                           + ("; possibly includes waiting (no interruption marker)" if long_unmarked(longest) else "")
                           + ".")
    if check_spans:
        slowest = max((row for row in check_rows if row[2] is not None), key=lambda row: row[2])
        bottlenecks.append(f"Automated checks took {duration(check_time)} ({share(check_time)}); slowest run "
                           f"`{slowest[0].get('command')}` at {slowest[0]['ts']}, {duration(slowest[2])}.")
    for reason, count in sorted(((reason, sum(1 for event in cycles if (event.get("reason") or "unknown") == reason))
                                 for reason in {event.get("reason") or "unknown" for event in cycles}),
                                key=lambda item: (-item[1], item[0])):
        if count >= 2:
            bottlenecks.append(f"Remediation reason `{reason}` was recorded in {count} cycles.")
    out("Observed bottlenecks:")
    out("")
    for item in bottlenecks or ["None identified from the recorded events."]:
        out(f"- {item}")
    out("")
    suspected = [event for event in cycles if event.get("basis") == "suspected"]
    out("Suspected causes (suspected, not confirmed):")
    out("")
    for item in [_cycle_line(event) for event in suspected] or ["None recorded."]:
        out(f"- {item}")
    out("")
    investigations = [f"{role} interval dispatched at {dispatch['ts']} lasted {duration(end - start)} with no "
                      f"interruption marker; over {duration(LONG_INTERVAL_SECONDS)}, it possibly includes waiting "
                      "(a usage limit, session end or owner wait). The value is reported unchanged; if it was "
                      "interrupted, record the return with `--interrupted`."
                      for start, end, role, source, dispatch, returned, _ in long_items] + list(flags)
    if wall > 0 and unmeasured / wall > 0.5:
        investigations.append(f"Unmeasured time is {duration(unmeasured)} ({share(unmeasured)}); check whether "
                              "recording points were skipped.")
    out("Suggested investigations (candidates, not confirmed waste; a repeat can be legitimate):")
    out("")
    for item in investigations or ["None identified from the recorded events."]:
        out(f"- {item}")
    out("")

    out("## G. Limitations")
    out("")
    if not hook_events:
        limitations.append("Hook events unavailable: no native provider hook events were recorded (normal when "
                           "provider hooks are not installed or opted in, or the folder is not trusted); all "
                           "timings are recorder-measured at Lead's turn boundaries, not at the specialist's "
                           "internal start.")
    elif any(item[3] == "recorder" for item in items):
        limitations.append("Specialist runs without a hook measurement are recorder-measured at Lead's turn "
                           "boundaries, not at the specialist's internal start.")
    limitations.append("Lead coordination time and any work not recorded as an event are unmeasured.")
    if duplicates:
        limitations.append(f"{duplicates} duplicate event id(s) were counted once.")
    if invalid:
        limitations.append(f"{invalid} unreadable or invalid event line(s) were ignored.")
    if unrecognised:
        limitations.append(f"{sum(unrecognised.values())} event(s) of a type this version does not recognise were "
                           "ignored (" + ", ".join(f"{name} {count}" for name, count in sorted(unrecognised.items()))
                           + "); values that depend on them are not reported.")
    if interrupted_items:
        limitations.append(f"{len(interrupted_items)} specialist interval(s) were marked interrupted; they are shown "
                           "as elapsed time with interruption and their active portion is unknown.")
    if long_items:
        limitations.append(f"{len(long_items)} unmarked interval(s) over {duration(LONG_INTERVAL_SECONDS)} may include "
                           "waiting; they are flagged in B and F and their values are unchanged.")
    for item in limitations:
        out(f"- {item}")
    out("")
    if measures is not None:
        # A zero pass, cycle or owner count is known only when Lead recorded dispatches, and check
        # measures only when checks were recorded. Otherwise absence is unknown, not zero.
        lead = dispatch_total > 0
        reasons = {}
        for event in cycles:
            reasons[event.get("reason") or "unknown"] = reasons.get(event.get("reason") or "unknown", 0) + 1
        measures.update({
            "wall": wall if len(ordered) > 1 else None,
            "engineer": passes["engineer"] if lead else None,
            "qa": passes["qa-engineer"] if lead else None,
            "review": passes["code-reviewer"] if lead else None,
            "cycles": len(cycles) if lead or cycles else None,
            "reasons": reasons,
            "finders": dict(_cycle_finders(cycles)),
            "specialist_engineer": (sum(roles.get(name, {}).get("dispatches", 0) for name in ENGINEERING_ROLES[1:])
                                    if lead else None),
            "engineering_time": engineering_seconds if engineering else None,
            "engineering_active": _union([item[:2] for item in engineering]) if engineering else None,
            "engineering_overlap": _overlap_at_least_two([item[:2] for item in engineering]) if engineering else None,
            "engineering_check_time": engineering_check_time,
            "engineering_remediation": engineering_counts["remediation"] if lead else None,
            "integration": engineering_counts["integration"] if lead else None,
            "integration_time": (sum(item[1] - item[0] for item in engineering
                                     if _engineering_purpose(item[4]) == "integration")
                                 if engineering_time(purpose="integration") else None),
            "check_time": check_time if check_spans else None,
            "full_suites": sum(1 for event in checks if event.get("class") == "full-suite") if checks else None,
            # unknown, not zero, when no check run has a known derived scope
            "whole_suites": len(whole_suite_tests) if checks and unknown_scopes < len(checks) else None,
            "e2e": sum(1 for event in checks if _is_e2e_run(event)) if checks else None,
            # Feature 027: like whole-suite runs, unknown when no check run has a known derived scope
            "focused": (sum(1 for name in groups.values() if name == "focused")
                        if checks and unknown_scopes < len(checks) else None),
            "broad": (sum(1 for name in groups.values() if name == "broad")
                      if checks and unknown_scopes < len(checks) else None),
            "full_e2e": len(full_e2e) if checks and unknown_scopes < len(checks) else None,
            "telemetry_missing": telemetry_missing,
            "unrecognised": sum(unrecognised.values()),
            "owner": len(lifecycle) if lead or lifecycle else None,
            "owner_wait": owner_wait,
            "duplicates": duplicates,
            "invalid": invalid,
        })
    return "\n".join(lines)


def _cycles_and_dispatches(ordered):
    """Relate remediation cycles to remediation dispatches in event order. Returns (notes, conflicts):
    notes explain where cycles and remediation dispatches do not correspond one to one; conflicts are
    possible repeats recorded as initial work: an `initial` dispatch to a role whose previous dispatch
    (at an earlier, different time) was followed by a cycle or a remediation dispatch, unless the
    role's most recent return before it was marked interrupted (a continuation). Successive `initial`
    parts or reviews with no rework between them, and parallel dispatches, are not conflicts."""
    groups, orphans, conflicts, dispatches, last_return = [], [], [], {}, {}
    current = rework = None  # rework: last cycle or remediation dispatch, as (index, event)
    for index, event in enumerate(ordered):
        if event.get("type") == "cycle":
            if current is None or current["dispatches"]:
                current = {"cycles": [], "dispatches": []}
                groups.append(current)
            current["cycles"].append(event)
            rework = (index, event)
        elif event.get("type") == "return":
            last_return[event.get("role") or "unknown"] = event
        elif event.get("type") == "dispatch":
            role = event.get("role") or "unknown"
            earlier = [item for item in dispatches.get(role, ()) if item[1]["_at"] < event["_at"]]
            previous = earlier[-1] if earlier else None
            returned = last_return.get(role)
            if (event.get("purpose") == "initial" and previous is not None and rework is not None
                    and rework[0] > previous[0] and not (returned is not None and returned.get("interrupted"))):
                last = rework[1]
                after = (f"the {last.get('reason') or 'unknown'} cycle at {last['ts']}" if last.get("type") == "cycle"
                         else f"the remediation dispatch to {last.get('role') or 'unknown'} at {last['ts']}")
                conflicts.append(f"{event['ts']} {role} dispatch recorded `initial` after {after}, and {role} was "
                                 f"previously dispatched at {previous[1]['ts']}: possibly a re-review or rework; "
                                 "record those as `verification` or `remediation`.")
            if current is None:
                if event.get("purpose") == "remediation":
                    orphans.append(event)
            else:
                current["dispatches"].append(event)
            dispatches.setdefault(role, []).append((index, event))
            if event.get("purpose") == "remediation":
                rework = (index, event)
    notes = []
    for group in groups:
        cycles = group["cycles"]
        remediations = [event for event in group["dispatches"] if event.get("purpose") == "remediation"]
        reasons = ", ".join(event.get("reason") or "unknown" for event in cycles)
        if len(cycles) == 1:
            what = f"The {reasons} cycle at {cycles[0]['ts']}"
        else:
            when = (cycles[0]["ts"] if cycles[0]["ts"] == cycles[-1]["ts"]
                    else f"{cycles[0]['ts']} to {cycles[-1]['ts']}")
            what = f"{len(cycles)} cycles recorded together at {when} ({reasons})"
        if not remediations:
            following = group["dispatches"][0] if group["dispatches"] else None
            notes.append(f"{what} had no remediation dispatch before the next cycle"
                         + (f"; the next dispatch was {following.get('role') or 'unknown'} recorded "
                            f"`{following.get('purpose') or 'unstated'}` at {following['ts']}." if following
                            else "; no dispatch was recorded after it."))
        elif len(remediations) == 1 and len(cycles) > 1:
            notes.append(f"{what} were addressed together by one remediation dispatch "
                         f"({remediations[0].get('role') or 'unknown'} at {remediations[0]['ts']}).")
        elif len(remediations) != len(cycles):
            notes.append(f"{what} {'was' if len(cycles) == 1 else 'were'} followed by {len(remediations)} "
                         f"remediation dispatch(es) (" + ", ".join(
                             f"{event.get('role') or 'unknown'} at {event['ts']}" for event in remediations) + ").")
    for event in orphans:
        notes.append(f"The remediation dispatch to {event.get('role') or 'unknown'} at {event['ts']} has no "
                     "recorded cycle before it.")
    return notes, conflicts


ENGINEERING_PURPOSES = ("implementation", "integration", "remediation", "other")


def _engineering_purpose(dispatch):
    """The Engineering purpose of a dispatch; a hook-measured run without a Lead dispatch is `other`."""
    purpose = (dispatch or {}).get("purpose")
    return {"initial": "implementation"}.get(purpose, purpose if purpose in ENGINEERING_PURPOSES else "other")


def _cycle_finders(cycles):
    """Return (role, count) pairs, most frequent first, with cycles that name no finder last."""
    counts = {}
    for event in cycles:
        finder = event.get("found_by")
        finder = finder if isinstance(finder, str) and finder.strip() else NO_FINDER
        counts[finder] = counts.get(finder, 0) + 1
    return sorted(counts.items(), key=lambda item: (item[0] == NO_FINDER, -item[1], item[0]))


def _cycle_line(event):
    return (f"{event['ts']} {event.get('reason') or 'unknown'}"
            f"{' (' + event['role'] + ')' if event.get('role') else ''}: "
            f"{clip(event.get('summary') or 'no description recorded', 120)}")


def report(root, target):
    active = read_active(root)
    if target:
        key, story_dir = resolve_story(root, target)
    else:
        key, story_dir = current_story(root, active)
        if key is None:
            raise RecordingError("no active story; pass the story directory or <feature>/us-NNN")
    events_file = root / story_dir / EVENTS_NAME
    if not events_file.is_file():
        raise RecordingError(f"no execution events were recorded for {key}; no report written")
    events, duplicates, invalid = load_events(events_file)
    text = build_report(events, duplicates, invalid, key, stamp(now()), project=root.name)
    path = root / story_dir / REPORT_NAME
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temporary, path)
    print(f"factory_events: wrote {story_dir}/{REPORT_NAME}")


# --- summary --------------------------------------------------------------------------------

SUMMARY_MEASURES = (  # key, label, kind
    ("wall", "Story wall clock (first to last event)", "time"),
    ("engineer", "Engineering passes", "count"),
    ("qa", "QA passes", "count"),
    ("review", "Code Review passes", "count"),
    ("cycles", "Remediation cycles", "count"),
    ("check_time", "Automated check time", "time"),
    ("full_suites", "Full-suite runs (declared class)", "count"),
    ("whole_suites", "Whole-suite test runs (derived)", "count"),
    ("e2e", "E2E runs", "count"),
    ("focused", "Focused runs (derived scope targeted)", "count"),
    ("broad", "Broad runs (derived whole-suite, expensive by class or duration)", "count"),
    ("full_e2e", "Full-application E2E runs (derived whole-suite)", "count"),
    ("owner", "Recorded owner interventions (checkpoints and resumes)", "count"),
    ("owner_wait", "Recorded owner waiting", "time"),
    ("specialist_engineer", "Specialist Engineering passes (frontend and backend, included above)", "count"),
    ("engineering_time", "Engineering time (cumulative, all Engineering roles)", "time"),
)
ENGINEERING_MEASURES = (  # totals only: the per-story values are in each story's report
    ("engineering_active", "Engineering time with any Engineer active", "time"),
    ("engineering_overlap", "Engineering time with two or more Engineers active", "time"),
    ("engineering_check_time", "Automated check time run by Engineering", "time"),
    ("engineering_remediation", "Engineering remediation dispatches", "count"),
    ("integration", "Integration dispatches", "count"),
    ("integration_time", "Integration time", "time"),
)


def _story_label(root, path):
    parts = path.parts
    if len(parts) >= 5 and parts[-5] == "specs" and parts[-3] == "stories":
        return f"{parts[-4]}/{parts[-2]}"
    try:
        return path.parent.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.parent.as_posix()


def summary_sources(root, targets):
    """Return (event files, problems). With no targets, every specs/*/stories/*/ event file."""
    if not targets:
        return sorted(root.glob(f"specs/*/stories/*/{EVENTS_NAME}")), []
    files, problems = [], []
    for value in targets:
        text = str(value).strip().replace("\\", "/").rstrip("/")
        path = Path(text)
        feature = text[len("specs/"):] if text.startswith("specs/") else text
        if path.is_file():
            found = [path]
        elif (path / EVENTS_NAME).is_file():
            found = [path / EVENTS_NAME]
        elif STORY_PATTERN.fullmatch(text) or re.fullmatch(r"(?i)us-\d{3}", text):
            try:
                found = [root / resolve_story(root, text)[1] / EVENTS_NAME]
            except RecordingError as error:
                problems.append(str(error))
                continue
            if not found[0].is_file():
                problems.append(f"no execution events were recorded for {text}")
                continue
        elif "/" not in feature and feature and (root / "specs" / feature).is_dir():
            found = sorted((root / "specs" / feature).glob(f"stories/*/{EVENTS_NAME}"))
            if not found:
                problems.append(f"no story event records under specs/{feature}/stories/")
        else:
            problems.append(f"{value!r} is not a story directory, event file or feature")
            continue
        files.extend(path for path in (item.resolve() for item in found) if path not in files)
    return files, problems


def build_summary(root, files, problems, generated):
    stories, unreadable = [], list(problems)
    for path in files:
        label = _story_label(root, path)
        try:
            events, duplicates, invalid = load_events(path)
            measures = {}
            build_report(events, duplicates, invalid, label, generated, measures=measures)
        except Exception as error:  # one unreadable record never stops the summary
            unreadable.append(f"{label}: {error}")
            continue
        stories.append((label, measures))
    if not stories:
        raise RecordingError("no readable story event records found" + (
            f" ({'; '.join(unreadable)})" if unreadable else ""))

    def show(value, kind):
        if value is None:
            return "unknown"
        if kind == "time":
            return duration(value)
        return str(value)

    lines = []
    out = lines.append
    out("# Execution Summary")
    out("")
    out(f"Generated {generated} from {len(stories)} story record(s) (`{EVENTS_NAME}`), using the same "
        "computations as each story's execution report. Averages and medians use only stories where the "
        "measure was recorded; stories without it are counted as unknown, never as zero.")
    out("")
    out("| Measure | Stories with data | Unknown | Average | Median | Total |")
    out("| --- | --- | --- | --- | --- | --- |")
    for key, label, kind in SUMMARY_MEASURES + ENGINEERING_MEASURES:
        known = [measures[key] for _, measures in stories if measures[key] is not None]
        unknown = len(stories) - len(known)
        if known:
            average, middle, total = statistics.fmean(known), statistics.median(known), sum(known)
            if kind == "count":
                values = (f"{average:.1f}", f"{middle:g}", f"{total:g}")
            else:
                values = (duration(average), duration(middle), duration(total))
        else:
            values = ("unknown",) * 3
        out(f"| {label} | {len(known)} | {unknown} | " + " | ".join(values) + " |")
    out("")
    known_cycles = [measures["cycles"] for _, measures in stories if measures["cycles"] is not None]
    if known_cycles:
        out(f"Remediation frequency: {sum(1 for value in known_cycles if value > 0)} of {len(known_cycles)} "
            "story record(s) with a known cycle count had at least one remediation cycle.")
    else:
        out("Remediation frequency: unknown (no story has a known cycle count).")
    out("")
    out("## Common rework reasons")
    out("")
    reasons, reason_stories = {}, {}
    for _, measures in stories:
        for reason, count in measures["reasons"].items():
            reasons[reason] = reasons.get(reason, 0) + count
            reason_stories[reason] = reason_stories.get(reason, 0) + 1
    if reasons:
        out("| Reason | Cycles | Stories |")
        out("| --- | --- | --- |")
        for reason, count in sorted(reasons.items(), key=lambda item: (-item[1], item[0])):
            out(f"| {_cell(reason)} | {count} | {reason_stories[reason]} |")
        finders = {}
        for _, measures in stories:
            for role, count in measures["finders"].items():
                finders[role] = finders.get(role, 0) + count
        out("")
        out("Cycles by the role that found the problem: " + "; ".join(
            f"{_cell(role)} {count}" for role, count in
            sorted(finders.items(), key=lambda item: (item[0] == NO_FINDER, -item[1], item[0]))) + ".")
    else:
        out("No remediation cycles were recorded.")
    out("")
    out("## Check telemetry missing")
    out("")
    missing = [story for story, measures in stories if measures["telemetry_missing"]]
    if missing:
        out("These stories have Engineer or QA returns but no recorded check runs; their check time and counts "
            "are unknown, not zero: " + ", ".join(f"`{story}`" for story in missing) + ".")
    else:
        out("None: every story with Engineer or QA returns has recorded check runs.")
    out("")
    out("## Stories")
    out("")
    out("| Story | " + " | ".join(label.split(" (")[0] for _, label, _ in SUMMARY_MEASURES) + " |")
    out("| --- |" + " --- |" * len(SUMMARY_MEASURES))
    for story, measures in stories:
        out(f"| {_cell(story)} | " + " | ".join(show(measures[key], kind) for key, _, kind in SUMMARY_MEASURES) + " |")
    out("")
    out("## Limitations")
    out("")
    notes = [f"Not included: {item}." for item in unreadable]
    duplicates = sum(measures["duplicates"] for _, measures in stories)
    invalid = sum(measures["invalid"] for _, measures in stories)
    if duplicates:
        notes.append(f"{duplicates} duplicate event id(s) were counted once.")
    if invalid:
        notes.append(f"{invalid} unreadable or invalid event line(s) were ignored.")
    unrecognised = sum(measures["unrecognised"] for _, measures in stories)
    if unrecognised:
        notes.append(f"{unrecognised} event(s) of an unrecognised type were ignored.")
    notes.append("Whole-suite test runs are derived from each command (heuristic; unknown scopes are not counted, "
                 "and a story whose check runs all have an unknown scope is unknown); full-suite runs use the class "
                 "declared when the check was run. E2E runs are heuristic: test runs declared e2e or whose command "
                 "names e2e, Playwright or Cypress.")
    notes.append("Focused runs have the derived scope targeted; broad runs are derived whole-suite test runs that are "
                 f"also expensive by declared class or a duration of at least {EXPENSIVE_SECONDS} seconds (so a fast "
                 "run declared full-suite counts as broad); full-application E2E runs are E2E runs with the derived "
                 "scope whole-suite. All three are unknown, not zero, for a story with no check run of known scope, "
                 "and check runs made outside `factory_events.py run` are not visible.")
    notes.append("Engineering time runs from each dispatch to its return unless a hook measured it, so an unmarked "
                 "long interval may include waiting; the story reports flag these.")
    notes.append("Stories still in progress are included, so their partial durations and counts (including zero "
                 "passes for roles not yet reached) affect the averages.")
    notes.append("Only recorded events are counted; see each story's execution report for its own limitations. "
                 "Values are recorder- or hook-measured as in the reports and are not estimated.")
    for item in notes:
        out(f"- {item}")
    out("")
    return "\n".join(lines)


def _check_summary_output(path, files):
    """Never let the summary replace a story's event record, its report, or an input file."""
    names = {path.name.lower(), path.resolve().name.lower()}
    if names & {EVENTS_NAME, REPORT_NAME} or (
            path.exists() and any(item.exists() and path.samefile(item) for item in files)):
        raise RecordingError(f"--output {path} is a story event record or report; choose another file")


def summary(root, targets, output=None):
    files, problems = summary_sources(root, targets)
    if output:
        _check_summary_output(Path(output), files)
    text = build_summary(root, files, problems, stamp(now()))
    if not output:
        sys.stdout.write(text)
        sys.stdout.flush()
        return
    path = Path(output)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temporary, path)
    print(f"factory_events: wrote {path}")


# --- entry point ----------------------------------------------------------------------------


class _QuietParser(argparse.ArgumentParser):
    def error(self, message):
        raise RecordingError(message)


def _parser():
    parser = _QuietParser(prog="factory_events.py", description=__doc__.splitlines()[0])
    parser.add_argument("--root", help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)
    record_parser = commands.add_parser("record", help="record a Lead lifecycle event (always exits 0)")
    record_parser.add_argument("type", choices=RECORD_TYPES)
    record_parser.add_argument("--role")
    record_parser.add_argument("--purpose", help="initial, integration, verification, or remediation")
    record_parser.add_argument("--summary")
    record_parser.add_argument("--outcome")
    record_parser.add_argument("--reason")
    record_parser.add_argument("--basis", help="for a cycle: observed (confirmed) or suspected cause")
    record_parser.add_argument("--found-by", help="for a cycle: the role that found the problem")
    record_parser.add_argument("--interrupted", nargs="?", const="unknown",
                               help="for a return: usage-limit, session-end or unknown, when the interval was "
                                    "interrupted")
    record_parser.add_argument("--story", help="<feature>/us-NNN, us-NNN, or specs/<feature>/stories/us-NNN")
    record_parser.add_argument("--provider", help="claude or copilot")
    record_parser.add_argument("--session")
    report_parser = commands.add_parser("report", help="write execution-report.md from recorded events")
    report_parser.add_argument("story", nargs="?")
    summary_parser = commands.add_parser("summary", help="summarise story event records as Markdown (read-only)")
    summary_parser.add_argument("targets", nargs="*", help="story directories, event files or features; "
                                                         "default: every specs/*/stories/*/")
    summary_parser.add_argument("--output", help="write the summary to this file instead of stdout")
    commands.add_parser("run", help="run -- <command...>: run a check unchanged and record it")
    commands.add_parser("hook", help="hook <claude|copilot> [event]: record a provider lifecycle hook payload "
                                     "from stdin (prints nothing, always exits 0)")
    return parser


def _run_options(arguments):
    parser = _QuietParser(prog="factory_events.py run", add_help=False)
    parser.add_argument("--class", dest="check_class", default="unknown")
    parser.add_argument("--role")
    # Optional value, as for `record --interrupted`: `--reason` alone keeps the class and role.
    parser.add_argument("--reason", nargs="?", const=None, default=None)
    return parser.parse_known_args(arguments)[0]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    root = ROOT
    if len(argv) >= 2 and argv[0] == "--root":
        root, argv = Path(argv[1]).resolve(), argv[2:]
    if argv and argv[0] == "hook":
        return hook_main(root, argv[1:])
    if argv and argv[0] == "run":
        before, command = split_run_arguments(argv[1:])
        if not command:
            print("usage: factory_events.py run --class <class> [--role <role>] [--reason <text>] -- <command...>",
                  file=sys.stderr)
            return 2
        try:
            options = _run_options(before)
        except Exception as error:
            warn(f"run options not understood ({error}); recording class unknown")
            options = argparse.Namespace(check_class="unknown", role=None, reason=None)
        if options.check_class not in CLASSES:
            warn(f"unknown check class {options.check_class!r}; recorded as unknown")
        return run(root, options, command)
    try:
        arguments = _parser().parse_args(argv)
    except RecordingError as error:
        warn(f"nothing recorded (invalid arguments: {error})")
        return 0
    except SystemExit:  # --help
        return 0
    try:
        if arguments.command == "record":
            record(root, arguments)
        elif arguments.command == "summary":
            summary(root, arguments.targets, arguments.output)
        else:
            report(root, arguments.story)
    except Exception as error:
        action = {"record": "event not recorded", "summary": "summary not written"}.get(
            arguments.command, "report not written")
        warn(f"{action} ({error})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
